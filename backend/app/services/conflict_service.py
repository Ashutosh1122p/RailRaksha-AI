from sqlalchemy import select
from sqlalchemy.orm import Session

from app.engines.conflicts import MovementIn, SectionIn
from app.models.railway_section import RailwaySection
from app.models.timetable_version import TimetableVersion
from app.models.train import Train
from app.models.train_movement import TrainMovement


def load_inputs(db: Session, version_code: str):
    version = db.scalar(select(TimetableVersion).where(TimetableVersion.version_code == version_code))
    if not version:
        raise LookupError("Timetable version not found.")

    rows = db.execute(
        select(TrainMovement, Train, RailwaySection.section_code)
        .join(Train, TrainMovement.train_id == Train.id)
        .join(RailwaySection, TrainMovement.section_id == RailwaySection.id)
        .where(TrainMovement.timetable_version_id == version.id)
    ).all()

    movements = [
        MovementIn(t.train_number, t.train_category, code, m.planned_entry_at,
                   m.planned_exit_at, m.direction)
        for m, t, code in rows
    ]
    sections = {s.section_code: SectionIn(s.section_code, s.track_count)
                for s in db.scalars(select(RailwaySection))}
    return movements, sections