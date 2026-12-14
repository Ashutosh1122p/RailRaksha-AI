from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.safety import RuleCheckResponse, RulesetIn


class OptimizeRequest(BaseModel):
    version_code: str
    ruleset: RulesetIn = Field(default_factory=RulesetIn)


class RequestOut(BaseModel):
    request_code: str
    section_code: str
    work_category: str
    duration_minutes: int
    earliest_start: datetime
    latest_start: datetime
    preferred_start: datetime | None
    priority: str | None


class PartOut(BaseModel):
    request_code: str
    work_category: str
    start: datetime
    end: datetime


class BlockOut(BaseModel):
    block_code: str
    section_code: str
    start: datetime
    end: datetime
    kind: str
    shift_minutes: int
    explanation: str
    parts: list[PartOut]
    checks: list[RuleCheckResponse]


class UnscheduledOut(BaseModel):
    request_code: str
    reason: str


class PlanOut(BaseModel):
    run_code: str
    method: str
    status: str
    metrics: dict[str, int]
    blocks: list[BlockOut]
    unscheduled: list[UnscheduledOut]


class ApprovedOut(BaseModel):
    block_code: str
    section_code: str
    start: datetime
    end: datetime


class OptimizeResponse(BaseModel):
    approved: list[ApprovedOut]
    baseline: PlanOut
    optimized: PlanOut