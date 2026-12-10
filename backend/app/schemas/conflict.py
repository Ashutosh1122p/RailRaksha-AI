from datetime import datetime

from pydantic import BaseModel, Field


class ConflictResponse(BaseModel):
    kind: str
    severity: str
    section_code: str
    start: datetime
    end: datetime
    trains: list[str]
    explanation: str


class BlockCheckRequest(BaseModel):
    version_code: str
    section_code: str = Field(min_length=1, max_length=30)
    start: datetime
    end: datetime
    buffer_minutes: int = Field(default=0, ge=0, le=120)


class BlockCheckResponse(BaseModel):
    safe: bool
    conflicts: list[ConflictResponse]