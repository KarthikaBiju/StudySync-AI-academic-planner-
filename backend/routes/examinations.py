"""Examinations management routes."""
from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required

from extensions import db
from models import Examination, Subject
from utils.auth import current_user_id, get_owned_or_404
from utils.schemas import EXAMINATION_SPEC
from utils.validation import parse

bp = Blueprint("examinations", __name__, url_prefix="/api/examinations")


@bp.get("")
@jwt_required()
def list_examinations():
    exams = (
        Examination.query.filter_by(user_id=current_user_id())
        .order_by(Examination.exam_date.asc())
        .all()
    )
    return jsonify([e.to_dict() for e in exams])


@bp.post("")
@jwt_required()
def create_examination():
    uid = current_user_id()
    data = parse(request.get_json(silent=True), EXAMINATION_SPEC)
    get_owned_or_404(Subject, data["subject_id"])

    exam = Examination(user_id=uid, **data)
    db.session.add(exam)
    db.session.commit()
    return jsonify(exam.to_dict()), 201


@bp.get("/<int:exam_id>")
@jwt_required()
def get_examination(exam_id):
    exam = get_owned_or_404(Examination, exam_id)
    return jsonify(exam.to_dict())


@bp.put("/<int:exam_id>")
@jwt_required()
def update_examination(exam_id):
    exam = get_owned_or_404(Examination, exam_id)
    data = parse(request.get_json(silent=True), EXAMINATION_SPEC, partial=True)
    if "subject_id" in data:
        get_owned_or_404(Subject, data["subject_id"])

    for k, v in data.items():
        setattr(exam, k, v)
    db.session.commit()
    return jsonify(exam.to_dict())


@bp.delete("/<int:exam_id>")
@jwt_required()
def delete_examination(exam_id):
    exam = get_owned_or_404(Examination, exam_id)
    db.session.delete(exam)
    db.session.commit()
    return "", 204
