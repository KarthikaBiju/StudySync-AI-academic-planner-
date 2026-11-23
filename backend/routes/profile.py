from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required

from extensions import db
from models import User
from utils.auth import current_user_id
from utils.errors import ApiError
from utils.schemas import (PREFERENCE_SPEC, PROFILE_CONSISTENCY_FIELDS, PROFILE_SPEC, check_profile_consistency)
from utils.validation import parse

bp = Blueprint("profile", __name__, url_prefix="/api")


def _user():
    return db.session.get(User, current_user_id())


@bp.get("/profile")
@jwt_required()
def get_profile():
    return jsonify(_user().profile.to_dict())


@bp.put("/profile")
@jwt_required()
def update_profile():
    data = parse(request.get_json(silent=True), PROFILE_SPEC, partial=True)
    profile = _user().profile
    for k, v in data.items():
        setattr(profile, k, v)
    try:
        check_profile_consistency({k: getattr(profile, k) for k in PROFILE_CONSISTENCY_FIELDS})
    except ApiError:
        db.session.rollback()
        raise
    db.session.commit()
    return jsonify(profile.to_dict())


@bp.get("/preferences")
@jwt_required()
def get_preferences():
    return jsonify(_user().preferences.to_dict())


@bp.put("/preferences")
@jwt_required()
def update_preferences():
    data = parse(request.get_json(silent=True), PREFERENCE_SPEC, partial=True)
    prefs = _user().preferences
    for k, v in data.items():
        setattr(prefs, k, v)
    db.session.commit()
    return jsonify(prefs.to_dict())
