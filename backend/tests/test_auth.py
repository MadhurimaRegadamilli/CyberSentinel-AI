import pytest
from fastapi.testclient import TestClient

from backend.config import get_settings
from backend.main import app


@pytest.fixture
def raw_client(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'auth.sqlite3'}")
    monkeypatch.setenv("AUTH_SECRET", "test-secret")
    get_settings.cache_clear()
    with TestClient(app) as client:
        yield client
    get_settings.cache_clear()


def register(client, email="analyst@company.com", password="correct-horse"):
    return client.post("/api/auth/register", json={"email": email, "name": "Ana", "password": password})


def test_api_requires_sign_in(raw_client):
    assert raw_client.get("/api/events").status_code == 401
    assert raw_client.get("/api/health").status_code == 200


def test_register_login_and_access(raw_client):
    assert register(raw_client).status_code == 201
    login = raw_client.post("/api/auth/login", json={"email": "ANALYST@company.com", "password": "correct-horse"})
    assert login.status_code == 200
    headers = {"Authorization": f"Bearer {login.json()['token']}"}
    assert raw_client.get("/api/auth/me", headers=headers).json()["user"]["name"] == "Ana"
    assert raw_client.get("/api/events", headers=headers).status_code == 200


def test_wrong_password_duplicate_and_short_password(raw_client):
    register(raw_client)
    bad = raw_client.post("/api/auth/login", json={"email": "analyst@company.com", "password": "nope"})
    assert bad.status_code == 401
    assert register(raw_client).status_code == 409
    assert register(raw_client, email="b@company.com", password="short").status_code == 422


def test_tampered_token_rejected(raw_client):
    token = register(raw_client).json()["token"]
    forged = token[:-3] + ("AAA" if not token.endswith("AAA") else "BBB")
    assert raw_client.get("/api/events", headers={"Authorization": f"Bearer {forged}"}).status_code == 401