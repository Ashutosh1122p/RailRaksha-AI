from datetime import datetime

from pydantic import BaseModel, ConfigDict


class AuditRow(BaseModel):
    id: int
    created_at: datetime
    actor_reference: str | None
    action: str
    entity_type: str
    entity_id: str | None
    old_value: str | None
    new_value: str | None
    description: str | None

    model_config = ConfigDict(from_attributes=True)


class RunRow(BaseModel):
    run_code: str
    method: str
    version_code: str
    status: str
    solver_status: str | None
    created_at: datetime
    metrics: dict[str, int]
    blocks_total: int
    awaiting: int
    approved: int
    rejected: int
    unscheduled_recorded: int