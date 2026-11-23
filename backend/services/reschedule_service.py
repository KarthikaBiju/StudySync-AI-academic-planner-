"""Service layer for adaptive rescheduling and disruption recovery."""
from datetime import date, datetime, time, timedelta
from typing import Any, Dict, List, Optional

from extensions import db
from models import (
    Assignment,
    Availability,
    Examination,
    Notification,
    StudentProfile,
    StudySession,
    Timetable,
)
from algorithms.adaptive_scheduler import AdaptiveRescheduler
from algorithms.models import SchedulerConfig
from algorithms.timetable_optimizer import generate_time_slots
from utils.errors import ApiError


def detect_and_flag_missed_sessions(user_id: int) -> List[StudySession]:
    """Finds past sessions that were never completed and marks them as 'missed'."""
    now = datetime.now()
    missed_sessions = (
        StudySession.query.filter_by(user_id=user_id, status="planned")
        .filter(StudySession.end_at < now)
        .all()
    )

    for session in missed_sessions:
        session.status = "missed"
        # Deduplicated notification
        dedupe_key = f"missed_session:{session.id}"
        existing_notif = Notification.query.filter_by(user_id=user_id, dedupe_key=dedupe_key).first()
        if not existing_notif:
            sub_name = session.subject.name if session.subject else "Subject"
            notif = Notification(
                user_id=user_id,
                kind="missed_session",
                title=f"Missed Session: {sub_name}",
                message=f"You missed your study session scheduled for {session.start_at.strftime('%a, %b %d at %H:%M')}. Tap to reschedule with zero conflict.",
                dedupe_key=dedupe_key,
            )
            db.session.add(notif)

    if missed_sessions:
        db.session.commit()

    return missed_sessions


