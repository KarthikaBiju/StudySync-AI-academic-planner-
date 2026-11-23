"""Service layer bridging database models and the CP-SAT Timetable Optimizer."""
from datetime import date, datetime, time, timedelta
from typing import Any, Dict, List, Optional

from extensions import db
from models import (
    Assignment,
    Availability,
    Examination,
    RevisionRecord,
    StudentProfile,
    StudySession,
    Subject,
    Timetable,
    Topic,
)
from algorithms.models import SchedulerConfig, StudyTask
from algorithms.priority_engine import compute_task_priority
from algorithms.timetable_optimizer import TimetableOptimizer, generate_time_slots


def generate_timetable_for_user(
    user_id: int,
    name: Optional[str] = None,
    week_start: Optional[date] = None,
    days_ahead: int = 7,
    include_revisions: bool = True,
    include_assignments: bool = True,
) -> Dict[str, Any]:
    """Extracts student data, runs CP-SAT optimization, and persists the generated timetable."""
    if week_start is None:
        today = date.today()
        # Default to Monday of current week or today
        week_start = today - timedelta(days=today.weekday())

    profile = StudentProfile.query.filter_by(user_id=user_id).first()
    subjects = Subject.query.filter_by(user_id=user_id, is_archived=False).all()
    unavail_rows = Availability.query.filter_by(user_id=user_id).all()
    exams = Examination.query.filter_by(user_id=user_id).all()
    assignments = (
        Assignment.query.filter_by(user_id=user_id)
        .filter(Assignment.status != "completed")
        .all()
    ) if include_assignments else []

    pref_start = profile.preferred_start_time if profile else time(9, 0)
    pref_end = profile.preferred_end_time if profile else time(21, 0)
    daily_study_hours = profile.daily_study_hours if profile else 4.0
    session_minutes = profile.session_minutes if profile else 60
    break_mins = profile.break_minutes if profile else 10

    slot_minutes = 30
    slots_per_hour = 60 // slot_minutes
    daily_max_slots = int(daily_study_hours * slots_per_hour)
    dur_slots_default = max(1, session_minutes // slot_minutes)
    break_slots = max(0, break_mins // slot_minutes)

    config = SchedulerConfig(
        slot_minutes=slot_minutes,
        preferred_start_minute=pref_start.hour * 60 + pref_start.minute,
        preferred_end_minute=pref_end.hour * 60 + pref_end.minute,
        daily_max_slots=max(2, daily_max_slots),
        break_slots=break_slots,
    )

    unavail_data = [u.to_dict() for u in unavail_rows]
    slots = generate_time_slots(
        week_start=week_start,
        days_ahead=days_ahead,
        slot_minutes=slot_minutes,
        unavailable_windows=unavail_data,
        preferred_start=pref_start,
        preferred_end=pref_end,
    )

    # Convert subjects/topics/assignments into StudyTasks
    tasks: List[StudyTask] = []
    now = datetime.now()

    # 1. Subject Study Sessions
    for s in subjects:
        # Find closest exam for this subject
        sub_exams = [e for e in exams if e.subject_id == s.id and e.exam_date >= now]
        closest_exam = min(sub_exams, key=lambda e: e.exam_date).exam_date if sub_exams else None

        # Number of sessions this week based on target hours or difficulty
        target_hours = s.target_weekly_hours or (2.0 + s.difficulty * 0.8)
        num_sessions = max(1, int(round(target_hours / (session_minutes / 60.0))))

        # Fetch incomplete topics for this subject
        topics = Topic.query.filter_by(subject_id=s.id, user_id=user_id).filter(Topic.status != "completed").all()

        prio_result = compute_task_priority(
            base_priority=s.priority,
            difficulty=s.difficulty,
            task_type="study",
            exam_date=closest_exam,
            now=now,
        )

        for i in range(min(num_sessions, 8)):
            topic = topics[i % len(topics)] if topics else None
            tasks.append(
                StudyTask(
                    id=f"subj_{s.id}_ses_{i}",
                    subject_id=s.id,
                    subject_name=s.name,
                    task_type="study",
                    topic_id=topic.id if topic else None,
                    topic_name=topic.name if topic else None,
                    duration_slots=dur_slots_default,
                    difficulty=s.difficulty,
                    priority=prio_result["final_priority"],
                    color=s.color or "#6366f1",
                )
            )

    # 2. Assignment Tasks
    for a in assignments:
        dl_slot = None
        for slot in slots:
            if slot.dt <= a.deadline:
                dl_slot = slot.index

        assign_prio = compute_task_priority(
            base_priority=a.priority,
            difficulty=3,
            task_type="assignment",
            deadline=a.deadline,
            now=now,
        )

        dur_slots = max(1, int(round((a.estimated_hours * 60) / slot_minutes)))
        tasks.append(
            StudyTask(
                id=f"assign_{a.id}",
                subject_id=a.subject_id or 0,
                subject_name=a.subject.name if a.subject else "Assignment",
                task_type="assignment",
                assignment_id=a.id,
                duration_slots=min(4, dur_slots),
                priority=assign_prio["final_priority"],
                deadline_slot=dl_slot,
                color="#ec4899",
            )
        )

    # 3. Spaced Repetition Revision Tasks
    if include_revisions:
        horizon_end = datetime.combine(week_start + timedelta(days=days_ahead), time(23, 59))
        revisions_due = (
            RevisionRecord.query.filter_by(user_id=user_id)
            .filter(RevisionRecord.next_revision_at <= horizon_end)
            .all()
        )
        for r in revisions_due[:6]:
            rev_prio = compute_task_priority(
                base_priority=4,
                difficulty=3,
                task_type="revision",
                next_revision_at=r.next_revision_at,
                now=now,
            )
            tasks.append(
                StudyTask(
                    id=f"rev_{r.id}",
                    subject_id=r.topic.subject_id if r.topic else 0,
                    subject_name=r.topic.subject.name if (r.topic and r.topic.subject) else "Revision",
                    task_type="revision",
                    topic_id=r.topic_id,
                    topic_name=r.topic.name if r.topic else "Revision Topic",
                    duration_slots=1,  # 30 mins
                    priority=rev_prio["final_priority"],
                    color="#10b981",
                )
            )

    optimizer = TimetableOptimizer(config)
    solution = optimizer.solve(tasks, slots)

    timetable_name = name or f"Timetable {week_start.strftime('%b %d, %Y')}"
    timetable = Timetable(
        user_id=user_id,
        name=timetable_name,
        week_start=week_start,
        status="active",
        solver_status=solution.status,
        objective_value=solution.objective_value,
    )
    db.session.add(timetable)
    db.session.flush()

    # Save created study sessions
    created_sessions = []
    for s_dict in solution.sessions:
        session_row = StudySession(
            timetable_id=timetable.id,
            user_id=user_id,
            subject_id=s_dict["subject_id"] if s_dict["subject_id"] > 0 else (subjects[0].id if subjects else 1),
            topic_id=s_dict.get("topic_id"),
            assignment_id=s_dict.get("assignment_id"),
            session_type=s_dict.get("session_type", "study"),
            start_at=datetime.fromisoformat(s_dict["start_at"]),
            end_at=datetime.fromisoformat(s_dict["end_at"]),
            status="planned",
        )
        db.session.add(session_row)
        created_sessions.append(session_row)

    db.session.commit()

    return {
        "timetable": timetable.to_dict(with_sessions=True),
        "solver_status": solution.status,
        "feasibility_rate": solution.feasibility_rate,
        "workload_balance_std": solution.workload_balance_std,
        "infeasibility_reasons": solution.infeasibility_reasons,
    }
