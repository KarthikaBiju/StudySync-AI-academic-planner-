"""Analytics and recommendations API routes."""
from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required

from models import (
    Assignment,
    Examination,
    RevisionRecord,
    StudyLog,
    StudySession,
    Subject,
    Topic,
)
from algorithms.recommendations import RecommendationEngine
from services.analytics_service import get_student_dashboard_analytics
from utils.auth import current_user_id

bp = Blueprint("analytics", __name__, url_prefix="/api")


@bp.get("/analytics/dashboard")
@jwt_required()
def dashboard_analytics():
    uid = current_user_id()
    data = get_student_dashboard_analytics(uid)
    return jsonify(data)


@bp.get("/recommendations")
@jwt_required()
def get_recommendations():
    uid = current_user_id()

    subjects = [s.to_dict(with_topics=True) for s in Subject.query.filter_by(user_id=uid).all()]
    topics = [t.to_dict() for t in Topic.query.filter_by(user_id=uid).all()]
    assignments = [a.to_dict() for a in Assignment.query.filter_by(user_id=uid).all()]
    examinations = [e.to_dict() for e in Examination.query.filter_by(user_id=uid).all()]

    revisions_due = [r.to_dict() for r in RevisionRecord.query.filter_by(user_id=uid).all()]
    study_logs = [l.to_dict() for l in StudyLog.query.filter_by(user_id=uid).all()]
    missed_sessions = [s.to_dict() for s in StudySession.query.filter_by(user_id=uid, status="missed").all()]

    result = RecommendationEngine.generate_recommendations(
        subjects=subjects,
        topics=topics,
        assignments=assignments,
        examinations=examinations,
        revisions_due=revisions_due,
        study_logs=study_logs,
        missed_sessions=missed_sessions,
    )
    return jsonify(result)
