from pathlib import Path

from sqlalchemy import select

from app.database.connection import get_db
from app.models import DataSource
from app.services.dataset_importers import (
    import_timetable_versions,
    import_train_movements,
    import_trains,
    import_maintenance_requests
)
from app.services.section_import_service import import_sections
from app.services.station_import_service import import_stations

DATA = Path(__file__).resolve().parents[2] / "data"

STEPS = [
    ("test_corridor_stations.csv", import_stations),
    ("test_corridor_sections.csv", import_sections),
    ("test_trains.csv", import_trains),
    ("test_timetable_versions.csv", import_timetable_versions),
    ("test_train_movements.csv", import_train_movements),
    ("test_maintenance_requests.csv", import_maintenance_requests),
]

db = next(get_db())
source = db.scalar(select(DataSource).where(DataSource.source_code == "TEST_CSV"))
if not source:
    raise SystemExit("Data source TEST_CSV not found. Run: python -m scripts.seed_test_data")

for name, importer in STEPS:
    path = DATA / name
    if not path.exists():
        print(f"{name}: FILE NOT FOUND at {path}")
        break
    try:
        batch = importer(db, name, path.read_bytes(), source.id)
        print(f"{name}: {batch.status}, imported {batch.successful_records}, "
              f"rejected {batch.failed_records}")
        if batch.error_summary:
            print("   " + batch.error_summary.replace("\n", "\n   "))
    except FileExistsError as exc:
        print(f"{name}: skipped, {exc}")
    except Exception as exc:
        print(f"{name}: ERROR {type(exc).__name__}: {exc}")
        break
