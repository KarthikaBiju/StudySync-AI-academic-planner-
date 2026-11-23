from extensions import db
from models.base import utcnow


class Timetable(db.Model):
    __tablename__ = "timetables"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    name = db.Column(db.String(120), nullable=False)
    week_start = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(20), nullable=False, default="active")  # draft/active/archived
    solver_status = db.Column(db.String(30))   # OPTIMAL / FEASIBLE / INFEASIBLE ...
    objective_value = db.Column(db.Float)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)

    sessions = db.relationship("StudySession", back_populates="timetable", cascade="all, delete-orphan", lazy="joined")

    def to_dict(self, with_sessions=False):
        d = {
            "id": self.id,
            "user_id": self.user_id,
            "name": self.name,
            "week_start": self.week_start.isoformat() if self.week_start else None,
            "status": self.status,
            "solver_status": self.solver_status,
            "objective_value": self.objective_value,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "session_count": len(self.sessions) if self.sessions else 0,
        }
        if with_sessions:
            d["sessions"] = [s.to_dict() for s in self.sessions]
        return d


class StudySession(db.Model):
    __tablename__ = "study_sessions"
    id = db.Column(db.Integer, primary_key=True)
    timetable_id = db.Column(db.Integer, db.ForeignKey("timetables.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    subject_id = db.Column(db.Integer, db.ForeignKey("subjects.id", ondelete="CASCADE"), nullable=False)
    topic_id = db.Column(db.Integer, db.ForeignKey("topics.id", ondelete="SET NULL"))
    assignment_id = db.Column(db.Integer, db.ForeignKey("assignments.id", ondelete="SET NULL"))
    session_type = db.Column(db.String(20), nullable=False, default="study")  # study/revision/assignment
    start_at = db.Column(db.DateTime, nullable=False)
    end_at = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(20), nullable=False, default="planned")  # planned/completed/missed/rescheduled/cancelled
    rescheduled_from_id = db.Column(db.Integer, db.ForeignKey("study_sessions.id", ondelete="SET NULL"))
    __table_args__ = (db.Index("ix_sessions_user_start", "user_id", "start_at"),)

    timetable = db.relationship("Timetable", back_populates="sessions")
    subject = db.relationship("Subject", lazy="joined")
    topic = db.relationship("Topic", lazy="joined")
    assignment = db.relationship("Assignment", lazy="joined")

    def to_dict(self):
        duration_minutes = int((self.end_at - self.start_at).total_seconds() / 60) if self.start_at and self.end_at else 0
        return {
            "id": self.id,
            "timetable_id": self.timetable_id,
            "user_id": self.user_id,
            "subject_id": self.subject_id,
            "subject_name": self.subject.name if self.subject else None,
            "subject_color": self.subject.color if self.subject else "#6366f1",
            "topic_id": self.topic_id,
            "topic_name": self.topic.name if self.topic else None,
            "assignment_id": self.assignment_id,
            "assignment_title": self.assignment.title if self.assignment else None,
            "session_type": self.session_type,
            "start_at": self.start_at.isoformat() if self.start_at else None,
            "end_at": self.end_at.isoformat() if self.end_at else None,
            "duration_minutes": duration_minutes,
            "status": self.status,
            "rescheduled_from_id": self.rescheduled_from_id,
        }


class RevisionRecord(db.Model):
    """One row per time a topic was studied/revised; the latest row holds the next due date."""
    __tablename__ = "revision_records"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    topic_id = db.Column(db.Integer, db.ForeignKey("topics.id", ondelete="CASCADE"), nullable=False, index=True)
    studied_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    understanding = db.Column(db.Integer, nullable=False)  # 1 very difficult .. 5 excellent
    repetitions = db.Column(db.Integer, nullable=False, default=0)
    ease_factor = db.Column(db.Float, nullable=False, default=2.5)
    interval_days = db.Column(db.Integer, nullable=False, default=1)
    next_revision_at = db.Column(db.DateTime, nullable=False)
    __table_args__ = (db.Index("ix_revision_user_next", "user_id", "next_revision_at"),)

    topic = db.relationship("Topic", lazy="joined")

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "topic_id": self.topic_id,
            "topic_name": self.topic.name if self.topic else None,
            "subject_id": self.topic.subject_id if self.topic else None,
            "subject_name": self.topic.subject.name if (self.topic and self.topic.subject) else None,
            "studied_at": self.studied_at.isoformat() if self.studied_at else None,
            "understanding": self.understanding,
            "repetitions": self.repetitions,
            "ease_factor": self.ease_factor,
            "interval_days": self.interval_days,
            "next_revision_at": self.next_revision_at.isoformat() if self.next_revision_at else None,
        }


class StudyLog(db.Model):
    """Actual time studied (feeds analytics and the planned-vs-actual comparison)."""
    __tablename__ = "study_logs"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    session_id = db.Column(db.Integer, db.ForeignKey("study_sessions.id", ondelete="SET NULL"))
    subject_id = db.Column(db.Integer, db.ForeignKey("subjects.id", ondelete="CASCADE"), nullable=False)
    started_at = db.Column(db.DateTime, nullable=False)
    minutes = db.Column(db.Integer, nullable=False)
    notes = db.Column(db.Text)
    __table_args__ = (db.Index("ix_logs_user_started", "user_id", "started_at"),)

    subject = db.relationship("Subject", lazy="joined")

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "session_id": self.session_id,
            "subject_id": self.subject_id,
            "subject_name": self.subject.name if self.subject else None,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "minutes": self.minutes,
            "notes": self.notes,
        }


class Goal(db.Model):
    __tablename__ = "goals"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    goal_type = db.Column(db.String(20), nullable=False)  # daily_hours/weekly_hours/subject_hours/revision_count
    target_value = db.Column(db.Float, nullable=False)
    subject_id = db.Column(db.Integer, db.ForeignKey("subjects.id", ondelete="CASCADE"))
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)

    subject = db.relationship("Subject", lazy="joined")

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "goal_type": self.goal_type,
            "target_value": self.target_value,
            "subject_id": self.subject_id,
            "subject_name": self.subject.name if self.subject else None,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Notification(db.Model):
    __tablename__ = "notifications"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    kind = db.Column(db.String(30), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text)
    dedupe_key = db.Column(db.String(120), nullable=False)  # e.g. "session_start:123"
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    is_read = db.Column(db.Boolean, nullable=False, default=False)
    # Unique key is what guarantees reminders are never duplicated, even with retries/restarts.
    __table_args__ = (
        db.UniqueConstraint("user_id", "dedupe_key", name="uq_notification_dedupe"),
        db.Index("ix_notifications_user_read", "user_id", "is_read"),
    )

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "kind": self.kind,
            "title": self.title,
            "message": self.message,
            "dedupe_key": self.dedupe_key,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "is_read": self.is_read,
        }
