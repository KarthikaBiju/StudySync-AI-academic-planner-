"""Unit tests for the Spaced Repetition Revision Planner."""
from datetime import datetime, timedelta

from algorithms.revision_planner import compute_next_revision


def test_spaced_repetition_difficult_ratings_reset():
    # Very difficult (1)
    res_1 = compute_next_revision(understanding=1, current_repetitions=4, current_ease_factor=2.5)
    assert res_1.repetitions == 0
    assert res_1.interval_days == 1
    assert res_1.ease_factor < 2.5

    # Difficult (2)
    res_2 = compute_next_revision(understanding=2, current_repetitions=3, current_ease_factor=2.3)
    assert res_2.repetitions == 0
    assert res_2.interval_days == 1


def test_spaced_repetition_successful_progression():
    # First success
    res_step1 = compute_next_revision(understanding=4, current_repetitions=0, current_ease_factor=2.5)
    assert res_step1.repetitions == 1
    assert res_step1.interval_days == 1

    # Second success (Good)
    res_step2 = compute_next_revision(understanding=4, current_repetitions=1, current_ease_factor=res_step1.ease_factor)
    assert res_step2.repetitions == 2
    assert res_step2.interval_days == 6

    # Third success (Excellent)
    res_step3 = compute_next_revision(
        understanding=5,
        current_repetitions=2,
        current_ease_factor=res_step2.ease_factor,
        last_interval_days=6,
    )
    assert res_step3.repetitions == 3
    assert res_step3.interval_days > 6
    assert res_step3.ease_factor >= res_step2.ease_factor


def test_revisions_api_endpoints(auth_client):
    # Create Subject & Topic
    sub = auth_client.post("/api/subjects", json={"name": "Software Engineering"}).get_json()
    top = auth_client.post(f"/api/subjects/{sub['id']}/topics", json={"name": "Design Patterns"}).get_json()

    # Log Revision
    res = auth_client.post("/api/revisions/log", json={
        "topic_id": top["id"],
        "understanding": 4,
    })
    assert res.status_code == 201
    record = res.get_json()
    assert record["understanding"] == 4
    assert record["interval_days"] == 1

    # Check /api/revisions
    all_revs = auth_client.get("/api/revisions").get_json()
    assert len(all_revs) == 1
