from datetime import datetime

from pydantic import BaseModel, Field, model_validator

HHMM = r"^([01]\d|2[0-3]):[0-5]\d$"


class PeakWindowIn(BaseModel):
    start: str = Field(pattern=HHMM)
    end: str = Field(pattern=HHMM)


class RulesetIn(BaseModel):
    # Defaults match SafetyRuleset in engines/safety.py (test values, not official rules)
    name: str = Field(default="DEFAULT_TEST", max_length=60)
    min_gap_minutes: int = Field(default=10, ge=0, le=120)
    min_block_minutes: int = Field(default=15, ge=1, le=1440)
    max_block_minutes: int = Field(default=240, ge=1, le=1440)
    forbidden_sections: list[str] = Field(default_factory=list, max_length=50)
    peak_windows: list[PeakWindowIn] = Field(default_factory=list, max_length=10)
    max_concurrent_blocks: int = Field(default=1, ge=1, le=20)

    @model_validator(mode="after")
    def check(self):
        if self.min_block_minutes > self.max_block_minutes:
            raise ValueError("min_block_minutes must not exceed max_block_minutes.")
        for w in self.peak_windows:
            if w.start >= w.end:
                raise ValueError("Each peak window must end after it starts (same day).")
        return self


class ExistingBlockIn(BaseModel):
    block_code: str = Field(min_length=1, max_length=50)
    section_code: str = Field(min_length=1, max_length=30)
    start: datetime
    end: datetime


class ValidateBlockRequest(BaseModel):
    version_code: str
    section_code: str = Field(min_length=1, max_length=30)
    start: datetime
    end: datetime
    ruleset: RulesetIn = Field(default_factory=RulesetIn)
    existing_blocks: list[ExistingBlockIn] = Field(default_factory=list, max_length=50)


class RuleCheckResponse(BaseModel):
    rule: str
    passed: bool
    message: str


class ValidationResponse(BaseModel):
    approved: bool
    ruleset_name: str
    checks: list[RuleCheckResponse]