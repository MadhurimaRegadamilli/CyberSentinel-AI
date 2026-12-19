from typing import Literal

from fastapi import APIRouter, HTTPException, Query

from backend.agents.orchestrator import InvestigationOrchestrator, risk_band
from backend.agents.sentinel import SentinelAgent
from backend.database import store
from backend.schemas.api import InvestigationRequest

router = APIRouter(prefix="/api/events", tags=["events"])
orchestrator = InvestigationOrchestrator()
sentinel = SentinelAgent()


def present_event(event: dict) -> dict:
    signal = sentinel.analyze(event)
    return {**event, "sentinel_signal": signal["risk_score"], "risk_band": risk_band(signal["risk_score"])}


@router.get("")
def list_events(
    query: str = Query(default="", max_length=100),
    risk: Literal["all", "low", "medium", "high"] = "all",
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> dict:
    events = store.list_events()
    if query:
        normalized = query.casefold()
        events = [
            event
            for event in events
            if normalized in " ".join(
                (event["employee"], event["city"], event["device"], event["event_id"])
            ).casefold()
        ]
    if risk != "all":
        events = [
            event
            for event in events
            if risk_band(sentinel.analyze(event)["risk_score"]) == risk
        ]
    total = len(events)
    return {"items": [present_event(event) for event in events[offset : offset + limit]], "total": total}


@router.get("/{event_id}")
def get_event(event_id: str) -> dict:
    event = store.get_event(event_id)
    if event is None:
        raise HTTPException(status_code=404, detail="Synthetic login event not found.")
    return present_event(event)


@router.post("/{event_id}/investigate")
def investigate_event(event_id: str, request: InvestigationRequest) -> dict:
    try:
        return orchestrator.investigate(event_id, request.memory_enabled)
    except KeyError as error:
        raise HTTPException(status_code=404, detail="Synthetic login event not found.") from error
