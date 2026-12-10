from pydantic import BaseModel


class StationResponse(BaseModel):
    id: int
    code: str
    name: str
    city: str | None
    division_code: str
