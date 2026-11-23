from extensions import db
from models.base import utcnow
from utils.validation import hhmm  # noqa: F401


class Subject(db.Model):
    __tablename__ = "subjects"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    name = db.Column(db.String(120), nullable=False)
    difficulty = db.Column(db.Integer, nullable=False, default=3)  # 1 easy .. 5 hard
    priority = db.Column(db.Integer, nullable=False, default=3)    # 1 low .. 5 high
    color = db.Column(db.String(9))
    target_weekly_hours = db.Column(db.Float)
    is_archived = db.Column(db.Boolean, nullable=False, default=False)
    __table_args__ = (db.UniqueConstraint("user_id", "name", name="uq_subject_user_name"),)

    topics = db.relationship("Topic", back_populates="subject", cascade="all, delete-orphan")

    def to_dict(self, with_topics=False):
        d = {"id": self.id, "name": self.name, "difficulty": self.difficulty, "priority": self.priority,
             "color": self.color, "target_weekly_hours": self.target_weekly_hours, "is_archived": self.is_archived}
        if with_topics:
            d["topics"] = [t.to_dict() for t in self.topics]
        return d


class Topic(db.Model):
    __tablename__ = "topics"
    id = db.Column(db.Integer, primary_key=True)
    subject_id = db.Column(db.Integer, db.ForeignKey("subjects.id", ondelete="CASCADE"), nullable=False, index=True)
    # Denormalised owner id so every ownership check is a single-table filter.
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    name = db.Column(db.String(160), nullable=False)
    estimated_hours = db.Column(db.Float, nullable=False, default=2.0)
    status = db.Column(db.String(20), nullable=False, default="not_started")
    last_studied_at = db.Column(db.DateTime)

    subject = db.relationship("Subject", back_populates="topics")
    revisions = db.relationship("RevisionRecord", cascade="all, delete-orphan")

    def to_dict(self):
        return {"id": self.id, "subject_id": self.subject_id, "name": self.name,
                "estimated_hours": self.estimated_hours, "status": self.status,
                "last_studied_at": self.last_studied_at.isoformat() if self.last_studied_at else None}


class Assignment(db.Model):
    __tablename__ = "assignments"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    subject_id = db.Column(db.Integer, db.ForeignKey("subjects.id", ondelete="SET NULL"))
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    kind = db.Column(db.String(20), nullable=False, default="assignment")  # assignment/project/presentation/other
    deadline = db.Column(db.DateTime, nullable=False)
    estimated_hours = db.Column(db.Float, nullable=False, default=2.0)
    priority = db.Column(db.Integer, nullable=False, default=3)
    status = db.Column(db.String(20), nullable=False, default="pending")  # pending/in_progress/completed
    completed_at = db.Column(db.DateTime)
    __table_args__ = (db.Index("ix_assignments_user_deadline", "user_id", "deadline"),)

    subject = db.relationship("Subject")

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "subject_id": self.subject_id,
            "subject_name": self.subject.name if self.subject else None,
            "subject_color": self.subject.color if self.subject else None,
            "title": self.title,
            "description": self.description,
            "kind": self.kind,
            "deadline": self.deadline.isoformat() if self.deadline else None,
            "estimated_hours": self.estimated_hours,
            "priority": self.priority,
            "status": self.status,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
        }


class Examination(db.Model):
    __tablename__ = "examinations"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    subject_id = db.Column(db.Integer, db.ForeignKey("subjects.id", ondelete="CASCADE"), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    exam_type = db.Column(db.String(20), nullable=False, default="semester")  # internal/semester/practical
    exam_date = db.Column(db.DateTime, nullable=False)
    duration_minutes = db.Column(db.Integer, nullable=False, default=180)
    __table_args__ = (db.Index("ix_exams_user_date", "user_id", "exam_date"),)

    subject = db.relationship("Subject")

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "subject_id": self.subject_id,
            "subject_name": self.subject.name if self.subject else None,
            "subject_color": self.subject.color if self.subject else None,
            "title": self.title,
            "exam_type": self.exam_type,
            "exam_date": self.exam_date.isoformat() if self.exam_date else None,
            "duration_minutes": self.duration_minutes,
        }
