"""Assignments and Academic Tasks management routes."""
from datetime import datetime

from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required

from extensions import db
from models import Assignment, Subject
from utils.auth import current_user_id, get_owned_or_404
from utils.errors import ApiError
from utils.schemas import ASSIGNMENT_SPEC
from utils.validation import parse

bp = Blueprint("assignments", __name__, url_prefix="/api/assignments")


@bp.get("")
@jwt_required()
def list_assignments():
    uid = current_user_id()
    status_filter = request.args.get("status")
    q = Assignment.query.filter_by(user_id=uid)
    if status_filter:
        q = q.filter_by(status=status_filter)
    assignments = q.order_by(Assignment.deadline.asc()).all()
    return jsonify([a.to_dict() for a in assignments])


@bp.post("")
@jwt_required()
def create_assignment():
    uid = current_user_id()
    data = parse(request.get_json(silent=True), ASSIGNMENT_SPEC)

    if data.get("subject_id"):
        # Ensure subject belongs to user
        get_owned_or_404(Subject, data["subject_id"])

    assignment = Assignment(user_id=uid, **data)
    db.session.add(assignment)
    db.session.commit()
    return jsonify(assignment.to_dict()), 201


@bp.get("/<int:assignment_id>")
@jwt_required()
def get_assignment(assignment_id):
    assignment = get_owned_or_404(Assignment, assignment_id)
    return jsonify(assignment.to_dict())


@bp.put("/<int:assignment_id>")
@jwt_required()
def update_assignment(assignment_id):
    assignment = get_owned_or_404(Assignment, assignment_id)
    data = parse(request.get_json(silent=True), ASSIGNMENT_SPEC, partial=True)

    if data.get("subject_id"):
        get_owned_or_404(Subject, data["subject_id"])

    for k, v in data.items():
        setattr(assignment, k, v)

    if data.get("status") == "completed" and not assignment.completed_at:
        assignment.completed_at = datetime.now()

    db.session.commit()
    return jsonify(assignment.to_dict())


@bp.delete("/<int:assignment_id>")
@jwt_required()
def delete_assignment(assignment_id):
    assignment = get_owned_or_404(Assignment, assignment_id)
    db.session.delete(assignment)
    db.session.commit()
    return "", 204
