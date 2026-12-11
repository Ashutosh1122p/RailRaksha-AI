from datetime import time

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.engines.conflicts import BlockIn
from app.engines.safety import PeakWindow, SafetyRuleset, validate_block
from app.schemas.safety import RuleCheckResponse, ValidateBlockRequest, ValidationResponse
from app.services.conflict_service import load_inputs

router = APIRouter(prefix="/api/safety", tags=["Safety"])


def _t(text: str) -> time:
    hour, minute = text.split(":")
    return time(int(hour), int(minute))


@router.post("/validate-block", response_model=ValidationResponse)
def validate(body: ValidateBlockRequest, db: Session = Depends(get_db)):
    if body.start.tzinfo or body.end.tzinfo:
        raise HTTPException(status_code=400, detail="Use local time without a timezone.")
    existing = []
    for b in body.existing_blocks:
        if b.start.tzinfo or b.end.tzinfo or b.end <= b.start:
            raise HTTPException(status_code=400, detail=f"Existing block {b.block_code} has invalid times.")
        existing.append(BlockIn(b.block_code, b.section_code, b.start, b.end))

    try:
        movements, sections = load_inputs(db, body.version_code)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    if body.section_code not in sections:
        raise HTTPException(status_code=404, detail="Section not found.")

    r = body.ruleset
    rules = SafetyRuleset(
        name=r.name,
        min_gap_minutes=r.min_gap_minutes,
        min_block_minutes=r.min_block_minutes,
        max_block_minutes=r.max_block_minutes,
        forbidden_sections=frozenset(s.strip() for s in r.forbidden_sections if s.strip()),
        peak_windows=tuple(PeakWindow(_t(w.start), _t(w.end)) for w in r.peak_windows),
        max_concurrent_blocks=r.max_concurrent_blocks,
    )
    result = validate_block(BlockIn("PROPOSED", body.section_code, body.start, body.end),
                            movements, existing, rules)
    return ValidationResponse(
        approved=result.approved,
        ruleset_name=rules.name,
        checks=[RuleCheckResponse(rule=c.rule, passed=c.passed, message=c.message) for c in result.checks],
    )