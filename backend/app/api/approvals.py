from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy.orm import Session

from app.core.security import officer_only
from app.database.connection import get_db
from app.models.user import User
from app.schemas.approval import BlockRow, DecisionRequest, DecisionResponse
from app.services.approval_service import ApprovalConflict, decide_block, list_block_rows

router = APIRouter(prefix="/api/approvals", tags=["Approvals"])


@router.get("/blocks", response_model=list[BlockRow])
def blocks(status: str | None = None, limit: int = Query(100, ge=1, le=500),
           db: Session = Depends(get_db)):
    return list_block_rows(db, status, limit)


@router.post("/decide", response_model=DecisionResponse, status_code=201)
def decide(body: DecisionRequest, request: Request, db: Session = Depends(get_db),
           user: User = Depends(officer_only)):
    ip = request.client.host if request.client else None
    try:
        approval, status = decide_block(db, body.block_code, body.decision,
                                        user.username, body.comments, ip)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except ApprovalConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc))
    return DecisionResponse(block_code=body.block_code, decision=approval.decision,
                            officer_reference=approval.officer_reference, comments=approval.comments,
                            decided_at=approval.decided_at, block_status=status)