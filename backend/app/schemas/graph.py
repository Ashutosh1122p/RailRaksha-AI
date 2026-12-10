from datetime import datetime

from pydantic import BaseModel


class GraphStation(BaseModel):
    code: str
    name: str
    y: float


class GraphSection(BaseModel):
    section_code: str
    y0: float
    y1: float


class GraphSegment(BaseModel):
    train_number: str
    category: str | None
    direction: str | None
    section_code: str
    start: datetime
    end: datetime
    y0: float
    y1: float


class GraphResponse(BaseModel):
    unit: str
    stations: list[GraphStation]
    sections: list[GraphSection]
    segments: list[GraphSegment]
    unplaced_sections: list[str]