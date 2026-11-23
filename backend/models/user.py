from datetime import time

from werkzeug.security import check_password_hash, generate_password_hash

from extensions import db
from models.base import utcnow
from utils.validation import hhmm


class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(254), nullable=False, unique=True)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)

    profile = db.relationship("StudentProfile", uselist=False, back_populates="user", cascade="all, delete-orphan")
    preferences = db.relationship("UserPreference", uselist=False, back_populates="user", cascade="all, delete-orphan")

    def set_password(self, raw):
        self.password_hash = generate_password_hash(raw)  # salted scrypt

    def check_password(self, raw):
        return check_password_hash(self.password_hash, raw)

    def to_dict(self):
        return {"id": self.id, "email": self.email, "created_at": self.created_at.isoformat()}


class StudentProfile(db.Model):
    __tablename__ = "student_profiles"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True)
    name = db.Column(db.String(120), nullable=False)
    institution = db.Column(db.String(160))
    course = db.Column(db.String(160))
    semester = db.Column(db.Integer)
    academic_goals = db.Column(db.Text)
    daily_study_hours = db.Column(db.Float, nullable=False, default=4.0)
    preferred_start_time = db.Column(db.Time, nullable=False, default=time(9, 0))
    preferred_end_time = db.Column(db.Time, nullable=False, default=time(21, 0))
    session_minutes = db.Column(db.Integer, nullable=False, default=60)
    min_session_minutes = db.Column(db.Integer, nullable=False, default=30)
    max_session_minutes = db.Column(db.Integer, nullable=False, default=120)
    break_minutes = db.Column(db.Integer, nullable=False, default=10)

    user = db.relationship("User", back_populates="profile")

    FIELDS = ("name", "institution", "course", "semester", "academic_goals", "daily_study_hours",
              "session_minutes", "min_session_minutes", "max_session_minutes", "break_minutes")

    def __init__(self, **kwargs):
        defaults = {
            "daily_study_hours": 4.0,
            "preferred_start_time": time(9, 0),
            "preferred_end_time": time(21, 0),
            "session_minutes": 60,
            "min_session_minutes": 30,
            "max_session_minutes": 120,
            "break_minutes": 10,
        }
        for k, v in defaults.items():
            if k not in kwargs or kwargs[k] is None:
                kwargs[k] = v
        super().__init__(**kwargs)

    def to_dict(self):
        d = {f: getattr(self, f) for f in self.FIELDS}
        d["preferred_start_time"] = hhmm(self.preferred_start_time)
        d["preferred_end_time"] = hhmm(self.preferred_end_time)
        return d


class UserPreference(db.Model):
    __tablename__ = "user_preferences"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True)
    theme = db.Column(db.String(10), nullable=False, default="system")
    notifications_enabled = db.Column(db.Boolean, nullable=False, default=True)
    browser_notifications = db.Column(db.Boolean, nullable=False, default=False)
    reminder_lead_minutes = db.Column(db.Integer, nullable=False, default=15)
    weekly_summary = db.Column(db.Boolean, nullable=False, default=True)

    user = db.relationship("User", back_populates="preferences")

    FIELDS = ("theme", "notifications_enabled", "browser_notifications", "reminder_lead_minutes", "weekly_summary")

    def __init__(self, **kwargs):
        defaults = {
            "theme": "system",
            "notifications_enabled": True,
            "browser_notifications": False,
            "reminder_lead_minutes": 15,
            "weekly_summary": True,
        }
        for k, v in defaults.items():
            if k not in kwargs or kwargs[k] is None:
                kwargs[k] = v
        super().__init__(**kwargs)

    def to_dict(self):
        return {f: getattr(self, f) for f in self.FIELDS}


class Availability(db.Model):
    """Recurring weekly blocks when the student CANNOT study (college, commute, etc.)."""
    __tablename__ = "availability"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    day_of_week = db.Column(db.Integer, nullable=False)  # Monday = 0
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)
    kind = db.Column(db.String(20), nullable=False, default="unavailable")
    label = db.Column(db.String(120))
    __table_args__ = (db.Index("ix_availability_user_day", "user_id", "day_of_week"),)

    def to_dict(self):
        return {"id": self.id, "day_of_week": self.day_of_week, "start_time": hhmm(self.start_time),
                "end_time": hhmm(self.end_time), "kind": self.kind, "label": self.label}
