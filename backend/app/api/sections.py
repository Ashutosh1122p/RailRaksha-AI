from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session, aliased

from app.database.connection import get_db
from app.models.railway_section import RailwaySection
from app.models.reference_data import RailwayDivision
from app.models.station import Station
from app.schemas.section import SectionResponse

router = APIRouter(prefix="/api/sections", tags=["Sections"])


@router.get("/", response_model=list[SectionResponse])
def list_sections(db: Session = Depends(get_db)):
    src = aliased(Station)
    dst = aliased(Station)
    rows = db.execute(
        select(RailwaySection, src, dst, RailwayDivision.division_code)
        .join(src, RailwaySection.from_station_id == src.id)
        .join(dst, RailwaySection.to_station_id == dst.id)
        .join(RailwayDivision, RailwaySection.division_id == RailwayDivision.id)
        .order_by(RailwaySection.section_code)
    ).all()
    return [
        SectionResponse(
            id=s.id,
            section_code=s.section_code,
            from_station_code=a.code,
            from_station_name=a.name,
            to_station_code=b.code,
            to_station_name=b.name,
            division_code=dc,
            distance_km=s.distance_km,
            track_count=s.track_count,
            status=s.status,
        )
        for s, a, b, dc in rows
    ]