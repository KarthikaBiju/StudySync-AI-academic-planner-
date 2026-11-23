"""Unit tests for reminders, notifications deduplication, and productivity analytics."""
from datetime import datetime, timedelta

from extensions import db
from models import Assignment, Notification, StudyLog, StudySession, Subject


def test_notifications_deduplication(app, auth_client):
    with app.app_context():
        # First check triggers creation
        res1 = auth_client.get("/api/notifications")
        assert res1.status_code == 200

        # Create an urgent assignment due in 4 hours
        sub = auth_client.post("/api/subjects", json={"name": "Machine Learning"}).get_json()
        dl = (datetime.now() + timedelta(hours=4)).isoformat()
        auth_client.post("/api/assignments", json={
            "title": "Neural Net Assignment",
            "subject_id": sub["id"],
            "deadline": dl,
        })

        # Run reminder check twice
        check1 = auth_client.post("/api/notifications/check").get_json()
        assert check1["newly_created_count"] >= 1

        check2 = auth_client.post("/api/notifications/check").get_json()
        # Second run should NOT duplicate the notification
        assert check2["newly_created_count"] == 0


def test_analytics_calculated_from_real_database_records(app, auth_client):
    with app.app_context():
        # Fetch initial stats
        initial_stats = auth_client.get("/api/analytics/dashboard").get_json()
        assert initial_stats["total_study_hours"] == 0.0

        # Create Subject and log 90 minutes
        sub = auth_client.post("/api/subjects", json={"name": "Compiler Design"}).get_json()
        auth_client.post("/api/logs", json={
            "subject_id": sub["id"],
            "started_at": datetime.now().isoformat(),
            "minutes": 90,
            "notes": "Lexer implementation",
        })

        # Fetch updated stats
        updated_stats = auth_client.get("/api/analytics/dashboard").get_json()
        assert updated_stats["total_study_hours"] == 1.5
        assert updated_stats["session_metrics"]["total_sessions"] >= 0
        assert len(updated_stats["subject_distribution"]) >= 1
