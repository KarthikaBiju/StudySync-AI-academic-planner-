"""Smart reminder and notification service with strict deduplication."""
from datetime import datetime, timedelta
from typing import List

from extensions import db
from models import (
    Assignment,
    Examination,
    Notification,
    RevisionRecord,
    StudySession,
    UserPreference,
)


def run_reminder_checks(user_id: int) -> List[Notification]:
    """Scans student records and creates deduplicated reminders."""
    now = datetime.now()
    created_notifications = []

    prefs = UserPreference.query.filter_by(user_id=user_id).first()
    if prefs and not prefs.notifications_enabled:
        return []

    lead_minutes = prefs.reminder_lead_minutes if prefs else 15
    lead_delta = timedelta(minutes=lead_minutes)

    # 1. Upcoming Study Sessions starting in [now .. now + lead_delta]
    upcoming_sessions = (
        StudySession.query.filter_by(user_id=user_id, status="planned")
        .filter(StudySession.start_at >= now)
        .filter(StudySession.start_at <= now + lead_delta)
        .all()
    )
    for s in upcoming_sessions:
        dedupe_key = f"session_start:{s.id}"
        if not Notification.query.filter_by(user_id=user_id, dedupe_key=dedupe_key).first():
            sub_name = s.subject.name if s.subject else "Study Session"
            start_str = s.start_at.strftime("%H:%M")
            notif = Notification(
                user_id=user_id,
                kind="session_start",
                title=f"Session Starting Soon: {sub_name}",
                message=f"Your {s.session_type} session starts at {start_str} ({s.topic.name if s.topic else 'General'}). Get ready!",
                dedupe_key=dedupe_key,
            )
            db.session.add(notif)
            created_notifications.append(notif)

    # 2. Upcoming Assignment Deadlines (within 24 hours)
    urgent_assignments = (
        Assignment.query.filter_by(user_id=user_id)
        .filter(Assignment.status != "completed")
        .filter(Assignment.deadline >= now)
        .filter(Assignment.deadline <= now + timedelta(hours=24))
        .all()
    )
    for a in urgent_assignments:
        hours_left = max(1, int((a.deadline - now).total_seconds() / 3600))
        dedupe_key = f"assign_dl_{hours_left // 6}:{a.id}"  # Alert roughly once every 6h
        if not Notification.query.filter_by(user_id=user_id, dedupe_key=dedupe_key).first():
            notif = Notification(
                user_id=user_id,
                kind="assignment_deadline",
                title=f"Deadline Approaching: {a.title}",
                message=f"Due in ~{hours_left} hours ({a.deadline.strftime('%b %d, %H:%M')}).",
                dedupe_key=dedupe_key,
            )
            db.session.add(notif)
            created_notifications.append(notif)

    # 3. Upcoming Examinations (within 3 days)
    near_exams = (
        Examination.query.filter_by(user_id=user_id)
        .filter(Examination.exam_date >= now)
        .filter(Examination.exam_date <= now + timedelta(days=3))
        .all()
    )
    for e in near_exams:
        days_left = max(0, int((e.exam_date - now).total_seconds() / 86400))
        dedupe_key = f"exam_near_day{days_left}:{e.id}"
        if not Notification.query.filter_by(user_id=user_id, dedupe_key=dedupe_key).first():
            sub_name = e.subject.name if e.subject else "Exam"
            notif = Notification(
                user_id=user_id,
                kind="exam_alert",
                title=f"Exam Alert: {e.title} ({sub_name})",
                message=f"Exam takes place in {days_left} day{'s' if days_left != 1 else ''} on {e.exam_date.strftime('%a, %b %d at %H:%M')}.",
                dedupe_key=dedupe_key,
            )
            db.session.add(notif)
            created_notifications.append(notif)

    # 4. Spaced Repetition Due Today
    today_end = datetime.combine(now.date(), datetime.max.time())
    due_revisions = (
        RevisionRecord.query.filter_by(user_id=user_id)
        .filter(RevisionRecord.next_revision_at <= today_end)
        .all()
    )
    for r in due_revisions:
        date_tag = now.strftime("%Y-%m-%d")
        dedupe_key = f"revision_due_{date_tag}:{r.id}"
        if not Notification.query.filter_by(user_id=user_id, dedupe_key=dedupe_key).first():
            topic_name = r.topic.name if r.topic else "Topic"
            notif = Notification(
                user_id=user_id,
                kind="revision_due",
                title=f"Topic Revision Due: {topic_name}",
                message=f"Active recall interval reached. Review '{topic_name}' today to reinforce memory.",
                dedupe_key=dedupe_key,
            )
            db.session.add(notif)
            created_notifications.append(notif)

    if created_notifications:
        db.session.commit()

    return created_notifications
