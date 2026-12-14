from fastapi import Depends
from sqlalchemy.orm import Session
from fastapi import APIRouter, UploadFile, File, HTTPException, Form
from app.services.dataset_schemas import DATASET_SCHEMAS
from app.services.station_import_service import import_stations
from app.database.connection import get_db
from app.core.security import planner_only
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
from app.services.section_import_service import import_sections
from app.schemas.import_schema import CSVPreviewResponse
from app.services.csv_import_service import (
    validate_csv_file,
    MAX_FILE_SIZE,
)
from app.services.dataset_importers import (
    import_trains,
    import_timetable_versions,
    import_train_movements,
    import_maintenance_requests
)

router = APIRouter(
    prefix="/api/imports",
    tags=["CSV Imports"]
)


@router.post(
    "/preview",
    response_model=CSVPreviewResponse,
    dependencies=[Depends(planner_only)],
)
async def preview_csv(
    file: UploadFile = File(...),
    dataset_type: str | None = Form(None),
):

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
            dataset_type=dataset_type or None,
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

IMPORTERS = {
    "stations": import_stations,
    "railway_sections": import_sections,
    "trains": import_trains,
    "timetable_versions": import_timetable_versions,
    "train_movements": import_train_movements,
    "maintenance_requests": import_maintenance_requests,
}

@router.post(
    "/confirm",
    response_model=ImportBatchResponse,
    status_code=201,
    dependencies=[Depends(planner_only)],
)
async def confirm_import(
    file: UploadFile = File(...),
    dataset_type: str = Form(...),
    data_source_id: int = Form(...),
    db: Session = Depends(get_db),
):
    importer = IMPORTERS.get(dataset_type)
    if not importer:
        raise HTTPException(
            status_code=400,
detail="Saving is currently supported only for: " + ", ".join(IMPORTERS) + "."        )

    try:
        content = await file.read(MAX_FILE_SIZE + 1)
        return importer(db, file.filename or "upload.csv", content, data_source_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except FileExistsError as exc:
        raise HTTPException(status_code=409, detail=str(exc))
    finally:
        await file.close()
