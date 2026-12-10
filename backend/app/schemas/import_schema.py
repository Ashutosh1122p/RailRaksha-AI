
from pydantic import BaseModel, ConfigDict
from datetime import datetime


class ImportBatchResponse(BaseModel):
    id: int
    batch_code: str
    data_source_id: int
    file_name: str | None
    file_hash: str | None
    status: str
    total_records: int
    successful_records: int
    failed_records: int
    error_summary: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ImportRecordResponse(BaseModel):
    id: int
    import_batch_id: int
    record_type: str
    source_record_id: str | None
    target_record_id: int | None
    status: str
    error_message: str | None
    processed_at: datetime | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CSVPreviewResponse(BaseModel):
    file_name: str
    file_hash: str
    dataset_type: str | None = None
    matched_datasets: list[str] = []
    total_records: int
    valid_records: int
    invalid_records: int
    columns: list[str]
    errors: list[dict]
    preview: list[dict]