
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.import_batch import ImportBatch
from app.models.import_record import ImportRecord


def get_import_batches(db: Session):
    statement = (
        select(ImportBatch)
        .order_by(ImportBatch.id.desc())
    )
    return db.scalars(statement).all()


def get_import_batch(db: Session, batch_id: int):
    statement = select(ImportBatch).where(
        ImportBatch.id == batch_id
    )
    return db.scalar(statement)


def get_import_records(db: Session, batch_id: int):
    statement = (
        select(ImportRecord)
        .where(ImportRecord.import_batch_id == batch_id)
        .order_by(ImportRecord.id)
    )
    return db.scalars(statement).all()
