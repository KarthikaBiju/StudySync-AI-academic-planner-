"""Pytest configuration and shared test fixtures."""
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../backend")))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pytest
from app import create_app
from config import TestConfig
from extensions import db
from models import StudentProfile, Subject, User, UserPreference


@pytest.fixture
def app():
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def auth_client(client, app):
    """Registers and logs in a test user, returning client with JWT Authorization header."""
    reg_data = {
        "email": "student@university.edu",
        "password": "Password123!",
        "name": "Alex Student",
        "institution": "Tech Institute",
        "course": "Computer Science",
        "semester": 5,
        "daily_study_hours": 4.0,
        "preferred_start_time": "09:00",
        "preferred_end_time": "21:00",
        "session_minutes": 60,
        "min_session_minutes": 30,
        "max_session_minutes": 120,
        "break_minutes": 10,
    }
    res = client.post("/api/auth/register", json=reg_data)
    token = res.get_json()["token"]

    class AuthClientWrapper:
        def __init__(self, c, t):
            self.c = c
            self.t = t

        def get(self, *args, **kwargs):
            headers = kwargs.pop("headers", {})
            headers["Authorization"] = f"Bearer {self.t}"
            return self.c.get(*args, headers=headers, **kwargs)

        def post(self, *args, **kwargs):
            headers = kwargs.pop("headers", {})
            headers["Authorization"] = f"Bearer {self.t}"
            return self.c.post(*args, headers=headers, **kwargs)

        def put(self, *args, **kwargs):
            headers = kwargs.pop("headers", {})
            headers["Authorization"] = f"Bearer {self.t}"
            return self.c.put(*args, headers=headers, **kwargs)

        def delete(self, *args, **kwargs):
            headers = kwargs.pop("headers", {})
            headers["Authorization"] = f"Bearer {self.t}"
            return self.c.delete(*args, headers=headers, **kwargs)

    return AuthClientWrapper(client, token)
