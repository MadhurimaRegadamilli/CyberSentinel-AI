from typing import Any

from backend.schemas.api import GuardianAssessment
from backend.services.groq_service import GroqService


class GuardianAgent:
    name = "Guardian"

    def __init__(self, groq: GroqService | None = None) -> None:
        self.groq = groq or GroqService()

    def assess(
        self,
        event: dict[str, Any],
        sentinel: dict[str, Any],
        cortex: dict[str, Any],
    ) -> GuardianAssessment:
        assessment = self.groq.assess(
            event=event,
            sentinel=sentinel,
            memories=cortex["memories"],
            reflection=cortex["reflection"],
        )
        has_profile_feedback = any(
            memory.get("metadata", {}).get("source") == "CyberSentinel analyst feedback"
            and memory.get("metadata", {}).get("verified_outcome") in {"legitimate", "attack"}
            and memory.get("metadata", {}).get("employee") == event["employee"]
            and memory.get("metadata", {}).get("city") == event["city"]
            and memory.get("metadata", {}).get("device") == event["device"]
            for memory in cortex["memories"]
        )
        if not has_profile_feedback and assessment.risk_score < sentinel["risk_score"]:
            assessment = assessment.model_copy(
                update={
                    "risk_score": sentinel["risk_score"],
                    "explanation": (
                        f"{assessment.explanation} The final score was kept at Sentinel's "
                        f"{sentinel['risk_score']}/100 evidence floor because no matching "
                        "analyst-verified profile memory was available."
                    ),
                }
            )
        return assessment
