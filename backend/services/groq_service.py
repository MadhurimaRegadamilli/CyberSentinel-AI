import json
import logging
from typing import Any

from groq import Groq

from backend.config import get_settings
from backend.schemas.api import GuardianAssessment
from backend.services.provider_errors import ProviderUnavailable

logger = logging.getLogger(__name__)


class GroqService:
    def assess(
        self,
        event: dict[str, Any],
        sentinel: dict[str, Any],
        memories: list[dict[str, Any]],
        reflection: str,
    ) -> GuardianAssessment:
        settings = get_settings()
        if not settings.groq_api_key:
            raise ProviderUnavailable("Groq API key is not configured.")
        evidence = {
            "synthetic_login": event,
            "sentinel_findings": sentinel,
            "recalled_historical_evidence": memories,
            "hindsight_reflection": reflection,
        }
        system_message = (
            "You are Guardian, a cautious human-review support agent for defensive synthetic-login "
            "monitoring. Produce only JSON matching this schema: "
            '{"risk_score": integer 0..100, "explanation": string, '
            '"recommended_actions": array of 1..6 strings}. Use only supplied evidence. '
            "Explicitly note uncertainty and conflicting or outdated memory. Recommendations must "
            "be advisory and require a human; never claim an action was executed or recommend "
            "automatic blocking. Do not invent historical facts."
        )
        try:
            with Groq(api_key=settings.groq_api_key, timeout=30.0) as client:
                response = client.chat.completions.create(
                    model=settings.groq_model,
                    messages=[
                        {"role": "system", "content": system_message},
                        {"role": "user", "content": json.dumps(evidence, ensure_ascii=True)},
                    ],
                    response_format={"type": "json_object"},
                    max_tokens=700,
                )
            content = response.choices[0].message.content if response.choices else None
            if not content:
                raise ValueError("Groq returned an empty assessment.")
            return GuardianAssessment.model_validate(json.loads(content))
        except ProviderUnavailable:
            raise
        except Exception as error:
            logger.exception("Groq assessment failed.")
            raise ProviderUnavailable("Groq could not provide a valid assessment.") from error
