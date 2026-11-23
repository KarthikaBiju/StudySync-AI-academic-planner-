"""Unit tests for student authentication and profile management."""
import pytest


def test_student_registration_success(client):
    payload = {
        "email": "jane@college.edu",
        "password": "SecurePassword1!",
        "name": "Jane Doe",
        "institution": "State University",
        "course": "Data Science",
        "semester": 4,
        "daily_study_hours": 5.0,
        "preferred_start_time": "08:30",
        "preferred_end_time": "22:00",
        "session_minutes": 60,
        "min_session_minutes": 30,
        "max_session_minutes": 120,
        "break_minutes": 15,
    }
    res = client.post("/api/auth/register", json=payload)
    assert res.status_code == 201
    body = res.get_json()
    assert "token" in body
    assert body["user"]["email"] == "jane@college.edu"
    assert body["profile"]["name"] == "Jane Doe"
    assert body["preferences"]["theme"] == "system"


def test_duplicate_registration_fails(client):
    payload = {
        "email": "duplicate@college.edu",
        "password": "Password123!",
        "name": "Student A",
    }
    res1 = client.post("/api/auth/register", json=payload)
    assert res1.status_code == 201

    res2 = client.post("/api/auth/register", json=payload)
    assert res2.status_code == 409


def test_login_success_and_failure(client):
    client.post("/api/auth/register", json={
        "email": "login_test@college.edu",
        "password": "ValidPassword123!",
        "name": "Login Tester",
    })

    # Wrong password
    bad = client.post("/api/auth/login", json={
        "email": "login_test@college.edu",
        "password": "WrongPassword!",
    })
    assert bad.status_code == 401

    # Correct credentials
    good = client.post("/api/auth/login", json={
        "email": "login_test@college.edu",
        "password": "ValidPassword123!",
    })
    assert good.status_code == 200
    assert "token" in good.get_json()


def test_me_endpoint_requires_jwt(client, auth_client):
    # Unauthenticated
    unauth = client.get("/api/auth/me")
    assert unauth.status_code == 401

    # Authenticated
    auth = auth_client.get("/api/auth/me")
    assert auth.status_code == 200
    assert auth.get_json()["user"]["email"] == "student@university.edu"
