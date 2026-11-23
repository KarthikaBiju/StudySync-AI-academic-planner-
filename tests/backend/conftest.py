import pytest

from app import create_app
from config import TestConfig
from extensions import db


@pytest.fixture()
def app():
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
    yield app
    with app.app_context():
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


def register(client, email="a@example.com", password="Passw0rdX", name="Asha", **extra):
    return client.post("/api/auth/register", json={"email": email, "password": password, "name": name, **extra})


def auth_header(client, email="a@example.com", **extra):
    token = register(client, email=email, **extra).get_json()["token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def headers(client):
    return auth_header(client)


@pytest.fixture()
def other_headers(client):
    return auth_header(client, email="b@example.com", name="Ben")
