from typing import Any

from backend.services.hindsight_service import HindsightService


class CortexAgent:
    name = "Cortex"

    def __init__(self, hindsight: HindsightService | None = None) -> None:
        self.hindsight = hindsight or HindsightService()

    def analyze(self, event: dict[str, Any], enabled: bool) -> dict[str, Any]:
        if not enabled:
            return {
                "agent": self.name,
                "enabled": False,
                "memories": [],
                "reflection": "",
            }
        query = (
            f"Prior verified synthetic login incidents, corrected assessments, or outdated memories "
            f"for {event['employee']}; compare city {event['city']}, device {event['device']}, "
            f"and login hour {event['hour']} with previous evidence."
        )
        memories = self.hindsight.recall(query, event["employee"])
        reflection = self.hindsight.reflect(query, event["employee"])
        return {
            "agent": self.name,
            "enabled": True,
            "memories": memories,
            "reflection": reflection,
        }
