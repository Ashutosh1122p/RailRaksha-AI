from pydantic import BaseModel


class SectionResponse(BaseModel):
    id: int
    section_code: str
    from_station_code: str
    from_station_name: str
    to_station_code: str
    to_station_name: str
    division_code: str
    distance_km: float | None
    track_count: int
    status: str