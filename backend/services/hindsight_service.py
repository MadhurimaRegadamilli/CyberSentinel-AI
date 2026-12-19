import logging
import re
from typing import Any

from hindsight_client import Hindsight

from backend.config import get_settings
from backend.services.provider_errors import ProviderUnavailable

logger = logging.getLogger(__name__)
MEMORY_SCOPE = ["app:cybersentinel-ai"]


def employee_scope(employee: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", employee.casefold()).strip("-")
    return f"employee:{slug}"


class HindsightService:
    def _client(self) -> Hindsight:
        settings = get_settings()
        if not all(
            (settings.hindsight_api_key, settings.hindsight_api_url, settings.hindsight_bank_id)
        ):
            raise ProviderUnavailable("Hindsight credentials are not configured.")
        return Hindsight(
            base_url=settings.hindsight_api_url,
            api_key=settings.hindsight_api_key,
            timeout=30.0,
        )

    def recall(self, query: str, employee: str) -> list[dict[str, Any]]:
        settings = get_settings()
        try:
            with self._client() as client:
                response = client.recall(
                    bank_id=settings.hindsight_bank_id,
                    query=query,
                    budget="mid",
                    max_tokens=1500,
                    tags=[*MEMORY_SCOPE, employee_scope(employee)],
                    tags_match="all_strict",
                )
            return [
                {
                    "id": item.id,
                    "text": item.text,
                    "type": item.type,
                    "occurred_start": item.occurred_start,
                    "metadata": item.metadata,
                }
                for item in response.results
                if (getattr(item, "metadata", None) or {}).get("source")
                == "CyberSentinel analyst feedback"
                and (getattr(item, "metadata", None) or {}).get("employee") == employee
            ]
        except ProviderUnavailable:
            raise
        except Exception as error:
            logger.exception("Hindsight recall failed.")
            raise ProviderUnavailable("Hindsight recall failed; no memory fallback was used.") from error

    def reflect(self, query: str, employee: str) -> str:
        settings = get_settings()
        try:
            with self._client() as client:
                response = client.reflect(
                    bank_id=settings.hindsight_bank_id,
                    query=query,
                    budget="low",
                    max_tokens=700,
                    tags=[*MEMORY_SCOPE, employee_scope(employee)],
                    tags_match="all_strict",
                )
            return response.text
        except ProviderUnavailable:
            raise
        except Exception as error:
            logger.exception("Hindsight reflect failed.")
            raise ProviderUnavailable("Hindsight reflection failed.") from error

    def retain_feedback(self, feedback: dict[str, Any], event: dict[str, Any]) -> None:
        settings = get_settings()
        action = feedback["action"]
        if action == "outdated":
            content = (
                f"Analyst marked prior memory for synthetic event {event['event_id']} as outdated. "
                f"Do not treat that prior assessment as current evidence. Analyst note: {feedback['note']}"
            )
        else:
            content = (
                f"Analyst {action} the assessment for synthetic login event {event['event_id']} "
                f"for {event['employee']}. Verified outcome: {feedback['verified_outcome']}. "
                f"Analyst note: {feedback['note']}"
            )
        try:
            with self._client() as client:
                client.retain(
                    bank_id=settings.hindsight_bank_id,
                    content=content,
                    context="analyst-verified synthetic login investigation",
                    document_id=f"feedback-{feedback['feedback_id']}",
                    tags=[*MEMORY_SCOPE, employee_scope(event["employee"])],
                    metadata={
                        "event_id": event["event_id"],
                        "action": action,
                        "verified_outcome": feedback.get("verified_outcome") or "",
                        "employee": event["employee"],
                        "city": event["city"],
                        "device": event["device"],
                        "source": "CyberSentinel analyst feedback",
                    },
                )
        except ProviderUnavailable:
            raise
        except Exception as error:
            logger.exception("Hindsight retain failed.")
            raise ProviderUnavailable("Hindsight could not retain analyst feedback.") from error

    def list_memories(self) -> list[dict[str, Any]]:
        settings = get_settings()
        try:
            with self._client() as client:
                response = client.list_memories(
                    bank_id=settings.hindsight_bank_id,
                    limit=100,
                    offset=0,
                    tags=MEMORY_SCOPE,
                    tags_match="all_strict",
                )
            memories = getattr(response, "memories", response)
            return [
                {
                    "id": getattr(item, "id", ""),
                    "text": getattr(item, "text", str(item)),
                    "type": getattr(item, "type", "memory"),
                    "metadata": getattr(item, "metadata", {}) or {},
                }
                for item in memories
                if (getattr(item, "metadata", None) or {}).get("source")
                == "CyberSentinel analyst feedback"
            ]
        except ProviderUnavailable:
            raise
        except Exception as error:
            logger.exception("Hindsight memory listing failed.")
            raise ProviderUnavailable("Hindsight could not list memories.") from error
