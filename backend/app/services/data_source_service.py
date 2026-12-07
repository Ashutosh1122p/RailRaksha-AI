from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException

from app.models.data_source import DataSource
from app.schemas.data_source import DataSourceCreate


def register_data_source(
    db: Session,
    source_data: DataSourceCreate
):
    existing = db.query(DataSource).filter(
        DataSource.source_code == source_data.source_code
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Data source code already exists."
        )

    new_source = DataSource(
        **source_data.model_dump()
    )

    try:
        db.add(new_source)
        db.commit()
        db.refresh(new_source)

        return new_source

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Data source could not be registered."
        )


def get_all_data_sources(db: Session):
    return (
        db.query(DataSource)
        .order_by(DataSource.id.desc())
        .all()
    )