import json
import re

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog
from app.models.block_conflict import BlockConflict
from app.models.optimization_run import OptimizationRun
from app.models.proposed_block import ProposedBlock
from app.models.timetable_version import TimetableVersion
from app.schemas.history import AuditRow, RunRow

METHODS = ("GREEDY_BASELINE", "CP_SAT_OPTIMIZER")


def list_audit(db: Session, action: str | None, limit: int):
    stmt = select(AuditLog).order_by(AuditLog.id.desc()).limit(limit)
    if action:
        stmt = stmt.where(AuditLog.action == action.upper())
    return [AuditRow.model_validate(a) for a in db.scalars(stmt)]


def _metrics(text):
    try:
        data = json.loads(text or "{}")
    except ValueError:
        return {}
    if not isinstance(data, dict):
        return {}
    return {k: v for k, v in data.items() if isinstance(v, int)}


def list_runs(db: Session, limit: int):
    rows = db.execute(
        select(OptimizationRun, TimetableVersion.version_code)
        .join(TimetableVersion, OptimizationRun.timetable_version_id == TimetableVersion.id)
        .order_by(OptimizationRun.id.desc())
        .limit(limit)
    ).all()
    if not rows:
        return []

    ids = [r.id for r, _ in rows]
    codes = [r.run_code for r, _ in rows]

    counts: dict[int, dict[str, int]] = {}
    for run_id, status, n in db.execute(
        select(ProposedBlock.optimization_run_id, ProposedBlock.status, func.count())
        .where(ProposedBlock.optimization_run_id.in_(ids))
        .group_by(ProposedBlock.optimization_run_id, ProposedBlock.status)
    ):
        counts.setdefault(run_id, {})[status] = n

    unscheduled = {
        run_id: n for run_id, n in db.execute(
            select(BlockConflict.optimization_run_id, func.count())
            .where(BlockConflict.optimization_run_id.in_(ids),
                   BlockConflict.conflict_type == "UNSCHEDULED_REQUEST")
            .group_by(BlockConflict.optimization_run_id)
        )
    }

    metrics = {
        code: _metrics(value) for code, value in db.execute(
            select(AuditLog.entity_id, AuditLog.new_value)
            .where(AuditLog.action == "OPTIMIZATION_RUN", AuditLog.entity_id.in_(codes))
        )
    }

    out = []
    for run, version_code in rows:
        c = counts.get(run.id, {})
        desc = run.objective_description or ""
        method = desc.split(":")[0]
        if method not in METHODS:
            method = "UNKNOWN"
        m = re.search(r"Solver status: (\w+)", desc)
        out.append(RunRow(
            run_code=run.run_code, method=method, version_code=version_code, status=run.status,
            solver_status=m.group(1) if m else None, created_at=run.created_at,
            metrics=metrics.get(run.run_code, {}), blocks_total=sum(c.values()),
            awaiting=c.get("VALIDATED", 0), approved=c.get("APPROVED", 0),
            rejected=c.get("REJECTED", 0), unscheduled_recorded=unscheduled.get(run.id, 0)))
    return out