"""Study Logs and Academic Goals API routes."""
from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required

from extensions import db
from models import Goal, StudyLog, StudySession, Subject
from utils.auth import current_user_id, get_owned_or_404
from utils.schemas import GOAL_SPEC, STUDY_LOG_SPEC
from utils.validation import parse

bp = Blueprint("logs", __name__, url_prefix="/api")


@bp.get("/logs")
@jwt_required()
def list_logs():
    uid = current_user_id()
    logs = StudyLog.query.filter_by(user_id=uid).order_by(StudyLog.started_at.desc()).limit(100).all()
    return jsonify([l.to_dict() for l in logs])


@bp.post("/logs")
@jwt_required()
def create_log():
    uid = current_user_id()
    data = parse(request.get_json(silent=True), STUDY_LOG_SPEC)
    get_owned_or_404(Subject, data["subject_id"])

    # If associated with a session, mark that session as completed
    if data.get("session_id"):
        sess = get_owned_or_404(StudySession, data["session_id"])
        sess.status = "completed"

    log_entry = StudyLog(user_id=uid, **data)
    db.session.add(log_entry)
    db.session.commit()
    return jsonify(log_entry.to_dict()), 201


@bp.get("/goals")
@jwt_required()
def list_goals():
    uid = current_user_id()
    goals = Goal.query.filter_by(user_id=uid).order_by(Goal.created_at.desc()).all()
    return jsonify([g.to_dict() for g in goals])


@bp.post("/goals")
@jwt_required()
def create_goal():
    uid = current_user_id()
    data = parse(request.get_json(silent=True), GOAL_SPEC)
    if data.get("subject_id"):
        get_owned_or_404(Subject, data["subject_id"])

    goal = Goal(user_id=uid, **data)
    db.session.add(goal)
    db.session.commit()
    return jsonify(goal.to_dict()), 201


@bp.delete("/goals/<int:goal_id>")
@jwt_required()
def delete_goal(goal_id):
    goal = get_owned_or_404(Goal, goal_id)
    db.session.delete(goal)
    db.session.commit()
    return "", 204
