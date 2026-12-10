from datetime import date, datetime

from pydantic import BaseModel


class TrainResponse(BaseModel):
    id: int
    train_number: str
    train_name: str
    category: str | None
    is_active: bool
    movement_count: int


class VersionResponse(BaseModel):
    id: int
    version_code: str
    source_name: str
    effective_from: date
    effective_to: date | None
    status: str


class MovementResponse(BaseModel):
    sequence_no: int
    version_code: str
    section_code: str
    from_station_name: str
    to_station_name: str
    planned_entry_at: datetime
    planned_exit_at: datetime
    direction: str | None
    