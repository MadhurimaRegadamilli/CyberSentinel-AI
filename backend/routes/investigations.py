from datetime import datetime, timezone
from uuid import uuid4

from fastapi import APIRouter, HTTPException, Query

from backend.agents.orchestrator import InvestigationOrchestrator
from backend.database import store
from backend.schemas.api import FeedbackRequest
from backend.services.hindsight_service import HindsightService

router = APIRouter(prefix="/api/investigations", tags=["investigations"])
orchestrator = InvestigationOrchestrator()
hindsight = HindsightService()


@router.get("")
def list_investigations(limit: int = Query(default=100, ge=1, le=200)) -> dict:
    return {"items": store.list_investigations(limit)}


@router.post("/compare/{event_id}")
def compare_memory(event_id: str) -> dict:
    if store.get_event(event_id) is None:
        raise HTTPException(status_code=404, detail="Synthetic login event not found.")
    with_memory = orchestrator.investigate(event_id, True)
    without_memory = orchestrator.investigate(event_id, False)
    return {"event_id": event_id, "with_memory": with_memory, "without_memory": without_memory}


@router.get("/{investigation_id}")
def get_investigation(investigation_id: str) -> dict:
    result = store.get_investigation(investigation_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Investigation not found.")
    result["feedback"] = store.list_feedback(investigation_id)
    return result


@router.post("/{investigation_id}/feedback")
def add_feedback(investigation_id: str, request: FeedbackRequest) -> dict:
    investigation = store.get_investigation(investigation_id)
    if investigation is None:
        raise HTTPException(status_code=404, detail="Investigation not found.")

    feedback = {
        "feedback_id": str(uuid4()),
        "action": request.action,
        "verified_outcome": request.verified_outcome,
        "note": request.note,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    hindsight.retain_feedback(feedback, investigation["event"])
    saved = store.save_feedback(
        investigation_id=investigation_id,
        event_id=investigation["event"]["event_id"],
        action=request.action,
        verified_outcome=request.verified_outcome,
        note=request.note,
        feedback_id=feedback["feedback_id"],
        created_at=feedback["created_at"],
    )
    return {"feedback": saved, "memory_retained": True}
