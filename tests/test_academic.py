"""Unit tests for subjects, topics, assignments, examinations, and availability."""
from datetime import datetime, timedelta


def test_subject_and_topic_lifecycle(auth_client):
    # 1. Create Subject
    res = auth_client.post("/api/subjects", json={
        "name": "Data Structures",
        "difficulty": 4,
        "priority": 5,
        "color": "#3b82f6",
        "target_weekly_hours": 6.0,
    })
    assert res.status_code == 201
    sub = res.get_json()
    sub_id = sub["id"]
    assert sub["name"] == "Data Structures"

    # 2. Add Topic
    top_res = auth_client.post(f"/api/subjects/{sub_id}/topics", json={
        "name": "Binary Search Trees",
        "estimated_hours": 2.5,
        "status": "not_started",
    })
    assert top_res.status_code == 201
    top = top_res.get_json()
    top_id = top["id"]
    assert top["name"] == "Binary Search Trees"

    # 3. Update Topic
    up_top = auth_client.put(f"/api/topics/{top_id}", json={"status": "in_progress"})
    assert up_top.status_code == 200
    assert up_top.get_json()["status"] == "in_progress"


def test_assignment_lifecycle(auth_client):
    # Create Subject
    sub = auth_client.post("/api/subjects", json={"name": "Operating Systems", "difficulty": 4, "priority": 4}).get_json()

    dl = (datetime.now() + timedelta(days=3)).strftime("%Y-%m-%dT18:00:00")
    res = auth_client.post("/api/assignments", json={
        "title": "Kernel Process Scheduler",
        "subject_id": sub["id"],
        "kind": "assignment",
        "deadline": dl,
        "estimated_hours": 4.0,
        "priority": 5,
    })
    assert res.status_code == 201
    assign = res.get_json()
    assert assign["title"] == "Kernel Process Scheduler"
    assert assign["status"] == "pending"

    # Mark completed
    up = auth_client.put(f"/api/assignments/{assign['id']}", json={"status": "completed"})
    assert up.status_code == 200
    assert up.get_json()["status"] == "completed"
    assert up.get_json()["completed_at"] is not None


def test_examination_creation(auth_client):
    sub = auth_client.post("/api/subjects", json={"name": "Linear Algebra", "difficulty": 3, "priority": 3}).get_json()
    exam_dt = (datetime.now() + timedelta(days=10)).strftime("%Y-%m-%dT09:00:00")

    res = auth_client.post("/api/examinations", json={
        "title": "Midterm Examination",
        "subject_id": sub["id"],
        "exam_type": "internal",
        "exam_date": exam_dt,
        "duration_minutes": 120,
    })
    assert res.status_code == 201
    exam = res.get_json()
    assert exam["title"] == "Midterm Examination"
    assert exam["duration_minutes"] == 120
