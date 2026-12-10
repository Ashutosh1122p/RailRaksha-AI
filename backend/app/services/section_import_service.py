import csv
import io
import uuid
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.data_source import DataSource
from app.models.import_batch import ImportBatch
from app.models.import_record import ImportRecord
from app.models.railway_section import RailwaySection
from app.models.reference_data import RailwayDivision
from app.models.station import Station
from app.services.csv_import_service import validate_csv_file

REQUIRED = ["section_code", "from_station_code", "to_station_code", "division_code"]


def _check_row(r, divisions, stations, taken):
    """Row sahi ho to (None, values) deta hai, warna (error, None)."""
    missing = [c for c in REQUIRED if not r.get(c)]
    if missing:
        return "Empty values in required columns: " + ", ".join(missing), None

    code = r["section_code"]
    if len(code) > 30:
        return "section_code is longer than 30 characters.", None
    if code in taken:
        return f"Section code already exists: {code}", None
    if r["division_code"] not in divisions:
        return f"Unknown division_code: {r['division_code']}", None
    if r["from_station_code"] not in stations:
        return f"Unknown from_station_code: {r['from_station_code']}", None
    if r["to_station_code"] not in stations:
        return f"Unknown to_station_code: {r['to_station_code']}", None
    if r["from_station_code"] == r["to_station_code"]:
        return "from_station_code and to_station_code must be different.", None

    distance = None
    if r.get("distance_km"):
        try:
            distance = float(r["distance_km"])
        except ValueError:
            return f"distance_km is not a number: {r['distance_km']}", None
        if distance <= 0:
            return "distance_km must be greater than 0.", None

    tracks = 1
    if r.get("track_count"):
        try:
            tracks = int(r["track_count"])
        except ValueError:
            return f"track_count is not a whole number: {r['track_count']}", None
        if tracks < 1:
            return "track_count must be at least 1.", None

    status = (r.get("status") or "ACTIVE").upper()
    if len(status) > 20:
        return "status is longer than 20 characters.", None

    return None, {
        "division_id": divisions[r["division_code"]],
        "section_code": code,
        "from_station_id": stations[r["from_station_code"]],
        "to_station_id": stations[r["to_station_code"]],
        "distance_km": distance,
        "track_count": tracks,
        "status": status,
    }


def import_sections(db: Session, file_name: str, content: bytes, data_source_id: int):
    check = validate_csv_file(file_name, content, "railway_sections")  # ValueError uthata hai

    source = db.get(DataSource, data_source_id)
    if not source:
        raise LookupError("Data source not found.")

    duplicate = db.scalar(
        select(ImportBatch).where(
            ImportBatch.file_hash == check["file_hash"],
            ImportBatch.data_source_id == data_source_id,
            ImportBatch.status == "COMPLETED",
        )
    )
    if duplicate:
        raise FileExistsError(
            f"This exact file was already imported (batch {duplicate.batch_code})."
        )

    try:
        now = datetime.utcnow()
        batch = ImportBatch(
            batch_code=f"IMP-{now:%Y%m%d%H%M%S}-{uuid.uuid4().hex[:6].upper()}",
            data_source_id=source.id,
            file_name=file_name[:255],
            file_hash=check["file_hash"],
            status="PROCESSING",
            started_at=now,
        )
        db.add(batch)
        db.flush()

        divisions = {d.division_code: d.id for d in db.scalars(select(RailwayDivision))}
        stations = {s.code: s.id for s in db.scalars(select(Station))}
        taken = set(db.scalars(select(RailwaySection.section_code)))
        ok = bad = 0
        errors: list[str] = []

        reader = csv.DictReader(io.StringIO(content.decode("utf-8-sig")))
        for n, row in enumerate(reader, start=2):
            r = {k.strip(): (v or "").strip() for k, v in row.items() if k is not None}
            if not any(r.values()):
                continue

            if None in row:
                error, values = "Extra values found beyond header columns.", None
            else:
                error, values = _check_row(r, divisions, stations, taken)

            section_id = None
            if not error:
                try:
                    with db.begin_nested():
                        section = RailwaySection(**values)
                        db.add(section)
                        db.flush()
                        section_id = section.id
                except IntegrityError:
                    error = "Database rejected this row."

            code = r.get("section_code", "")
            if error:
                bad += 1
                if len(errors) < 5:
                    errors.append(f"Row {n}: {error}")
            else:
                ok += 1
                taken.add(code)

            db.add(ImportRecord(
                import_batch_id=batch.id,
                record_type="railway_sections",
                source_record_id=code[:150] or None,
                target_record_id=section_id,
                status="REJECTED" if error else "IMPORTED",
                error_message=f"Row {n}: {error}" if error else None,
                processed_at=datetime.utcnow(),
            ))

        batch.total_records = ok + bad
        batch.successful_records = ok
        batch.failed_records = bad
        batch.status = "FAILED" if (ok == 0 and bad > 0) else "COMPLETED"
        batch.error_summary = "\n".join(errors) or None
        batch.completed_at = datetime.utcnow()

        db.commit()
        db.refresh(batch)
        return batch
    except Exception:
        db.rollback()
        raise