from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class InvestigationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    memory_enabled: bool = True


class FeedbackRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    action: Literal["confirmed", "corrected", "outdated"]
    verified_outcome: Literal["legitimate", "attack"] | None = None
    note: str = Field(min_length=3, max_length=1000)

    @model_validator(mode="after")
    def require_outcome_for_verification(self) -> "FeedbackRequest":
        if self.action != "outdated" and self.verified_outcome is None:
            raise ValueError("verified_outcome is required when confirming or correcting an incident.")
        return self


class GuardianAssessment(BaseModel):
    risk_score: int = Field(ge=0, le=100)
    explanation: str = Field(min_length=10, max_length=1600)
    recommended_actions: list[str] = Field(min_length=1, max_length=6)
