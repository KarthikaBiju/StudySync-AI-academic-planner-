"""Notifications and reminders API routes."""
from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required

from extensions import db
from models import Notification
from services.reminder_service import run_reminder_checks
from utils.auth import current_user_id, get_owned_or_404

bp = Blueprint("notifications", __name__, url_prefix="/api/notifications")


@bp.get("")
@jwt_required()
def list_notifications():
    uid = current_user_id()
    # Trigger reminder scan on fetch
    run_reminder_checks(uid)

    notifications = (
        Notification.query.filter_by(user_id=uid)
        .order_by(Notification.created_at.desc())
        .limit(50)
        .all()
    )
    unread_count = Notification.query.filter_by(user_id=uid, is_read=False).count()

    return jsonify({
        "unread_count": unread_count,
        "notifications": [n.to_dict() for n in notifications],
    })


@bp.put("/<int:notif_id>/read")
@jwt_required()
def mark_read(notif_id):
    notif = get_owned_or_404(Notification, notif_id)
    notif.is_read = True
    db.session.commit()
    return jsonify(notif.to_dict())


@bp.put("/read-all")
@jwt_required()
def mark_all_read():
    uid = current_user_id()
    Notification.query.filter_by(user_id=uid, is_read=False).update({"is_read": True})
    db.session.commit()
    return jsonify({"status": "ok"})


@bp.post("/check")
@jwt_required()
def trigger_check():
    uid = current_user_id()
    created = run_reminder_checks(uid)
    return jsonify({
        "newly_created_count": len(created),
        "notifications": [n.to_dict() for n in created],
    })
