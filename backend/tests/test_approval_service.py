"""Approval service ke tests, in-memory SQLite par (MySQL ki zaroorat nahi)."""
import json
import os
from datetime import date, datetime

import pytest

for key in ("DB_HOST", "DB_USER", "DB_PASSWORD", "DB_NAME"):
    os.environ.setdefault(key, "test")

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

import app.models as m
from app.database.connection import Base
from app.services.approval_service import decide_block


@pytest.fixture
def db():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        zone = m.RailwayZone(zone_code="Z", zone_name="Zone")
        session.add(zone)
        session.flush()
        div = m.RailwayDivision(zone_id=zone.id, division_code="D", division_name="Div")
        session.add(div)
        session.flush()
        a = m.Station(division_id=div.id, code="A", name="A")
        b = m.Station(division_id=div.id, code="B", name="B")
        session.add_all([a, b])
        session.flush()
        section = m.RailwaySection(division_id=div.id, section_code="S1",
                                   from_station_id=a.id, to_station_id=b.id)
        version = m.TimetableVersion(version_code="V1", source_name="test",
                                     effective_from=date(2026, 12, 10))
        session.add_all([section, version])
        session.flush()
        run = m.OptimizationRun(run_code="R1", timetable_version_id=version.id,
                                division_id=div.id, status="COMPLETED")
        rules = m.SafetyRuleset(ruleset_code="RS1", division_id=div.id, version="1",
                                source_name="test", rules_content=json.dumps({}), status="TEST")
        session.add_all([run, rules])
        session.flush()
        block = m.ProposedBlock(block_code="B1", optimization_run_id=run.id, section_id=section.id,
                                planned_start_at=datetime(2026, 12, 10, 9, 0),
                                planned_end_at=datetime(2026, 12, 10, 9, 30),
                                total_duration_minutes=30, status="VALIDATED")
        session.add(block)
        session.flush()
        session.add(m.SafetyValidationResult(
            optimization_run_id=run.id, proposed_block_id=block.id, safety_ruleset_id=rules.id,
            validation_status="PASSED", validator_version="t", check_summary="[]"))
        session.commit()
        yield session


@pytest.mark.parametrize("decision", ["APPROVED", "REJECTED"])
def test_decision_is_saved(db, decision):
    approval, status = decide_block(db, "B1", decision, "Officer", "test comment", None)
    assert approval.decision == status == decision
