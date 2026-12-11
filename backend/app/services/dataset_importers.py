from datetime import date, datetime,timedelta

from sqlalchemy import select

from app.models.railway_section import RailwaySection
from app.models.timetable_version import TimetableVersion
from app.models.track import Track
from app.models.train import Train
from app.models.train_movement import TrainMovement
from app.services.generic_import import run_import
from app.models.maintenance_request import MaintenanceRequest
from app.models.request_location import RequestLocation
from app.models.request_time_window import RequestTimeWindow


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
# ---------- maintenance requests (request + location + time window) ----------
PRIORITIES = ("HIGH", "NORMAL", "LOW")


def _prep_requests(db):
    return {
        "taken": set(db.scalars(select(MaintenanceRequest.request_code))),
        "sections": {s.section_code: s.id for s in db.scalars(select(RailwaySection))},
    }


def _build_request(r, ctx):
    required = ["request_code", "department_code", "work_category", "required_duration_minutes",
                "section_code", "earliest_start_at", "latest_start_at"]
    missing = [c for c in required if not r.get(c)]
    if missing:
        return "Empty values in required columns: " + ", ".join(missing), None

    code = r["request_code"]
    if len(code) > 50:
        return "request_code is longer than 50 characters.", None
    if code in ctx["taken"]:
        return f"Request code already exists: {code}", None
    if len(r["department_code"]) > 20:
        return "department_code is longer than 20 characters.", None
    category = r["work_category"].upper()
    if len(category) > 50:
        return "work_category is longer than 50 characters.", None

    try:
        minutes = int(r["required_duration_minutes"])
    except ValueError:
        return f"required_duration_minutes is not a whole number: {r['required_duration_minutes']}", None
    if minutes < 1 or minutes > 1440:
        return "required_duration_minutes must be between 1 and 1440.", None

    section_id = ctx["sections"].get(r["section_code"])
    if not section_id:
        return f"Unknown section_code: {r['section_code']}", None

    earliest = _parse_dt(r["earliest_start_at"])
    if earliest is None:
        return "earliest_start_at must be local time like 2026-12-10 08:50:00 (no timezone).", None
    latest = _parse_dt(r["latest_start_at"])
    if latest is None:
        return "latest_start_at must be local time like 2026-12-10 09:30:00 (no timezone).", None
    if latest < earliest:
        return "latest_start_at must not be before earliest_start_at.", None

    preferred = None
    if r.get("preferred_start_at"):
        preferred = _parse_dt(r["preferred_start_at"])
        if preferred is None:
            return "preferred_start_at must be local time like 2026-12-10 08:50:00 (no timezone).", None
        if not (earliest <= preferred <= latest):
            return "preferred_start_at must lie between earliest_start_at and latest_start_at.", None

    priority = r.get("priority", "").upper() or None
    if priority and priority not in PRIORITIES:
        return "priority must be HIGH, NORMAL or LOW.", None
    reference = r.get("source_reference") or None
    if reference and len(reference) > 150:
        return "source_reference is longer than 150 characters.", None

    ctx["taken"].add(code)
    obj = MaintenanceRequest(
        request_code=code, department_code=r["department_code"], work_category=category,
        description=r.get("description") or None, priority_code=priority,
        required_duration_minutes=minutes, source_reference=reference,
    )
    obj._extra = (
        RequestLocation(section_id=section_id),
        RequestTimeWindow(
            earliest_start_at=earliest, latest_start_at=latest, preferred_start_at=preferred,
            preferred_end_at=(preferred + timedelta(minutes=minutes)) if preferred else None,
        ),
    )
    return None, obj


def _after_request(db, obj):
    location, window = obj._extra
    location.request_id = obj.id
    window.request_id = obj.id
    db.add_all([location, window])
    db.flush()


def import_maintenance_requests(db, file_name, content, data_source_id):
    return run_import(db, file_name, content, data_source_id, "maintenance_requests",
                      _prep_requests, _build_request, lambda r: r.get("request_code"),
                      after=_after_request)