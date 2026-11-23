"""Timetable generation and study session management routes."""
from datetime import datetime

from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required

from extensions import db
from models import StudySession, Timetable
from services.timetable_service import generate_timetable_for_user
from utils.auth import current_user_id, get_owned_or_404
from utils.errors import ApiError
from utils.schemas import SESSION_UPDATE_SPEC, TIMETABLE_GENERATE_SPEC
from utils.validation import parse

bp = Blueprint("timetables", __name__, url_prefix="/api")


@bp.post("/timetables/generate")
@jwt_required()
def generate_timetable():
    uid = current_user_id()
    data = parse(request.get_json(silent=True) or {}, TIMETABLE_GENERATE_SPEC, partial=True)

    result = generate_timetable_for_user(
        user_id=uid,
        name=data.get("name"),
        week_start=data.get("week_start"),
        days_ahead=data.get("days_ahead", 7),
        include_revisions=data.get("include_revisions", True),
        include_assignments=data.get("include_assignments", True),
    )
    return jsonify(result), 201


@bp.get("/timetables")
@jwt_required()
def list_timetables():
    uid = current_user_id()
    timetables = Timetable.query.filter_by(user_id=uid).order_by(Timetable.created_at.desc()).all()
    return jsonify([t.to_dict(with_sessions=False) for t in timetables])


@bp.get("/timetables/active")
@jwt_required()
def get_active_timetable():
    uid = current_user_id()
    tt = (
        Timetable.query.filter_by(user_id=uid, status="active")
        .order_by(Timetable.id.desc())
        .first()
    )
    if not tt:
        # Fallback to the most recent timetable if none explicitly marked active
        tt = Timetable.query.filter_by(user_id=uid).order_by(Timetable.id.desc()).first()

    if not tt:
        return jsonify({"timetable": None, "sessions": []})

    return jsonify({"timetable": tt.to_dict(with_sessions=True), "sessions": [s.to_dict() for s in tt.sessions]})


@bp.get("/timetables/<int:timetable_id>")
@jwt_required()
def get_timetable(timetable_id):
    tt = get_owned_or_404(Timetable, timetable_id)
    return jsonify(tt.to_dict(with_sessions=True))


@bp.delete("/timetables/<int:timetable_id>")
@jwt_required()
def delete_timetable(timetable_id):
    tt = get_owned_or_404(Timetable, timetable_id)
    db.session.delete(tt)
    db.session.commit()
    return "", 204


@bp.get("/sessions")
@jwt_required()
def list_sessions():
    uid = current_user_id()
    q = StudySession.query.filter_by(user_id=uid)

    status = request.args.get("status")
    if status:
        q = q.filter_by(status=status)

    start_date = request.args.get("start_date")
    if start_date:
        try:
            dt_start = datetime.fromisoformat(start_date)
            q = q.filter(StudySession.start_at >= dt_start)
        except ValueError:
            pass

    end_date = request.args.get("end_date")
    if end_date:
        try:
            dt_end = datetime.fromisoformat(end_date)
            q = q.filter(StudySession.end_at <= dt_end)
        except ValueError:
            pass

    sessions = q.order_by(StudySession.start_at.asc()).all()
    return jsonify([s.to_dict() for s in sessions])


@bp.put("/sessions/<int:session_id>")
@jwt_required()
def update_session(session_id):
    session = get_owned_or_404(StudySession, session_id)
    data = parse(request.get_json(silent=True), SESSION_UPDATE_SPEC, partial=True)

    for k, v in data.items():
        setattr(session, k, v)

    db.session.commit()
    return jsonify(session.to_dict())
