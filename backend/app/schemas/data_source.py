from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class DataSourceCreate(BaseModel):
    source_code: str = Field(min_length=2, max_length=50)
    source_name: str = Field(min_length=2, max_length=200)
    source_type: str = Field(min_length=2, max_length=50)

    organization_name: str | None = None
    source_reference: str | None = None
    authorization_reference: str | None = None
    description: str | None = None


class DataSourceResponse(BaseModel):
    id: int
    source_code: str
    source_name: str
    source_type: str
    organization_name: str | None
    source_reference: str | None
    authorization_reference: str | None
    description: str | None
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)