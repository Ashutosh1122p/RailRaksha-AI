from sqlalchemy import select

from app.database.connection import get_db
from app.models import RailwayZone, RailwayDivision, DataSource

db = next(get_db())

zone = db.scalar(select(RailwayZone).where(RailwayZone.zone_code == "TESTZONE"))
if not zone:
    zone = RailwayZone(zone_code="TESTZONE", zone_name="Test Zone (not a real zone)")
    db.add(zone)
    db.flush()

division = db.scalar(select(RailwayDivision).where(RailwayDivision.division_code == "TESTDIV"))
if not division:
    db.add(RailwayDivision(zone_id=zone.id, division_code="TESTDIV",
                           division_name="Test Division (not a real division)"))

source = db.scalar(select(DataSource).where(DataSource.source_code == "TEST_CSV"))
if not source:
    db.add(DataSource(source_code="TEST_CSV", source_name="Local test CSV files",
                      source_type="TEST",
                      description="Synthetic test data. Not real railway data."))

db.commit()
print("Test zone, division and data source are ready.")