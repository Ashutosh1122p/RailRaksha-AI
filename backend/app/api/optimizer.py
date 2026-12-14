from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.security import planner_only
from app.database.connection import get_db
from app.models.user import User
from app.schemas.optimizer import (
    ApprovedOut, BlockOut, OptimizeRequest, OptimizeResponse, PartOut, PlanOut, RequestOut, UnscheduledOut,
)
from app.schemas.safety import RuleCheckResponse
from app.services.optimizer_service import load_requests, run_both

router = APIRouter(prefix="/api/optimizer", tags=["Optimizer"])


def _plan_out(run_code, plan):
    return PlanOut(
        run_code=run_code, method=plan.method, status=plan.status, metrics=plan.metrics,
        blocks=[BlockOut(
            block_code=f"{run_code}-{b.block_code}", section_code=b.section_code, start=b.start, end=b.end,
            kind=b.kind, shift_minutes=b.shift_minutes, explanation=b.explanation,
            parts=[PartOut(request_code=p.request_code, work_category=p.work_category, start=p.start, end=p.end)
                   for p in b.parts],
            checks=[RuleCheckResponse(rule=c.rule, passed=c.passed, message=c.message) for c in b.checks],
        ) for b in plan.blocks],
        unscheduled=[UnscheduledOut(request_code=u.request_code, reason=u.reason) for u in plan.unscheduled],
    )


@router.get("/requests", response_model=list[RequestOut])
def list_requests(db: Session = Depends(get_db)):
    requests, _ = load_requests(db)
    return [RequestOut(request_code=r.request_code, section_code=r.section_code,
                       work_category=r.work_category, duration_minutes=r.duration_minutes,
                       earliest_start=r.earliest_start, latest_start=r.latest_start,
                       preferred_start=r.preferred_start, priority=r.priority) for r in requests]


@router.post("/run", response_model=OptimizeResponse)
def run(body: OptimizeRequest, db: Session = Depends(get_db), user: User = Depends(planner_only)):
    try:
        base_code, baseline, opt_code, optimized, approved = run_both(
            db, body.version_code, body.ruleset, user.username)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except ImportError:
        raise HTTPException(status_code=503, detail="OR-Tools is not installed. Run: python -m pip install ortools")
    return OptimizeResponse(
        approved=[ApprovedOut(block_code=b.block_code, section_code=b.section_code, start=b.start, end=b.end)
                  for b in approved],
        baseline=_plan_out(base_code, baseline), optimized=_plan_out(opt_code, optimized))