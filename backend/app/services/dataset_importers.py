from datetime import date, datetime

from sqlalchemy import select

from app.models.railway_section import RailwaySection
from app.models.timetable_version import TimetableVersion
from app.models.track import Track
from app.models.train import Train
from app.models.train_movement import TrainMovement
from app.services.generic_import import run_import


def _flag(value: str):
    v = value.strip().lower()
    if v == "":
        return True
    if v in ("true", "1", "yes", "y"):
        return True
    if v in ("false", "0", "no", "n"):
        return False
    return None


def _parse_date(s: str):
    try:
        return date.fromisoformat(s)
    except ValueError:
        return None


def _parse_dt(s: str):
    try:
        dt = datetime.fromisoformat(s)
    except ValueError:
        return None
    return None if dt.tzinfo is not None else dt


# ---------- trains ----------
def _prep_trains(db):
    return {"taken": set(db.scalars(select(Train.train_number)))}


def _build_train(r, ctx):
    missing = [c for c in ("train_number", "train_name") if not r.get(c)]
    if missing:
        return "Empty values in required columns: " + ", ".join(missing), None
    number = r["train_number"]
    if len(number) > 20:
        return "train_number is longer than 20 characters.", None
    if len(r["train_name"]) > 150:
        return "train_name is longer than 150 characters.", None
    if number in ctx["taken"]:
        return f"Train number already exists: {number}", None
    category = r.get("category", "").upper() or None
    if category and len(category) > 50:
        return "category is longer than 50 characters.", None
    active = _flag(r.get("is_active", ""))
    if active is None:
        return f"is_active must be true or false: {r['is_active']}", None
    ctx["taken"].add(number)
    return None, Train(train_number=number, train_name=r["train_name"],
                       train_category=category, is_active=active)


def import_trains(db, file_name, content, data_source_id):
    return run_import(db, file_name, content, data_source_id, "trains",
                      _prep_trains, _build_train, lambda r: r.get("train_number"))


# ---------- timetable versions ----------
def _prep_versions(db):
    return {"taken": set(db.scalars(select(TimetableVersion.version_code)))}


def _build_version(r, ctx):
    missing = [c for c in ("version_code", "source_name", "effective_from") if not r.get(c)]
    if missing:
        return "Empty values in required columns: " + ", ".join(missing), None
    code = r["version_code"]
    if len(code) > 50:
        return "version_code is longer than 50 characters.", None
    if len(r["source_name"]) > 150:
        return "source_name is longer than 150 characters.", None
    if code in ctx["taken"]:
        return f"Version code already exists: {code}", None
    start = _parse_date(r["effective_from"])
    if start is None:
        return "effective_from must be a date like 2026-12-10.", None
    end = None
    if r.get("effective_to"):
        end = _parse_date(r["effective_to"])
        if end is None:
            return "effective_to must be a date like 2026-12-31.", None
        if end < start:
            return "effective_to must not be before effective_from.", None
    status = (r.get("status") or "DRAFT").upper()
    if len(status) > 20:
        return "status is longer than 20 characters.", None
    ctx["taken"].add(code)
    return None, TimetableVersion(version_code=code, source_name=r["source_name"],
                                  effective_from=start, effective_to=end, status=status)


def import_timetable_versions(db, file_name, content, data_source_id):
    return run_import(db, file_name, content, data_source_id, "timetable_versions",
                      _prep_versions, _build_version, lambda r: r.get("version_code"))


# ---------- train movements ----------
MOVEMENT_REQUIRED = ["timetable_version_code", "train_number", "section_code",
                     "sequence_no", "planned_entry_at", "planned_exit_at"]


def _prep_movements(db):
    seen = {tuple(x) for x in db.execute(
        select(TrainMovement.timetable_version_id, TrainMovement.train_id,
               TrainMovement.sequence_no)
    ).all()}
    return {
        "versions": {v.version_code: v.id for v in db.scalars(select(TimetableVersion))},
        "trains": {t.train_number: t.id for t in db.scalars(select(Train))},
        "sections": {s.section_code: s.id for s in db.scalars(select(RailwaySection))},
        "tracks": {(t.section_id, t.track_code): t.id for t in db.scalars(select(Track))},
        "seen": seen,
    }


def _build_movement(r, ctx):
    missing = [c for c in MOVEMENT_REQUIRED if not r.get(c)]
    if missing:
        return "Empty values in required columns: " + ", ".join(missing), None

    version_id = ctx["versions"].get(r["timetable_version_code"])
    if not version_id:
        return f"Unknown timetable_version_code: {r['timetable_version_code']}", None
    train_id = ctx["trains"].get(r["train_number"])
    if not train_id:
        return f"Unknown train_number: {r['train_number']}", None
    section_id = ctx["sections"].get(r["section_code"])
    if not section_id:
        return f"Unknown section_code: {r['section_code']}", None

    try:
        seq = int(r["sequence_no"])
    except ValueError:
        return f"sequence_no is not a whole number: {r['sequence_no']}", None
    if seq < 1:
        return "sequence_no must be at least 1.", None

    entry = _parse_dt(r["planned_entry_at"])
    if entry is None:
        return "planned_entry_at must be local time like 2026-12-10 08:00:00 (no timezone).", None
    leave = _parse_dt(r["planned_exit_at"])
    if leave is None:
        return "planned_exit_at must be local time like 2026-12-10 08:10:00 (no timezone).", None
    if leave <= entry:
        return "planned_exit_at must be after planned_entry_at.", None

    direction = r.get("direction", "").upper() or None
    if direction and direction not in ("UP", "DOWN"):
        return "direction must be UP or DOWN.", None

    track_id = None
    if r.get("track_code"):
        track_id = ctx["tracks"].get((section_id, r["track_code"]))
        if not track_id:
            return f"Unknown track_code {r['track_code']} for section {r['section_code']}", None

    key = (version_id, train_id, seq)
    if key in ctx["seen"]:
        return "Movement already exists for this train and sequence_no in this timetable version.", None
    ctx["seen"].add(key)

    return None, TrainMovement(
        timetable_version_id=version_id, train_id=train_id, section_id=section_id,
        track_id=track_id, sequence_no=seq, planned_entry_at=entry,
        planned_exit_at=leave, direction=direction,
    )


def import_train_movements(db, file_name, content, data_source_id):
    return run_import(db, file_name, content, data_source_id, "train_movements",
                      _prep_movements, _build_movement,
                      lambda r: f"{r.get('train_number', '')}:{r.get('sequence_no', '')}")