from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.schemas.history import AuditRow, RunRow
from app.services.history_service import list_audit, list_runs

router = APIRouter(prefix="/api/history", tags=["History"])


@router.get("/audit", response_model=list[AuditRow])
def audit(action: str | None = Query(None, max_length=100),
          limit: int = Query(100, ge=1, le=500), db: Session = Depends(get_db)):
    return list_audit(db, action, limit)


@router.get("/runs", response_model=list[RunRow])
def runs(limit: int = Query(50, ge=1, le=200), db: Session = Depends(get_db)):
    return list_runs(db, limit)