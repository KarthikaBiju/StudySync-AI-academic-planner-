"""Unit tests for the Adaptive Rescheduling Engine."""
from datetime import date, datetime, time, timedelta

from algorithms.adaptive_scheduler import AdaptiveRescheduler
from algorithms.models import SchedulerConfig
from algorithms.timetable_optimizer import generate_time_slots


def test_missed_session_recovery_with_minimal_churn():
    today = date(2026, 11, 23)
    slots = generate_time_slots(week_start=today, days_ahead=5, slot_minutes=30)
    config = SchedulerConfig(slot_minutes=30, daily_max_slots=6)

    # 3 active future sessions
    active_sessions = [
        {
            "id": 101,
            "subject_id": 1,
            "subject_name": "Databases",
            "start_at": slots[10].dt.isoformat(),
            "end_at": (slots[10].dt + timedelta(hours=1)).isoformat(),
            "status": "planned",
            "duration_minutes": 60,
            "priority": 3.0,
        },
        {
            "id": 102,
            "subject_id": 2,
            "subject_name": "Algorithms",
            "start_at": slots[20].dt.isoformat(),
            "end_at": (slots[20].dt + timedelta(hours=1)).isoformat(),
            "status": "planned",
            "duration_minutes": 60,
            "priority": 4.0,
        },
    ]

    missed_session = {
        "id": 99,
        "subject_id": 3,
        "subject_name": "Operating Systems",
        "start_at": (slots[0].dt - timedelta(hours=2)).isoformat(),
        "duration_minutes": 60,
        "priority": 5.0,
        "difficulty": 4,
    }

    rescheduler = AdaptiveRescheduler(config)
    proposal = rescheduler.reschedule_missed_session(
        missed_session=missed_session,
        active_sessions=active_sessions,
        slots=slots,
        now=slots[0].dt,
    )

    assert proposal.proposal_id is not None
    assert len(proposal.new_sessions) == 1
    assert proposal.new_sessions[0]["subject_id"] == 3
    # Existing sessions should preferably remain untouched (unaffected >= 1)
    assert proposal.unaffected_sessions_count >= 1
    assert proposal.churn_score < 1.0


def test_urgent_assignment_rescheduling():
    today = date(2026, 11, 23)
    slots = generate_time_slots(week_start=today, days_ahead=4, slot_minutes=30)
    config = SchedulerConfig(slot_minutes=30, daily_max_slots=6)

    active_sessions = [
        {
            "id": 201,
            "subject_id": 1,
            "subject_name": "Statistics",
            "start_at": slots[12].dt.isoformat(),
            "end_at": (slots[12].dt + timedelta(hours=1)).isoformat(),
            "status": "planned",
            "duration_minutes": 60,
            "priority": 3.0,
        }
    ]

    urgent_task = {
        "id": 501,
        "subject_id": 2,
        "title": "Urgent Lab Submission",
        "kind": "assignment",
        "deadline": slots[30].dt.isoformat(),
        "estimated_hours": 1.5,
        "priority": 5,
    }

    rescheduler = AdaptiveRescheduler(config)
    proposal = rescheduler.reschedule_new_task(
        new_task=urgent_task,
        active_sessions=active_sessions,
        slots=slots,
        now=slots[0].dt,
    )

    assert proposal.trigger == "urgent_assignment"
    assert len(proposal.new_sessions) == 1
    # Check that new session is scheduled before deadline
    sched_start = datetime.fromisoformat(proposal.new_sessions[0]["start_at"])
    dl_dt = datetime.fromisoformat(urgent_task["deadline"])
    assert sched_start < dl_dt
