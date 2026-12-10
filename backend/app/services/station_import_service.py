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
from app.models.reference_data import RailwayDivision
from app.models.station import Station
from app.services.csv_import_service import validate_csv_file

REQUIRED = ["code", "name", "division_code"]


def import_stations(db: Session, file_name: str, content: bytes, data_source_id: int):
    # File-level checks dobara server par (preview par bharosa nahi karte)
    check = validate_csv_file(file_name, content, "stations")  # ValueError uthata hai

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
        existing = set(db.scalars(select(Station.code)))
        seen: set[str] = set()
        ok = bad = 0
        errors: list[str] = []

        reader = csv.DictReader(io.StringIO(content.decode("utf-8-sig")))
        for n, row in enumerate(reader, start=2):
            r = {k.strip(): (v or "").strip() for k, v in row.items() if k is not None}
            if not any(r.values()):
                continue

            code = r.get("code", "")
            error = None
            if None in row:
                error = "Extra values found beyond header columns."
            else:
                missing = [c for c in REQUIRED if not r.get(c)]
                if missing:
                    error = "Empty values in required columns: " + ", ".join(missing)
                elif len(code) > 10:
                    error = "code is longer than 10 characters."
                elif len(r["name"]) > 100 or len(r.get("city", "")) > 100:
                    error = "name or city is longer than 100 characters."
                elif r["division_code"] not in divisions:
                    error = f"Unknown division_code: {r['division_code']}"
                elif code in existing or code in seen:
                    error = f"Station code already exists: {code}"

            station_id = None
            if not error:
                try:
                    with db.begin_nested():
                        station = Station(
                            division_id=divisions[r["division_code"]],
                            code=code,
                            name=r["name"],
                            city=r.get("city") or None,
                        )
                        db.add(station)
                        db.flush()
                        station_id = station.id
                except IntegrityError:
                    error = "Database rejected this row."

            if error:
                bad += 1
                if len(errors) < 5:
                    errors.append(f"Row {n}: {error}")
            else:
                ok += 1
                seen.add(code)

            db.add(ImportRecord(
                import_batch_id=batch.id,
                record_type="stations",
                source_record_id=code[:150] or None,
                target_record_id=station_id,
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