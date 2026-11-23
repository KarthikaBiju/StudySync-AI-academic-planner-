"""Adaptive Rescheduling API routes."""
from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required

from services.reschedule_service import (
    confirm_and_apply_proposal,
    detect_and_flag_missed_sessions,
    propose_missed_session_reschedule,
    propose_task_reschedule,
)
from utils.auth import current_user_id
from utils.errors import ApiError

bp = Blueprint("reschedule", __name__, url_prefix="/api/reschedule")


@bp.get("/detect-missed")
@jwt_required()
def detect_missed():
    uid = current_user_id()
    missed = detect_and_flag_missed_sessions(uid)
    return jsonify({
        "missed_count": len(missed),
        "missed_sessions": [s.to_dict() for s in missed],
    })


@bp.post("/propose-missed")
@jwt_required()
def propose_missed():
    uid = current_user_id()
    data = request.get_json(silent=True) or {}
    session_id = data.get("session_id")
    if not session_id:
        raise ApiError("session_id is required", 400)

    proposal = propose_missed_session_reschedule(uid, session_id)
    return jsonify(proposal)


@bp.post("/propose-task")
@jwt_required()
def propose_task():
    uid = current_user_id()
    data = request.get_json(silent=True) or {}
    assignment_id = data.get("assignment_id")
    if not assignment_id:
        raise ApiError("assignment_id is required", 400)

    proposal = propose_task_reschedule(uid, assignment_id)
    return jsonify(proposal)


@bp.post("/confirm")
@jwt_required()
def confirm_reschedule():
    uid = current_user_id()
    proposal_data = request.get_json(silent=True)
    if not proposal_data:
        raise ApiError("Proposal payload is required", 400)

    result = confirm_and_apply_proposal(uid, proposal_data)
    return jsonify(result)
