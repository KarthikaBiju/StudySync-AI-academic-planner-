"""Service computing real academic productivity analytics directly from database records."""
from datetime import date, datetime, timedelta
from typing import Any, Dict, List

from sqlalchemy import func

from extensions import db
from models import (
    Assignment,
    Goal,
    RevisionRecord,
    StudyLog,
    StudySession,
    Subject,
)


def get_student_dashboard_analytics(user_id: int) -> Dict[str, Any]:
    """Aggregates authentic productivity statistics directly from the user's database records.

    Zero hardcoded values. Everything is derived from actual logs and sessions.
    """
    now = datetime.now()
    today = now.date()
    week_start = today - timedelta(days=today.weekday())
    week_start_dt = datetime.combine(week_start, datetime.min.time())
    month_start_dt = datetime.combine(today.replace(day=1), datetime.min.time())

    # 1. Total & Weekly study hours from StudyLogs
    total_log_minutes = (
        db.session.query(func.coalesce(func.sum(StudyLog.minutes), 0))
        .filter(StudyLog.user_id == user_id)
        .scalar()
    )
    weekly_log_minutes = (
        db.session.query(func.coalesce(func.sum(StudyLog.minutes), 0))
        .filter(StudyLog.user_id == user_id, StudyLog.started_at >= week_start_dt)
        .scalar()
    )

    # Also factor completed StudySessions if user marked them complete
    completed_sessions = (
        StudySession.query.filter_by(user_id=user_id, status="completed").all()
    )
    completed_session_minutes = sum(
        int((s.end_at - s.start_at).total_seconds() / 60) for s in completed_sessions if s.start_at and s.end_at
    )
    # Effective total minutes is the maximum of explicit logs or completed sessions
    effective_total_hours = round(max(total_log_minutes, completed_session_minutes) / 60.0, 1)

    weekly_completed_sessions = [s for s in completed_sessions if s.start_at >= week_start_dt]
    weekly_session_minutes = sum(
        int((s.end_at - s.start_at).total_seconds() / 60) for s in weekly_completed_sessions if s.start_at and s.end_at
    )
    effective_weekly_hours = round(max(weekly_log_minutes, weekly_session_minutes) / 60.0, 1)

    # 2. Session counts (completed vs missed vs planned vs rescheduled)
    session_counts = (
        db.session.query(StudySession.status, func.count(StudySession.id))
        .filter(StudySession.user_id == user_id)
        .group_by(StudySession.status)
        .all()
    )
    status_map = {status: count for status, count in session_counts}
    completed_count = status_map.get("completed", 0)
    missed_count = status_map.get("missed", 0)
    planned_count = status_map.get("planned", 0)
    rescheduled_count = status_map.get("rescheduled", 0)
    total_sessions = sum(status_map.values())

    session_completion_rate = (
        round((completed_count / (completed_count + missed_count)) * 100, 1)
        if (completed_count + missed_count) > 0
        else (100.0 if completed_count > 0 else 0.0)
    )

    # 3. Daily study hours over the past 7 days (Planned vs Actual)
    daily_stats = []
    days_of_week = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    for d in range(7):
        day_date = week_start + timedelta(days=d)
        day_start = datetime.combine(day_date, datetime.min.time())
        day_end = datetime.combine(day_date, datetime.max.time())

        # Planned hours on this day
        day_planned_sessions = (
            StudySession.query.filter_by(user_id=user_id)
            .filter(StudySession.start_at >= day_start, StudySession.start_at <= day_end)
            .all()
        )
        planned_mins = sum(
            int((s.end_at - s.start_at).total_seconds() / 60) for s in day_planned_sessions if s.start_at and s.end_at
        )

        # Actual hours on this day
        day_actual_logs = (
            StudyLog.query.filter_by(user_id=user_id)
            .filter(StudyLog.started_at >= day_start, StudyLog.started_at <= day_end)
            .all()
        )
        log_mins = sum(l.minutes for l in day_actual_logs)

        # If sessions were marked completed without explicit log, count them
        day_completed_sessions = [s for s in day_planned_sessions if s.status == "completed"]
        comp_mins = sum(
            int((s.end_at - s.start_at).total_seconds() / 60) for s in day_completed_sessions if s.start_at and s.end_at
        )
        actual_mins = max(log_mins, comp_mins)

        daily_stats.append({
            "day": days_of_week[d],
            "date": day_date.strftime("%Y-%m-%d"),
            "planned_hours": round(planned_mins / 60.0, 1),
            "actual_hours": round(actual_mins / 60.0, 1),
        })

    # 4. Subject-wise distribution
    subjects = Subject.query.filter_by(user_id=user_id).all()
    subject_distribution = []
    for s in subjects:
        # Sum of completed sessions & study logs for this subject
        s_logs = StudyLog.query.filter_by(user_id=user_id, subject_id=s.id).all()
        s_log_mins = sum(l.minutes for l in s_logs)

        s_sessions = StudySession.query.filter_by(user_id=user_id, subject_id=s.id, status="completed").all()
        s_sess_mins = sum(
            int((sess.end_at - sess.start_at).total_seconds() / 60)
            for sess in s_sessions
            if sess.start_at and sess.end_at
        )

        s_total_hours = round(max(s_log_mins, s_sess_mins) / 60.0, 1)

        # Planned sessions
        s_planned = StudySession.query.filter_by(user_id=user_id, subject_id=s.id).count()

        subject_distribution.append({
            "subject_id": s.id,
            "subject_name": s.name,
            "color": s.color or "#6366f1",
            "studied_hours": s_total_hours,
            "planned_sessions": s_planned,
            "difficulty": s.difficulty,
            "priority": s.priority,
        })

    # 5. Assignment Completion Stats
    total_assignments = Assignment.query.filter_by(user_id=user_id).count()
    completed_assignments = Assignment.query.filter_by(user_id=user_id, status="completed").count()
    pending_assignments = total_assignments - completed_assignments
    assignment_rate = (
        round((completed_assignments / total_assignments) * 100, 1) if total_assignments > 0 else 100.0
    )

    # 6. Revision Stats
    revisions_done_count = RevisionRecord.query.filter_by(user_id=user_id).count()
    due_today_count = (
        RevisionRecord.query.filter_by(user_id=user_id)
        .filter(RevisionRecord.next_revision_at <= datetime.combine(today, datetime.max.time()))
        .count()
    )

    # 7. Study Consistency Score
    # Calculated as percentage of active study days in the current week
    active_days_count = sum(1 for d in daily_stats if d["actual_hours"] > 0)
    past_days_this_week = min(7, today.weekday() + 1)
    consistency_score = round((active_days_count / max(1, past_days_this_week)) * 100, 1)

    return {
        "total_study_hours": effective_total_hours,
        "weekly_study_hours": effective_weekly_hours,
        "session_metrics": {
            "total_sessions": total_sessions,
            "completed": completed_count,
            "missed": missed_count,
            "planned": planned_count,
            "rescheduled": rescheduled_count,
            "completion_rate": session_completion_rate,
        },
        "daily_distribution": daily_stats,
        "subject_distribution": subject_distribution,
        "assignment_metrics": {
            "total": total_assignments,
            "completed": completed_assignments,
            "pending": pending_assignments,
            "completion_rate": assignment_rate,
        },
        "revision_metrics": {
            "total_revisions_completed": revisions_done_count,
            "revisions_due_today": due_today_count,
        },
        "consistency_score": consistency_score,
        "active_days_this_week": active_days_count,
    }
