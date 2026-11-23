from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required

from extensions import db
from models import Availability
from utils.auth import current_user_id, get_owned_or_404
from utils.errors import ApiError
from utils.schemas import AVAILABILITY_SPEC
from utils.validation import parse

bp = Blueprint("availability", __name__, url_prefix="/api/availability")


def _check_times(start, end):
    if start >= end:
        raise ApiError("Validation failed", 422, {"end_time": "must be after start_time"})


@bp.get("")
@jwt_required()
def list_blocks():
    rows = (Availability.query.filter_by(user_id=current_user_id())
            .order_by(Availability.day_of_week, Availability.start_time).all())
    return jsonify([r.to_dict() for r in rows])


@bp.post("")
@jwt_required()
def create_block():
    data = parse(request.get_json(silent=True), AVAILABILITY_SPEC)
    _check_times(data["start_time"], data["end_time"])
    row = Availability(user_id=current_user_id(), **data)
    db.session.add(row)
    db.session.commit()
    return jsonify(row.to_dict()), 201


@bp.put("/<int:block_id>")
@jwt_required()
def update_block(block_id):
    row = get_owned_or_404(Availability, block_id)
    data = parse(request.get_json(silent=True), AVAILABILITY_SPEC, partial=True)
    _check_times(data.get("start_time", row.start_time), data.get("end_time", row.end_time))
    for k, v in data.items():
        setattr(row, k, v)
    db.session.commit()
    return jsonify(row.to_dict())


@bp.delete("/<int:block_id>")
@jwt_required()
def delete_block(block_id):
    db.session.delete(get_owned_or_404(Availability, block_id))
    db.session.commit()
    return "", 204
