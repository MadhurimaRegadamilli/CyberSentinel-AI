from datetime import datetime, timezone
from time import perf_counter
from typing import Any
from uuid import uuid4

from backend.agents.cortex import CortexAgent
from backend.agents.guardian import GuardianAgent
from backend.agents.sentinel import SentinelAgent
from backend.database import store


class InvestigationOrchestrator:
    def __init__(
        self,
        sentinel: SentinelAgent | None = None,
        cortex: CortexAgent | None = None,
        guardian: GuardianAgent | None = None,
    ) -> None:
        self.sentinel = sentinel or SentinelAgent()
        self.cortex = cortex or CortexAgent()
        self.guardian = guardian or GuardianAgent()

    def investigate(self, event_id: str, memory_enabled: bool) -> dict[str, Any]:
        event = store.get_event(event_id)
        if event is None:
            raise KeyError(event_id)

        started = perf_counter()
        phase = perf_counter()
        sentinel = self.sentinel.analyze(event)
        sentinel_ms = round((perf_counter() - phase) * 1000, 2)

        phase = perf_counter()
        cortex = self.cortex.analyze(event, memory_enabled)
        cortex_ms = round((perf_counter() - phase) * 1000, 2)

        phase = perf_counter()
        assessment = self.guardian.assess(event, sentinel, cortex)
        guardian_ms = round((perf_counter() - phase) * 1000, 2)
        total_ms = round((perf_counter() - started) * 1000, 2)

        result = {
            "investigation_id": str(uuid4()),
            "event": event,
            "memory_enabled": memory_enabled,
            "sentinel": sentinel,
            "cortex": cortex,
            "guardian": {
                "agent": self.guardian.name,
                **assessment.model_dump(),
                "verdict": risk_band(assessment.risk_score),
                "human_review_required": True,
            },
            "timings_ms": {
                "sentinel": sentinel_ms,
                "cortex": cortex_ms,
                "guardian": guardian_ms,
                "total": total_ms,
            },
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        store.save_investigation(result)
        return result


def risk_band(score: int) -> str:
    if score >= 70:
        return "high"
    if score >= 40:
        return "medium"
    return "low"
