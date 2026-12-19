import json
from pathlib import Path

from backend.agents.orchestrator import risk_band
from backend.agents.cortex import CortexAgent
from backend.agents.guardian import GuardianAgent
from backend.agents.sentinel import SentinelAgent
from backend.schemas.api import FeedbackRequest, GuardianAssessment
from pydantic import ValidationError

ROOT = Path(__file__).resolve().parents[2]
EVENTS = json.loads((ROOT / "data" / "synthetic_logins.json").read_text(encoding="utf-8"))
VERIFIED = json.loads((ROOT / "data" / "verified_incidents.json").read_text(encoding="utf-8"))


def test_verified_fixture_covers_all_fifty_synthetic_events():
    assert len(EVENTS) == len(VERIFIED) == 50
    assert {event["event_id"] for event in EVENTS} == {
        outcome["event_id"] for outcome in VERIFIED
    }


def test_sentinel_distinguishes_baseline_from_multiple_deviations():
    agent = SentinelAgent()
    normal = next(event for event in EVENTS if event["verified_outcome"] == "legitimate")
    unusual = next(event for event in EVENTS if event["verified_outcome"] == "attack")

    assert agent.analyze(normal)["risk_score"] == 0
    unusual_result = agent.analyze(unusual)
    assert unusual_result["risk_score"] >= 30
    assert unusual_result["reasons"]


def test_risk_bands_have_expected_boundaries():
    assert [risk_band(score) for score in (0, 39, 40, 69, 70, 100)] == [
        "low",
        "low",
        "medium",
        "medium",
        "high",
        "high",
    ]


def test_feedback_requires_verified_outcome_unless_marking_outdated():
    try:
        FeedbackRequest(action="corrected", note="Wrong verdict")
    except ValidationError:
        pass
    else:
        raise AssertionError("Correction without a verified outcome must be rejected.")

    request = FeedbackRequest(action="outdated", note="Prior baseline is no longer current.")
    assert request.verified_outcome is None


def test_cortex_memory_off_never_calls_hindsight():
    class UnexpectedHindsight:
        def recall(self, _query):
            raise AssertionError("Memory-disabled analysis must not query Hindsight.")

        def reflect(self, _query):
            raise AssertionError("Memory-disabled analysis must not reflect.")

    result = CortexAgent(UnexpectedHindsight()).analyze(EVENTS[0], enabled=False)
    assert result == {
        "agent": "Cortex",
        "enabled": False,
        "memories": [],
        "reflection": "",
    }


def test_guardian_does_not_downgrade_sentinel_without_matching_verified_memory():
    class LowRiskModel:
        def assess(self, **_kwargs):
            return GuardianAssessment(
                risk_score=0,
                explanation="No matching history is available for this event.",
                recommended_actions=["Ask the employee to verify the login."],
            )

    event = next(item for item in EVENTS if item["verified_outcome"] == "attack")
    sentinel = SentinelAgent().analyze(event)
    assessment = GuardianAgent(LowRiskModel()).assess(
        event,
        sentinel,
        {"memories": [], "reflection": ""},
    )
    assert assessment.risk_score == sentinel["risk_score"]
    assert "evidence floor" in assessment.explanation
