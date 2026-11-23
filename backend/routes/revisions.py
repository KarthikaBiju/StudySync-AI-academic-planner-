"""Spaced Repetition Revision API routes."""
from datetime import datetime

from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required

from extensions import db
from models import RevisionRecord, Topic
from algorithms.revision_planner import UNDERSTANDING_LABELS, compute_next_revision
from utils.auth import current_user_id, get_owned_or_404
from utils.errors import ApiError
from utils.schemas import REVISION_SPEC
from utils.validation import parse

bp = Blueprint("revisions", __name__, url_prefix="/api/revisions")


@bp.get("")
@jwt_required()
def list_revisions():
    uid = current_user_id()
    records = (
        RevisionRecord.query.filter_by(user_id=uid)
        .order_by(RevisionRecord.next_revision_at.asc())
        .all()
    )
    return jsonify([r.to_dict() for r in records])


@bp.get("/due")
@jwt_required()
def list_due_revisions():
    uid = current_user_id()
    now = datetime.now()
    records = (
        RevisionRecord.query.filter_by(user_id=uid)
        .filter(RevisionRecord.next_revision_at <= now)
        .order_by(RevisionRecord.next_revision_at.asc())
        .all()
    )
    return jsonify([r.to_dict() for r in records])


@bp.post("/log")
@jwt_required()
def log_revision():
    uid = current_user_id()
    data = parse(request.get_json(silent=True), REVISION_SPEC)

    topic = get_owned_or_404(Topic, data["topic_id"])
    now = data.get("studied_at") or datetime.now()

    # Find the latest existing revision record for this topic
    latest = (
        RevisionRecord.query.filter_by(user_id=uid, topic_id=topic.id)
        .order_by(RevisionRecord.studied_at.desc())
        .first()
    )

    prev_reps = latest.repetitions if latest else 0
    prev_ef = latest.ease_factor if latest else 2.5
    prev_interval = latest.interval_days if latest else 1

    plan = compute_next_revision(
        understanding=data["understanding"],
        current_repetitions=prev_reps,
        current_ease_factor=prev_ef,
        last_interval_days=prev_interval,
        studied_at=now,
    )

    record = RevisionRecord(
        user_id=uid,
        topic_id=topic.id,
        studied_at=now,
        understanding=plan.understanding,
        repetitions=plan.repetitions,
        ease_factor=plan.ease_factor,
        interval_days=plan.interval_days,
        next_revision_at=plan.next_revision_at,
    )
    db.session.add(record)

    # Update topic state
    topic.last_studied_at = now
    if topic.status == "not_started":
        topic.status = "in_progress"

    db.session.commit()

    res_dict = record.to_dict()
    res_dict["feedback"] = plan.feedback
    return jsonify(res_dict), 201
