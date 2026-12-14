from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator

class DecisionRequest(BaseModel):
    block_code: str = Field(min_length=1, max_length=50)
    decision: Literal["APPROVED", "REJECTED"]
    comments: str | None = Field(default=None, max_length=1000)

    @field_validator("comments")
    @classmethod
    def clean(cls, v):
        if v is None:
            return None
        v = v.strip()
        return v or None

    @model_validator(mode="after")
    def need_reason(self):
        if self.decision == "REJECTED" and (not self.comments or len(self.comments) < 3):
            raise ValueError("A comment (at least 3 characters) is required when rejecting a block.")
        return self


class DecisionResponse(BaseModel):
    block_code: str
    decision: str
    officer_reference: str
    comments: str | None
    decided_at: datetime
    block_status: str


class BlockRow(BaseModel):
    block_code: str
    run_code: str
    method: str
    section_code: str
    start: datetime
    end: datetime
    duration_minutes: int
    status: str
    explanation: str | None
    validation_status: str | None
    decision: str | None
    officer_reference: str | None
    comments: str | None
    decided_at: datetime | None