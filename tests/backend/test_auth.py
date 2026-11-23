from extensions import db
from models import User
from tests.backend.conftest import register


def test_register_hashes_password_and_returns_token(client, app):
    r = register(client)
    assert r.status_code == 201
    assert r.get_json()["token"]
    with app.app_context():
        user = User.query.filter_by(email="a@example.com").one()
        assert user.password_hash != "Passw0rdX"
        assert user.check_password("Passw0rdX")


def test_duplicate_email_rejected_case_insensitively(client):
    register(client)
    assert register(client, email="A@Example.com").status_code == 409


def test_weak_password_and_bad_email_rejected(client):
    r = register(client, password="short")
    assert r.status_code == 422 and "password" in r.get_json()["details"]
    assert "email" in register(client, email="not-an-email").get_json()["details"]


def test_register_rejects_inconsistent_session_lengths(client):
    r = register(client, session_minutes=200, max_session_minutes=100)
    assert r.status_code == 422
    assert client.post("/api/auth/login", json={"email": "a@example.com", "password": "Passw0rdX"}).status_code == 401


def test_login_success_and_failures(client):
    register(client)
    ok = client.post("/api/auth/login", json={"email": "a@example.com", "password": "Passw0rdX"})
    assert ok.status_code == 200 and ok.get_json()["token"]
    bad = client.post("/api/auth/login", json={"email": "a@example.com", "password": "wrong-pass1"})
    unknown = client.post("/api/auth/login", json={"email": "z@example.com", "password": "wrong-pass1"})
    assert bad.status_code == unknown.status_code == 401
    assert bad.get_json() == unknown.get_json()  # no account enumeration


def test_protected_routes_need_token(client):
    for path in ("/api/auth/me", "/api/profile", "/api/subjects", "/api/availability"):
        assert client.get(path).status_code == 401


def test_me_returns_profile_with_defaults(client, headers):
    body = client.get("/api/auth/me", headers=headers).get_json()
    assert body["profile"]["name"] == "Asha"
    assert body["profile"]["session_minutes"] == 60
    assert body["preferences"]["theme"] == "system"
