from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.core.security import planner_only
from app.schemas.data_source import (
    DataSourceCreate,
    DataSourceResponse,
)
from app.services.data_source_service import (
    register_data_source,
    get_all_data_sources,
)

router = APIRouter(
    prefix="/api/data-sources",
    tags=["Data Sources"]
)


@router.post(
    "/",
    response_model=DataSourceResponse,
    status_code=201,
    dependencies=[Depends(planner_only)],
)
def create_data_source(
    source_data: DataSourceCreate,
    db: Session = Depends(get_db)
):
    return register_data_source(db, source_data)


@router.get(
    "/",
    response_model=list[DataSourceResponse]
)
def list_data_sources(
    db: Session = Depends(get_db)
):
    return get_all_data_sources(db)