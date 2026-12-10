from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.railway_section import RailwaySection
from app.models.station import Station
from app.models.timetable_version import TimetableVersion
from app.models.train import Train
from app.models.train_movement import TrainMovement
from app.schemas.graph import GraphResponse, GraphSection, GraphSegment, GraphStation

router = APIRouter(prefix="/api/graph", tags=["Graph"])


def _chain(sections, stations):
    """Linear corridor: sections ko station-to-station order mein jodta hai."""
    by_from = {s.from_station_id: s for s in sections}
    to_ids = {s.to_station_id for s in sections}
    starts = sorted((i for i in by_from if i not in to_ids), key=lambda i: stations[i].code)
    if not starts:
        return []
    chain, seen, cur = [], set(), starts[0]
    while cur in by_from and cur not in seen:
        seen.add(cur)
        sec = by_from[cur]
        chain.append(sec)
        cur = sec.to_station_id
    return chain


@router.get("", response_model=GraphResponse)
def graph(version: str, db: Session = Depends(get_db)):
    ver = db.scalar(select(TimetableVersion).where(TimetableVersion.version_code == version))
    if not ver:
        raise HTTPException(status_code=404, detail="Timetable version not found.")

    sections = list(db.scalars(select(RailwaySection)))
    stations = {s.id: s for s in db.scalars(select(Station))}
    chain = _chain(sections, stations)
    in_chain = {s.id for s in chain}
    use_km = bool(chain) and all(s.distance_km for s in chain)

    pos: dict[int, float] = {}
    if chain:
        y = 0.0
        pos[chain[0].from_station_id] = y
        for s in chain:
            y += s.distance_km if use_km else 1.0
            pos[s.to_station_id] = y

    segments = []
    rows = db.execute(
        select(TrainMovement, Train, RailwaySection)
        .join(Train, TrainMovement.train_id == Train.id)
        .join(RailwaySection, TrainMovement.section_id == RailwaySection.id)
        .where(TrainMovement.timetable_version_id == ver.id)
    ).all()
    for m, t, s in rows:
        if s.id not in in_chain:
            continue
        a, b = pos[s.from_station_id], pos[s.to_station_id]
        if (m.direction or "").upper() == "DOWN":
            a, b = b, a
        segments.append(GraphSegment(
            train_number=t.train_number, category=t.train_category, direction=m.direction,
            section_code=s.section_code, start=m.planned_entry_at, end=m.planned_exit_at,
            y0=a, y1=b))

    return GraphResponse(
        unit="km" if use_km else "step",
        stations=[GraphStation(code=stations[i].code, name=stations[i].name, y=y)
                  for i, y in sorted(pos.items(), key=lambda kv: kv[1])],
        sections=[GraphSection(section_code=s.section_code,
                               y0=pos[s.from_station_id], y1=pos[s.to_station_id]) for s in chain],
        segments=segments,
        unplaced_sections=sorted(s.section_code for s in sections if s.id not in in_chain),
    )