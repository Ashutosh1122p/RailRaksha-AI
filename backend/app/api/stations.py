from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.reference_data import RailwayDivision
from app.models.station import Station
from app.schemas.station import StationResponse

router = APIRouter(prefix="/api/stations", tags=["Stations"])


@router.get("/", response_model=list[StationResponse])
def list_stations(db: Session = Depends(get_db)):
    rows = db.execute(
        select(Station, RailwayDivision.division_code)
        .join(RailwayDivision, Station.division_id == RailwayDivision.id)
        .order_by(Station.code)
    ).all()
    return [
        StationResponse(id=s.id, code=s.code, name=s.name, city=s.city, division_code=dc)
        for s, dc in rows
    ]