def propose_missed_session_reschedule(user_id: int, session_id: int) -> Dict[str, Any]:
    """Generates an optimization-based proposal to reschedule a missed session."""
    session = StudySession.query.filter_by(id=session_id, user_id=user_id).first()
    if not session:
        raise ApiError("Session not found", 404)

    profile = StudentProfile.query.filter_by(user_id=user_id).first()
    unavail_rows = Availability.query.filter_by(user_id=user_id).all()
    now = datetime.now()
    today = now.date()

    pref_start = profile.preferred_start_time if profile else time(9, 0)
    pref_end = profile.preferred_end_time if profile else time(21, 0)

    config = SchedulerConfig(
        slot_minutes=30,
        preferred_start_minute=pref_start.hour * 60 + pref_start.minute,
        preferred_end_minute=pref_end.hour * 60 + pref_end.minute,
        daily_max_slots=int((profile.daily_study_hours if profile else 4.0) * 2),
        break_slots=max(0, (profile.break_minutes if profile else 10) // 30),
    )

    slots = generate_time_slots(
        week_start=today,
        days_ahead=7,
        slot_minutes=30,
        unavailable_windows=[u.to_dict() for u in unavail_rows],
        preferred_start=pref_start,
        preferred_end=pref_end,
    )

    # Active future sessions
    active_sessions = (
        StudySession.query.filter_by(user_id=user_id)
        .filter(StudySession.start_at >= now)
        .filter(StudySession.status.in_(["planned"]))
        .all()
    )
    active_dicts = [s.to_dict() for s in active_sessions]

    rescheduler = AdaptiveRescheduler(config)
    proposal = rescheduler.reschedule_missed_session(
        missed_session=session.to_dict(),
        active_sessions=active_dicts,
        slots=slots,
        now=now,
    )

    return {
        "proposal_id": proposal.proposal_id,
        "trigger": proposal.trigger,
        "trigger_details": proposal.trigger_details,
        "moved_sessions": proposal.moved_sessions,
        "new_sessions": proposal.new_sessions,
        "unaffected_sessions_count": proposal.unaffected_sessions_count,
        "churn_score": proposal.churn_score,
        "explanation": proposal.explanation,
    }


def propose_task_reschedule(user_id: int, assignment_id: int) -> Dict[str, Any]:
    """Generates an adaptive proposal to accommodate a new urgent task."""
    assignment = Assignment.query.filter_by(id=assignment_id, user_id=user_id).first()
    if not assignment:
        raise ApiError("Assignment not found", 404)

    profile = StudentProfile.query.filter_by(user_id=user_id).first()
    unavail_rows = Availability.query.filter_by(user_id=user_id).all()
    now = datetime.now()
    today = now.date()

    pref_start = profile.preferred_start_time if profile else time(9, 0)
    pref_end = profile.preferred_end_time if profile else time(21, 0)

    config = SchedulerConfig(
        slot_minutes=30,
        preferred_start_minute=pref_start.hour * 60 + pref_start.minute,
        preferred_end_minute=pref_end.hour * 60 + pref_end.minute,
        daily_max_slots=int((profile.daily_study_hours if profile else 4.0) * 2),
        break_slots=max(0, (profile.break_minutes if profile else 10) // 30),
    )

    slots = generate_time_slots(
        week_start=today,
        days_ahead=7,
        slot_minutes=30,
        unavailable_windows=[u.to_dict() for u in unavail_rows],
        preferred_start=pref_start,
        preferred_end=pref_end,
    )

    active_sessions = (
        StudySession.query.filter_by(user_id=user_id)
        .filter(StudySession.start_at >= now)
        .filter(StudySession.status.in_(["planned"]))
        .all()
    )
    active_dicts = [s.to_dict() for s in active_sessions]

    rescheduler = AdaptiveRescheduler(config)
    proposal = rescheduler.reschedule_new_task(
        new_task=assignment.to_dict(),
        active_sessions=active_dicts,
        slots=slots,
        now=now,
    )

    return {
        "proposal_id": proposal.proposal_id,
        "trigger": proposal.trigger,
        "trigger_details": proposal.trigger_details,
        "moved_sessions": proposal.moved_sessions,
        "new_sessions": proposal.new_sessions,
        "unaffected_sessions_count": proposal.unaffected_sessions_count,
        "churn_score": proposal.churn_score,
        "explanation": proposal.explanation,
    }


def confirm_and_apply_proposal(user_id: int, proposal_data: Dict[str, Any]) -> Dict[str, Any]:
    """Applies confirmed reschedule changes to database."""
    moved = proposal_data.get("moved_sessions", [])
    new_sessions = proposal_data.get("new_sessions", [])

    # 1. Update shifted sessions
    for m in moved:
        s_id = m.get("session_id")
        session = StudySession.query.filter_by(id=s_id, user_id=user_id).first()
        if session:
            session.start_at = datetime.fromisoformat(m["new_start_at"])
            session.end_at = datetime.fromisoformat(m["new_end_at"])

    # 2. Insert new recovered sessions
    latest_timetable = Timetable.query.filter_by(user_id=user_id).order_by(Timetable.id.desc()).first()
    tt_id = latest_timetable.id if latest_timetable else 1

    added_rows = []
    for ns in new_sessions:
        new_row = StudySession(
            timetable_id=tt_id,
            user_id=user_id,
            subject_id=ns["subject_id"],
            topic_id=ns.get("topic_id"),
            assignment_id=ns.get("assignment_id"),
            session_type=ns.get("session_type", "study"),
            start_at=datetime.fromisoformat(ns["start_at"]),
            end_at=datetime.fromisoformat(ns["end_at"]),
            status="planned",
            rescheduled_from_id=ns.get("rescheduled_from_id"),
        )
        db.session.add(new_row)
        added_rows.append(new_row)

    # If rescheduling was triggered by a missed session, keep missed session marked as 'rescheduled'
    trigger_details = proposal_data.get("trigger_details", {})
    missed_id = trigger_details.get("missed_session_id")
    if missed_id:
        orig = StudySession.query.filter_by(id=missed_id, user_id=user_id).first()
        if orig:
            orig.status = "rescheduled"

    db.session.commit()

    return {
        "status": "applied",
        "moved_count": len(moved),
        "added_count": len(added_rows),
        "message": f"Successfully applied schedule adjustments ({len(moved)} moved, {len(added_rows)} rescheduled).",
    }
