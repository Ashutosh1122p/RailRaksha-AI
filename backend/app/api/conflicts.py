from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.engines.conflicts import BlockIn, detect_block_conflicts, detect_train_conflicts
from app.schemas.conflict import BlockCheckRequest, BlockCheckResponse, ConflictResponse
from app.services.conflict_service import load_inputs

router = APIRouter(prefix="/api/conflicts", tags=["Conflicts"])


def _out(c):
    return ConflictResponse(kind=c.kind, severity=c.severity, section_code=c.section_code,
                            start=c.start, end=c.end, trains=list(c.trains),
                            explanation=c.explanation)


@router.get("", response_model=list[ConflictResponse])
def list_conflicts(version: str, buffer_minutes: int = Query(0, ge=0, le=120),
                   db: Session = Depends(get_db)):
    try:
        movements, sections = load_inputs(db, version)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    return [_out(c) for c in detect_train_conflicts(movements, sections, buffer_minutes)]


@router.post("/check-block", response_model=BlockCheckResponse)
def check_block(body: BlockCheckRequest, db: Session = Depends(get_db)):
    if body.start.tzinfo or body.end.tzinfo:
        raise HTTPException(status_code=400, detail="Use local time without a timezone.")
    if body.end <= body.start:
        raise HTTPException(status_code=400, detail="end must be after start.")
    try:
        movements, sections = load_inputs(db, body.version_code)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    if body.section_code not in sections:
        raise HTTPException(status_code=404, detail="Section not found.")

    block = BlockIn("PROPOSED", body.section_code, body.start, body.end)
    found = detect_block_conflicts(block, movements, body.buffer_minutes)
    return BlockCheckResponse(safe=not found, conflicts=[_out(c) for c in found])