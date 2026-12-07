from fastapi import Depends
from sqlalchemy.orm import Session
from fastapi import APIRouter, UploadFile, File, HTTPException, Form
from app.services.dataset_schemas import DATASET_SCHEMAS

from app.database.connection import get_db
from app.schemas.import_schema import (
    ImportBatchResponse,
    ImportRecordResponse,
)
from app.services.import_tracking_service import (
    get_import_batches,
    get_import_batch,
    get_import_records,
)
from fastapi import APIRouter, UploadFile, File, HTTPException

from app.schemas.import_schema import CSVPreviewResponse
from app.services.csv_import_service import (
    validate_csv_file,
    MAX_FILE_SIZE,
)

router = APIRouter(
    prefix="/api/imports",
    tags=["CSV Imports"]
)


@router.post(
    "/preview",
    response_model=CSVPreviewResponse
)
async def preview_csv(file: UploadFile = File(...)):

    try:
        if not file.filename:
            raise HTTPException(
                status_code=400,
                detail="File name is missing."
            )

        content = await file.read(MAX_FILE_SIZE + 1)

        result = validate_csv_file(
            file_name=file.filename,
            file_content=content,
        )

        return result

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc)
        )

    finally:
        await file.close()


@router.get(
    "/batches",
    response_model=list[ImportBatchResponse]
)
def list_batches(db: Session = Depends(get_db)):
    return get_import_batches(db)


@router.get(
    "/batches/{batch_id}",
    response_model=ImportBatchResponse
)
def batch_details(
    batch_id: int,
    db: Session = Depends(get_db)
):
    batch = get_import_batch(db, batch_id)

    if not batch:
        raise HTTPException(
            status_code=404,
            detail="Import batch not found."
        )

    return batch


@router.get(
    "/batches/{batch_id}/records",
    response_model=list[ImportRecordResponse]
)
def batch_records(
    batch_id: int,
    db: Session = Depends(get_db)
):
    batch = get_import_batch(db, batch_id)

    if not batch:
        raise HTTPException(
            status_code=404,
            detail="Import batch not found."
        )

    return get_import_records(db, batch_id)

