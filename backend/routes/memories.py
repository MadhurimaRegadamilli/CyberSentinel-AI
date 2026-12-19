from fastapi import APIRouter

from backend.database import store
from backend.services.hindsight_service import HindsightService

router = APIRouter(prefix="/api/memories", tags=["memory"])
hindsight = HindsightService()


@router.get("")
def list_memories() -> dict:
    return {
        "bank_memories": hindsight.list_memories(),
        "analyst_timeline": store.list_feedback(),
    }
