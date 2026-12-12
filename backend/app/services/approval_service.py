import json

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.engines.approval import check_decision
from app.models.audit_log import AuditLog
from app.models.block_approval import BlockApproval
from app.models.optimization_run import OptimizationRun
from app.models.proposed_block import ProposedBlock
from app.models.railway_section import RailwaySection
from app.models.safety_ruleset import SafetyRuleset as SafetyRulesetRow
from app.models.safety_validation import SafetyValidationResult
from app.schemas.approval import BlockRow

METHODS = ("GREEDY_BASELINE", "CP_SAT_OPTIMIZER")


class ApprovalConflict(Exception):
    pass


def _max_concurrent(db: Session, validation) -> int:
    row = db.get(SafetyRulesetRow, validation.safety_ruleset_id)
    try:
        return max(1, int(json.loads(row.rules_content)["max_concurrent_blocks"]))
    except Exception:
        return 1  # stricter default if the stored ruleset cannot be read


def decide_block(db: Session, block_code: str, decision: str, officer: str,
                 comments: str | None, ip: str | None):
    try:
        block = db.scalar(select(ProposedBlock)
                          .where(ProposedBlock.block_code == block_code).with_for_update())
        if not block:
            raise LookupError("Proposed block not found.")

        existing = db.scalar(select(BlockApproval).where(BlockApproval.proposed_block_id == block.id)
                             .order_by(BlockApproval.id.desc()))
        validation = db.scalar(select(SafetyValidationResult)
                               .where(SafetyValidationResult.proposed_block_id == block.id)
                               .order_by(SafetyValidationResult.id.desc()))

        rows = db.execute(
            select(ProposedBlock.block_code, ProposedBlock.section_id)
            .join(BlockApproval, BlockApproval.proposed_block_id == ProposedBlock.id)
            .where(BlockApproval.decision == "APPROVED",
                   ProposedBlock.id != block.id,
                   ProposedBlock.planned_start_at < block.planned_end_at,
                   ProposedBlock.planned_end_at > block.planned_start_at)
        ).all()
        same = [c for c, s in rows if s == block.section_id]
        other = [c for c, s in rows if s != block.section_id]

        check = check_decision(
            decision,
            validation.validation_status if validation else None,
            existing.decision if existing else None,
            same, other,
            _max_concurrent(db, validation) if validation else 1,
        )
        if not check.allowed:
            raise ApprovalConflict(check.reason)

        old_status = block.status
        approval = BlockApproval(proposed_block_id=block.id, safety_validation_result_id=validation.id,
                                 officer_reference=officer, decision=decision, comments=comments)
        db.add(approval)
        block.status = decision
        db.add(AuditLog(
            actor_reference=officer, action=f"BLOCK_{decision}", entity_type="proposed_block",
            entity_id=block.block_code, old_value=old_status, new_value=decision,
            ip_address=(ip or "")[:45] or None,
            description=f"Decision by {officer}: {comments or 'no comment'}"))
        db.commit()
        db.refresh(approval)
        return approval, block.status
    except Exception:
        db.rollback()
        raise


def list_block_rows(db: Session, status: str | None, limit: int):
    stmt = (
        select(ProposedBlock, OptimizationRun, RailwaySection.section_code)
        .join(OptimizationRun, ProposedBlock.optimization_run_id == OptimizationRun.id)
        .join(RailwaySection, ProposedBlock.section_id == RailwaySection.id)
        .order_by(ProposedBlock.optimization_run_id.desc(), ProposedBlock.id.asc())
        .limit(limit)
    )
    if status:
        stmt = stmt.where(ProposedBlock.status == status.upper())
    rows = db.execute(stmt).all()

    ids = [b.id for b, _, _ in rows]
    validations, approvals = {}, {}
    if ids:
        for v in db.scalars(select(SafetyValidationResult)
                            .where(SafetyValidationResult.proposed_block_id.in_(ids))
                            .order_by(SafetyValidationResult.id)):
            validations[v.proposed_block_id] = v
        for a in db.scalars(select(BlockApproval)
                            .where(BlockApproval.proposed_block_id.in_(ids))
                            .order_by(BlockApproval.id)):
            approvals[a.proposed_block_id] = a

    out = []
    for b, run, section_code in rows:
        method = (run.objective_description or "").split(":")[0]
        if method not in METHODS:
            method = "UNKNOWN"
        v, a = validations.get(b.id), approvals.get(b.id)
        out.append(BlockRow(
            block_code=b.block_code, run_code=run.run_code, method=method, section_code=section_code,
            start=b.planned_start_at, end=b.planned_end_at, duration_minutes=b.total_duration_minutes,
            status=b.status, explanation=b.explanation,
            validation_status=v.validation_status if v else None,
            decision=a.decision if a else None, officer_reference=a.officer_reference if a else None,
            comments=a.comments if a else None, decided_at=a.decided_at if a else None))
    return out
