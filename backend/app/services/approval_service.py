import json

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.engines.approval import check_decision
from app.models.audit_log import AuditLog
from app.models.block_approval import BlockApproval
from app.models.block_request_link import BlockRequestLink
from app.models.maintenance_request import MaintenanceRequest
from app.models.optimization_run import OptimizationRun
from app.models.proposed_block import ProposedBlock
from app.models.railway_section import RailwaySection
from app.models.safety_ruleset import SafetyRuleset as SafetyRulesetRow
from app.models.safety_validation import SafetyValidationResult
from app.schemas.approval import BlockRow
from app.engines.conflicts import BlockIn
from app.engines.safety import validate_block
from app.models.timetable_version import TimetableVersion
from app.schemas.safety import RulesetIn
from app.services.conflict_service import load_inputs
from app.services.optimizer_service import to_ruleset

METHODS = ("GREEDY_BASELINE", "CP_SAT_OPTIMIZER")


class ApprovalConflict(Exception):
    pass


def _max_concurrent(db: Session, validation) -> int:
    row = db.get(SafetyRulesetRow, validation.safety_ruleset_id)
    try:
        return max(1, int(json.loads(row.rules_content)["max_concurrent_blocks"]))
    except Exception:
        return 1  # stricter default if the stored ruleset cannot be read
def _recheck_safety(db: Session, block, validation):
    """Safety is run again at approval time, so a block is never approved on a stale result."""
    try:
        run = db.get(OptimizationRun, block.optimization_run_id)
        version = db.get(TimetableVersion, run.timetable_version_id)
        ruleset_row = db.get(SafetyRulesetRow, validation.safety_ruleset_id)
        rules = to_ruleset(RulesetIn(**json.loads(ruleset_row.rules_content)))
        movements, _ = load_inputs(db, version.version_code)
        section = db.get(RailwaySection, block.section_id)
        approved = db.execute(
            select(ProposedBlock.block_code, ProposedBlock.planned_start_at,
                   ProposedBlock.planned_end_at, RailwaySection.section_code)
            .join(BlockApproval, BlockApproval.proposed_block_id == ProposedBlock.id)
            .join(RailwaySection, ProposedBlock.section_id == RailwaySection.id)
            .where(BlockApproval.decision == "APPROVED", ProposedBlock.id != block.id)
        ).all()
        others = [BlockIn(code, sec, s, e) for code, s, e, sec in approved]
        result = validate_block(
            BlockIn(block.block_code, section.section_code, block.planned_start_at, block.planned_end_at),
            movements, others, rules)
    except Exception:
        return "The safety re-check could not run, so the block cannot be approved."
    if result.approved:
        return None
    return "Safety re-check failed: " + " ".join(c.message for c in result.violations)    


def _already_scheduled(db: Session, block):
    mine = select(BlockRequestLink.maintenance_request_id).where(BlockRequestLink.proposed_block_id == block.id)
    return db.scalars(
        select(MaintenanceRequest.request_code)
        .join(BlockRequestLink, BlockRequestLink.maintenance_request_id == MaintenanceRequest.id)
        .join(ProposedBlock, BlockRequestLink.proposed_block_id == ProposedBlock.id)
        .where(ProposedBlock.status == "APPROVED", ProposedBlock.id != block.id,
               MaintenanceRequest.id.in_(mine))
        .order_by(MaintenanceRequest.request_code)
    ).all()


def decide_block(db: Session, block_code: str, decision: str, officer: str,
                 comments: str | None, ip: str | None):
    try:
        # Ek waqt mein ek hi decision: naya transaction, phir sections par lock.
        db.commit()
        db.execute(select(RailwaySection.id).with_for_update()).all()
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
        if decision == "APPROVED":
            twice = _already_scheduled(db, block)
            if twice:
                raise ApprovalConflict("Already in another approved block: " + ", ".join(twice) + ".")
            recheck = _recheck_safety(db, block, validation)
            if recheck is not None:
                raise ApprovalConflict(recheck)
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
