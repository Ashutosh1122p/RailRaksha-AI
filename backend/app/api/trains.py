from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session, aliased

from app.database.connection import get_db
from app.models.railway_section import RailwaySection
from app.models.station import Station
from app.models.timetable_version import TimetableVersion
from app.models.train import Train
from app.models.train_movement import TrainMovement
from app.schemas.train import MovementResponse, TrainResponse, VersionResponse

router = APIRouter(prefix="/api", tags=["Trains"])


@router.get("/trains", response_model=list[TrainResponse])
def list_trains(db: Session = Depends(get_db)):
    rows = db.execute(
        select(Train, func.count(TrainMovement.id))
        .outerjoin(TrainMovement, TrainMovement.train_id == Train.id)
        .group_by(Train.id)
        .order_by(Train.train_number)
    ).all()
    return [
        TrainResponse(id=t.id, train_number=t.train_number, train_name=t.train_name,
                      category=t.train_category, is_active=t.is_active, movement_count=c)
        for t, c in rows
    ]


@router.get("/trains/{train_number}/movements", response_model=list[MovementResponse])
def train_journey(train_number: str, version: str | None = None,
                  db: Session = Depends(get_db)):
    train = db.scalar(select(Train).where(Train.train_number == train_number))
    if not train:
        raise HTTPException(status_code=404, detail="Train not found.")

    src = aliased(Station)
    dst = aliased(Station)
    stmt = (
        select(TrainMovement, TimetableVersion.version_code,
               RailwaySection.section_code, src.name, dst.name)
        .join(TimetableVersion, TrainMovement.timetable_version_id == TimetableVersion.id)
        .join(RailwaySection, TrainMovement.section_id == RailwaySection.id)
        .join(src, RailwaySection.from_station_id == src.id)
        .join(dst, RailwaySection.to_station_id == dst.id)
        .where(TrainMovement.train_id == train.id)
        .order_by(TimetableVersion.version_code, TrainMovement.sequence_no)
    )
    if version:
        stmt = stmt.where(TimetableVersion.version_code == version)

    return [
        MovementResponse(
            sequence_no=m.sequence_no, version_code=vc, section_code=sc,
            from_station_name=a, to_station_name=b,
            planned_entry_at=m.planned_entry_at, planned_exit_at=m.planned_exit_at,
            direction=m.direction,
        )
        for m, vc, sc, a, b in db.execute(stmt).all()
    ]


@router.get("/timetable-versions", response_model=list[VersionResponse])
def list_versions(db: Session = Depends(get_db)):
    rows = db.scalars(select(TimetableVersion).order_by(TimetableVersion.version_code)).all()
    return [
        VersionResponse(id=v.id, version_code=v.version_code, source_name=v.source_name,
                        effective_from=v.effective_from, effective_to=v.effective_to,
                        status=v.status)
        for v in rows
    ]