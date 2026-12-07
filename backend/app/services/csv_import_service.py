
import csv
import hashlib
import io
from typing import Any


MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB
MAX_PREVIEW_ROWS = 10
MAX_VALIDATION_ERRORS = 100


def validate_csv_file(
    file_name: str,
    file_content: bytes,
) -> dict[str, Any]:

    # 1. File extension check
    if not file_name.lower().endswith(".csv"):
        raise ValueError("Only CSV files are supported.")

    # 2. File size check
    if not file_content:
        raise ValueError("Uploaded file is empty.")

    if len(file_content) > MAX_FILE_SIZE:
        raise ValueError("File size exceeds the 10 MB limit.")

    # 3. SHA-256 hash
    file_hash = hashlib.sha256(file_content).hexdigest()

    # 4. Decode CSV safely
    try:
        text_content = file_content.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise ValueError(
            "Invalid encoding. Please upload a UTF-8 encoded CSV."
        )

    # 5. Read CSV
    try:
        reader = csv.DictReader(io.StringIO(text_content))

        if not reader.fieldnames:
            raise ValueError("CSV header row is missing.")

        columns = [column.strip() for column in reader.fieldnames]

        if any(not column for column in columns):
            raise ValueError("CSV contains an empty column name.")

        if len(columns) != len(set(columns)):
            raise ValueError("CSV contains duplicate column names.")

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
                        "error": "Extra values found beyond header columns."
                    })
                continue

            if any(value is None for value in row.values()):
                invalid_records += 1
                if len(errors) < MAX_VALIDATION_ERRORS:
                    errors.append({
                        "row": row_number,
                        "error": "Missing values for one or more columns."
                    })
                continue

            cleaned_row = {
                key.strip(): value.strip()
                for key, value in row.items()
            }

            if not any(cleaned_row.values()):
                continue

            empty_columns = [
                key for key, value in cleaned_row.items()
                if not value
            ]

            if empty_columns:
                invalid_records += 1
                if len(errors) < MAX_VALIDATION_ERRORS:
                    errors.append({
                        "row": row_number,
                        "error": "Empty values in columns: "
                                 + ", ".join(empty_columns)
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
        "total_records": valid_records + invalid_records,
        "valid_records": valid_records,
        "invalid_records": invalid_records,
        "columns": columns,
        "errors": errors,
        "preview": rows,
    }
