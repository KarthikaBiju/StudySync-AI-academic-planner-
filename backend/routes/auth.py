from flask import Blueprint, jsonify, request
from flask_jwt_extended import create_access_token, jwt_required

from extensions import db
from models import StudentProfile, User, UserPreference
from utils.auth import current_user_id
from utils.errors import ApiError
from utils.schemas import PROFILE_CONSISTENCY_FIELDS, PROFILE_SPEC, check_profile_consistency
from utils.validation import parse, v_email, v_password, v_str

bp = Blueprint("auth", __name__, url_prefix="/api/auth")

REGISTER_SPEC = {"email": (v_email, True), "password": (v_password, True), **PROFILE_SPEC}
LOGIN_SPEC = {"email": (v_email, True), "password": (v_str(1, 128), True)}


def _session_payload(user):
    return {"user": user.to_dict(), "profile": user.profile.to_dict(), "preferences": user.preferences.to_dict()}


@bp.post("/register")
def register():
    data = parse(request.get_json(silent=True), REGISTER_SPEC)
    if User.query.filter_by(email=data["email"]).first():
        raise ApiError("Email already registered", 409)
    user = User(email=data["email"])
    user.set_password(data["password"])
    user.profile = StudentProfile(**{k: v for k, v in data.items() if k in PROFILE_SPEC})
    user.preferences = UserPreference()
    db.session.add(user)
    db.session.flush()  # applies column defaults so cross-field checks see real values
    try:
        check_profile_consistency({k: getattr(user.profile, k) for k in PROFILE_CONSISTENCY_FIELDS})
    except ApiError:
        db.session.rollback()
        raise
    db.session.commit()
    token = create_access_token(identity=str(user.id))
    return jsonify(token=token, **_session_payload(user)), 201


@bp.post("/login")
def login():
    data = parse(request.get_json(silent=True), LOGIN_SPEC)
    user = User.query.filter_by(email=data["email"]).first()
    # Same message for unknown email and wrong password: no account enumeration.
    if user is None or not user.check_password(data["password"]):
        raise ApiError("Invalid email or password", 401)
    return jsonify(token=create_access_token(identity=str(user.id)), **_session_payload(user))


@bp.get("/me")
@jwt_required()
def me():
    user = db.session.get(User, current_user_id())
    if user is None:
        raise ApiError("Account no longer exists", 401)
    return jsonify(_session_payload(user))


@bp.post("/seed-demo")
@jwt_required()
def seed_demo():
    """Seeds sample subjects, topics, assignments, exams, and availability for quick evaluation."""
    from datetime import datetime, timedelta, time
    from models import Assignment, Availability, Examination, RevisionRecord, Subject, Topic

    uid = current_user_id()
    if Subject.query.filter_by(user_id=uid).count() > 0:
        return jsonify(message="Demo academic data already seeded"), 200

    s1 = Subject(user_id=uid, name="Algorithms & Data Structures", difficulty=4, priority=5, target_weekly_hours=6.0, color="#8b5cf6")
    s2 = Subject(user_id=uid, name="Database Management Systems", difficulty=3, priority=4, target_weekly_hours=5.0, color="#06b6d4")
    s3 = Subject(user_id=uid, name="Computer Networks", difficulty=3, priority=4, target_weekly_hours=4.0, color="#10b981")
    s4 = Subject(user_id=uid, name="Operating Systems", difficulty=4, priority=4, target_weekly_hours=5.0, color="#f59e0b")
    db.session.add_all([s1, s2, s3, s4])
    db.session.flush()

    topics = [
        Topic(user_id=uid, subject_id=s1.id, name="Dynamic Programming & Memoization", estimated_hours=4.0, status="in_progress"),
        Topic(user_id=uid, subject_id=s1.id, name="Graph Traversal (BFS & DFS)", estimated_hours=3.0, status="not_started"),
        Topic(user_id=uid, subject_id=s1.id, name="Dijkstra Shortest Path", estimated_hours=2.5, status="not_started"),
        Topic(user_id=uid, subject_id=s2.id, name="SQL Optimization & Indexing", estimated_hours=3.0, status="in_progress"),
        Topic(user_id=uid, subject_id=s2.id, name="ACID Transactions & Concurrency", estimated_hours=3.5, status="not_started"),
        Topic(user_id=uid, subject_id=s3.id, name="TCP/IP 3-Way Handshake & Flow Control", estimated_hours=2.0, status="in_progress"),
        Topic(user_id=uid, subject_id=s4.id, name="Virtual Memory & Page Replacement", estimated_hours=3.5, status="not_started"),
    ]
    db.session.add_all(topics)
    db.session.flush()

    for day in range(5):
        db.session.add(Availability(
            user_id=uid,
            day_of_week=day,
            start_time=time(9, 0),
            end_time=time(13, 0),
            kind="college",
            label="College Lectures & Lab"
        ))

    now = datetime.now()
    a1 = Assignment(
        user_id=uid,
        subject_id=s1.id,
        title="Red-Black Tree Implementation",
        description="Implement insertion, deletion, and rotation tests in C++.",
        kind="assignment",
        deadline=now + timedelta(days=4, hours=6),
        estimated_hours=3.0,
        priority=5,
        status="in_progress"
    )
    a2 = Assignment(
        user_id=uid,
        subject_id=s2.id,
        title="Database Schema Normalization Project",
        description="Design BCNF relational schema and write SQL triggers.",
        kind="project",
        deadline=now + timedelta(days=6, hours=4),
        estimated_hours=2.5,
        priority=4,
        status="pending"
    )
    db.session.add_all([a1, a2])

    e1 = Examination(
        user_id=uid,
        subject_id=s1.id,
        title="Mid-Semester Algorithms Exam",
        exam_type="internal",
        exam_date=now + timedelta(days=8, hours=2),
        duration_minutes=120
    )
    e2 = Examination(
        user_id=uid,
        subject_id=s2.id,
        title="DBMS Laboratory Practical Exam",
        exam_type="practical",
        exam_date=now + timedelta(days=12, hours=3),
        duration_minutes=180
    )
    db.session.add_all([e1, e2])

    for t in topics[:3]:
        db.session.add(RevisionRecord(
            user_id=uid,
            topic_id=t.id,
            repetitions=1,
            ease_factor=2.5,
            interval_days=1,
            next_revision_at=now + timedelta(days=1),
            studied_at=now,
            understanding=3
        ))

    db.session.commit()
    return jsonify(message="Demo academic data seeded successfully", subjects_count=4), 201
