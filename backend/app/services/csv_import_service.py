import csv
import hashlib
import io
from typing import Any

from app.services.dataset_schemas import DATASET_SCHEMAS

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB
MAX_PREVIEW_ROWS = 10
MAX_VALIDATION_ERRORS = 100


def detect_datasets(columns: list[str]) -> list[str]:
    """Datasets jinke saare required columns file mein maujood hain."""
    return [
        name
        for name, schema in DATASET_SCHEMAS.items()
        if all(col in columns for col in schema["required"])
    ]
def best_match(matched: list[str]) -> str | None:
    if not matched:
        return None
    top = max(len(DATASET_SCHEMAS[n]["required"]) for n in matched)
    best = [n for n in matched if len(DATASET_SCHEMAS[n]["required"]) == top]
    return best[0] if len(best) == 1 else None


def validate_csv_file(
    file_name: str,
    file_content: bytes,
    dataset_type: str | None = None,
) -> dict[str, Any]:

    if not file_name.lower().endswith(".csv"):
        raise ValueError("Only CSV files are supported.")

    if not file_content:
        raise ValueError("Uploaded file is empty.")

    if len(file_content) > MAX_FILE_SIZE:
        raise ValueError("File size exceeds the 10 MB limit.")

    if dataset_type and dataset_type not in DATASET_SCHEMAS:
        raise ValueError(f"Unknown dataset type: {dataset_type}")

    file_hash = hashlib.sha256(file_content).hexdigest()

    try:
        text_content = file_content.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise ValueError("Invalid encoding. Please upload a UTF-8 encoded CSV.")

    try:
        reader = csv.DictReader(io.StringIO(text_content))

        if not reader.fieldnames:
            raise ValueError("CSV header row is missing.")

        columns = [column.strip() for column in reader.fieldnames]

        if any(not column for column in columns):
            raise ValueError("CSV contains an empty column name.")

        if len(columns) != len(set(columns)):
            raise ValueError("CSV contains duplicate column names.")

        matched = detect_datasets(columns)


        # Dataset user ne chuna ho to wahi; nahi to tabhi jab sirf ek match mile
        effective = dataset_type or best_match(matched)
        required_cols: list[str] = []
        if effective:
            required_cols = DATASET_SCHEMAS[effective]["required"]
            missing = [c for c in required_cols if c not in columns]
            if missing:
                raise ValueError(
                    f"Missing required columns for '{effective}': "
                    + ", ".join(missing)
                )

        rows = []
        errors = []
        valid_records = 0
        invalid_records = 0

        for row_number, row in enumerate(reader, start=2):

            if None in row:
                invalid_records += 1
                if len(errors) < MAX_VALIDATION_ERRORS:
                    errors.append({
                        "row": row_number,
                        "error": "Extra values found beyond header columns.",
                    })
                continue

            if any(value is None for value in row.values()):
                invalid_records += 1
                if len(errors) < MAX_VALIDATION_ERRORS:
                    errors.append({
                        "row": row_number,
                        "error": "Missing values for one or more columns.",
                    })
                continue

            cleaned_row = {key.strip(): value.strip() for key, value in row.items()}

            if not any(cleaned_row.values()):
                continue

            # Dataset pata ho to sirf required columns khaali nahi hone chahiye.
            # Pata na ho to purana sakht niyam: koi bhi column khaali na ho.
            to_check = required_cols if effective else list(cleaned_row.keys())
            empty_columns = [c for c in to_check if not cleaned_row.get(c)]

            if empty_columns:
                invalid_records += 1
                if len(errors) < MAX_VALIDATION_ERRORS:
                    errors.append({
                        "row": row_number,
                        "error": "Empty values in required columns: "
                                 + ", ".join(empty_columns),
                    })
                continue

            valid_records += 1

            if len(rows) < MAX_PREVIEW_ROWS:
                rows.append(cleaned_row)

    except csv.Error as exc:
        raise ValueError(f"Invalid CSV structure: {exc}")

    return {
        "file_name": file_name,
        "file_hash": file_hash,
        "dataset_type": effective,
        "matched_datasets": matched,
        "total_records": valid_records + invalid_records,
        "valid_records": valid_records,
        "invalid_records": invalid_records,
        "columns": columns,
        "errors": errors,
        "preview": rows,
    }