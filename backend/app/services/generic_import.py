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
from app.services.csv_import_service import validate_csv_file


def run_import(db: Session, file_name, content, data_source_id,
               dataset_type, prepare, build, key_fn,after=None):
    """prepare(db) -> ctx dict;  build(row, ctx) -> (error, model_object)."""
    check = validate_csv_file(file_name, content, dataset_type)  # ValueError uthata hai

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

        ctx = prepare(db)
        ok = bad = 0
        errors: list[str] = []

        reader = csv.DictReader(io.StringIO(content.decode("utf-8-sig")))
        for n, row in enumerate(reader, start=2):
            r = {k.strip(): (v or "").strip() for k, v in row.items() if k is not None}
            if not any(r.values()):
                continue

            if None in row:
                error, obj = "Extra values found beyond header columns.", None
            else:
                error, obj = build(r, ctx)

            target_id = None
            if not error:
                try:
                    with db.begin_nested():
                        db.add(obj)
                        db.flush()
                        target_id = obj.id
                        if after:
                            after(db, obj)
                except IntegrityError:
                    error = "Database rejected this row."

            if error:
                bad += 1
                if len(errors) < 5:
                    errors.append(f"Row {n}: {error}")
            else:
                ok += 1

            db.add(ImportRecord(
                import_batch_id=batch.id,
                record_type=dataset_type,
                source_record_id=(key_fn(r) or "")[:150] or None,
                target_record_id=target_id,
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