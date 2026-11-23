from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required

from extensions import db
from models import Assignment, Examination, StudySession, Subject, Topic
from utils.auth import current_user_id, get_owned_or_404
from utils.errors import ApiError
from utils.schemas import SUBJECT_SPEC, TOPIC_SPEC
from utils.validation import parse

bp = Blueprint("subjects", __name__, url_prefix="/api")


def _ensure_unique_name(name, exclude_id=None):
    q = Subject.query.filter_by(user_id=current_user_id(), name=name)
    if exclude_id:
        q = q.filter(Subject.id != exclude_id)
    if q.first():
        raise ApiError("You already have a subject with that name", 409)


@bp.get("/subjects")
@jwt_required()
def list_subjects():
    subjects = Subject.query.filter_by(user_id=current_user_id()).order_by(Subject.name).all()
    return jsonify([s.to_dict(with_topics=True) for s in subjects])


@bp.post("/subjects")
@jwt_required()
def create_subject():
    data = parse(request.get_json(silent=True), SUBJECT_SPEC)
    _ensure_unique_name(data["name"])
    subject = Subject(user_id=current_user_id(), **data)
    db.session.add(subject)
    db.session.commit()
    return jsonify(subject.to_dict(with_topics=True)), 201


@bp.get("/subjects/<int:subject_id>")
@jwt_required()
def get_subject(subject_id):
    return jsonify(get_owned_or_404(Subject, subject_id).to_dict(with_topics=True))


@bp.put("/subjects/<int:subject_id>")
@jwt_required()
def update_subject(subject_id):
    subject = get_owned_or_404(Subject, subject_id)
    data = parse(request.get_json(silent=True), SUBJECT_SPEC, partial=True)
    if "name" in data:
        _ensure_unique_name(data["name"], exclude_id=subject.id)
    for k, v in data.items():
        setattr(subject, k, v)
    db.session.commit()
    return jsonify(subject.to_dict(with_topics=True))


@bp.delete("/subjects/<int:subject_id>")
@jwt_required()
def delete_subject(subject_id):
    subject = get_owned_or_404(Subject, subject_id)
    if any(M.query.filter_by(subject_id=subject.id).first() for M in (StudySession, Assignment, Examination)):
        raise ApiError("This subject has sessions, tasks or exams. Archive it instead (is_archived=true).", 409)
    db.session.delete(subject)
    db.session.commit()
    return "", 204


@bp.post("/subjects/<int:subject_id>/topics")
@jwt_required()
def create_topic(subject_id):
    subject = get_owned_or_404(Subject, subject_id)
    data = parse(request.get_json(silent=True), TOPIC_SPEC)
    topic = Topic(subject_id=subject.id, user_id=subject.user_id, **data)
    db.session.add(topic)
    db.session.commit()
    return jsonify(topic.to_dict()), 201


@bp.put("/topics/<int:topic_id>")
@jwt_required()
def update_topic(topic_id):
    topic = get_owned_or_404(Topic, topic_id)
    for k, v in parse(request.get_json(silent=True), TOPIC_SPEC, partial=True).items():
        setattr(topic, k, v)
    db.session.commit()
    return jsonify(topic.to_dict())


@bp.delete("/topics/<int:topic_id>")
@jwt_required()
def delete_topic(topic_id):
    db.session.delete(get_owned_or_404(Topic, topic_id))
    db.session.commit()
    return "", 204
