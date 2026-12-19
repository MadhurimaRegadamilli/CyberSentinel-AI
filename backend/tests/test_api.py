from datetime import datetime, timezone
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from backend.config import get_settings
from backend.database import store
from backend.main import app
from backend.services import auth
from backend.services.provider_errors import ProviderUnavailable


@pytest.fixture
def client(tmp_path, monkeypatch):
    database_path = tmp_path / "test.sqlite3"
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{database_path}")
    get_settings.cache_clear()
    app.dependency_overrides[auth.require_user] = lambda: {"user_id": "test", "email": "t@t.io", "name": "Test"}
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    get_settings.cache_clear()


def test_api_serves_synthetic_events_without_ground_truth(client):
    response = client.get("/api/events?limit=100")
    assert response.status_code == 200
    assert response.json()["total"] == 50
    assert all("verified_outcome" not in event for event in response.json()["items"])


def test_missing_event_returns_404(client):
    response = client.get("/api/events/not-a-synthetic-event")
    assert response.status_code == 404


def test_provider_failure_is_reported_as_503(client, monkeypatch):
    def fail(*_args, **_kwargs):
        raise ProviderUnavailable("Groq could not provide a valid assessment.")

    monkeypatch.setattr("backend.routes.events.orchestrator.investigate", fail)
    response = client.post(
        "/api/events/evt-001/investigate",
        json={"memory_enabled": False},
    )
    assert response.status_code == 503
    assert "assessment" in response.json()["detail"]


def test_feedback_is_retained_and_persisted_after_hindsight_succeeds(client, monkeypatch):
    event = store.get_event("evt-002")
    investigation_id = str(uuid4())
    investigation = {
        "investigation_id": investigation_id,
        "event": event,
        "memory_enabled": False,
        "sentinel": {"agent": "Sentinel", "risk_score": 0, "reasons": [], "baseline": {}},
        "cortex": {"agent": "Cortex", "enabled": False, "memories": [], "reflection": ""},
        "guardian": {
            "agent": "Guardian",
            "risk_score": 12,
            "verdict": "low",
            "explanation": "Synthetic baseline matches.",
            "recommended_actions": ["Review the profile."],
            "human_review_required": True,
        },
        "timings_ms": {"sentinel": 0, "cortex": 0, "guardian": 0, "total": 0},
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    store.save_investigation(investigation)
    retained = []
    monkeypatch.setattr(
        "backend.routes.investigations.hindsight.retain_feedback",
        lambda feedback, login: retained.append((feedback, login)),
    )

    response = client.post(
        f"/api/investigations/{investigation_id}/feedback",
        json={"action": "corrected", "verified_outcome": "legitimate", "note": "Analyst verified travel."},
    )

    assert response.status_code == 200
    assert response.json()["memory_retained"] is True
    assert len(retained) == 1
    assert retained[0][0]["feedback_id"] == response.json()["feedback"]["feedback_id"]
    assert store.list_feedback(investigation_id)[0]["verified_outcome"] == "legitimate"
