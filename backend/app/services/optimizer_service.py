import hashlib
import json
import uuid
from datetime import datetime, time

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.engines.optimizer import RequestIn, plan_greedy, plan_optimized
from app.engines.conflicts import BlockIn
from app.engines.safety import PeakWindow, SafetyRuleset
from app.models.audit_log import AuditLog
from app.models.block_conflict import BlockConflict
from app.models.block_request_link import BlockRequestLink
from app.models.maintenance_request import MaintenanceRequest
from app.models.optimization_run import OptimizationRun
from app.models.proposed_block import ProposedBlock
from app.models.railway_section import RailwaySection
from app.models.request_location import RequestLocation
from app.models.request_time_window import RequestTimeWindow
from app.models.safety_ruleset import SafetyRuleset as SafetyRulesetRow
from app.models.safety_validation import SafetyValidationResult
from app.models.timetable_version import TimetableVersion
from app.schemas.safety import RulesetIn
from app.services.conflict_service import load_inputs


def to_ruleset(r: RulesetIn) -> SafetyRuleset:
    def hhmm(text):
        h, m = text.split(":")
        return time(int(h), int(m))

    return SafetyRuleset(
        name=r.name,
        min_gap_minutes=r.min_gap_minutes,
        min_block_minutes=r.min_block_minutes,
        max_block_minutes=r.max_block_minutes,
        forbidden_sections=frozenset(s.strip() for s in r.forbidden_sections if s.strip()),
        peak_windows=tuple(PeakWindow(hhmm(w.start), hhmm(w.end)) for w in r.peak_windows),
        max_concurrent_blocks=r.max_concurrent_blocks,
    )


def load_approved(db: Session):
    rows = db.execute(
        select(ProposedBlock.block_code, RailwaySection.section_code,
               ProposedBlock.planned_start_at, ProposedBlock.planned_end_at)
        .join(RailwaySection, ProposedBlock.section_id == RailwaySection.id)
        .where(ProposedBlock.status == "APPROVED")
        .order_by(ProposedBlock.planned_start_at, ProposedBlock.id)
    ).all()
    return [BlockIn(*row) for row in rows]


def load_requests(db: Session):
    """Requests not yet in an approved block, and the first one's division_id."""
    done = set(db.scalars(
        select(BlockRequestLink.maintenance_request_id)
        .join(ProposedBlock, BlockRequestLink.proposed_block_id == ProposedBlock.id)
        .where(ProposedBlock.status == "APPROVED")))
    rows = db.execute(
        select(MaintenanceRequest, RailwaySection, RequestTimeWindow)
        .join(RequestLocation, RequestLocation.request_id == MaintenanceRequest.id)
        .join(RailwaySection, RequestLocation.section_id == RailwaySection.id)
        .join(RequestTimeWindow, RequestTimeWindow.request_id == MaintenanceRequest.id)
        .order_by(MaintenanceRequest.request_code, RequestLocation.id, RequestTimeWindow.id)
    ).all()
    seen, out, division_id = set(), [], None
    for req, sec, win in rows:
        if req.id in seen or req.id in done:
            continue
        seen.add(req.id)
        division_id = division_id or sec.division_id
        out.append(RequestIn(req.request_code, sec.section_code, req.work_category,
                             req.required_duration_minutes, win.earliest_start_at,
                             win.latest_start_at, win.preferred_start_at, req.priority_code))
    return out, division_id


def _ruleset_row(db, rules_in, division_id):
    content = json.dumps(rules_in.model_dump(), sort_keys=True)
    code = "RS-" + hashlib.sha256(content.encode()).hexdigest()[:12].upper()
    row = db.scalar(select(SafetyRulesetRow).where(SafetyRulesetRow.ruleset_code == code))
    if not row:
        row = SafetyRulesetRow(
            ruleset_code=code, division_id=division_id, version="1",
            source_name="Caller-supplied test ruleset (not an official railway ruleset)",
            rules_content=content, status="TEST")
        db.add(row)
        db.flush()
    return row


def _save_plan(db, plan, run_code, version, division_id, ruleset, sections, req_ids, started, actor):
    run = OptimizationRun(
        run_code=run_code, timetable_version_id=version.id, division_id=division_id, status="COMPLETED",
        objective_description=(f"{plan.method}: schedule as many requests as possible (weighted by priority), "
                               f"then minimise minutes moved from the preferred start. "
                               f"Safety rules are hard constraints. Solver status: {plan.status}."),
        started_at=started, completed_at=datetime.utcnow())
    db.add(run)
    db.flush()

    for b in plan.blocks:
        block = ProposedBlock(
            block_code=f"{run_code}-{b.block_code}", optimization_run_id=run.id,
            section_id=sections[b.section_code], planned_start_at=b.start, planned_end_at=b.end,
            total_duration_minutes=int((b.end - b.start).total_seconds() // 60),
            status="VALIDATED", explanation=b.explanation)
        db.add(block)
        db.flush()
        for part in b.parts:
            db.add(BlockRequestLink(proposed_block_id=block.id,
                                    maintenance_request_id=req_ids[part.request_code]))
        db.add(SafetyValidationResult(
            optimization_run_id=run.id, proposed_block_id=block.id, safety_ruleset_id=ruleset.id,
            validation_status="PASSED", validator_version="safety-engine-1.0",
            check_summary=json.dumps([{"rule": c.rule, "passed": c.passed, "message": c.message}
                                      for c in b.checks])))

    for u in plan.unscheduled:
        db.add(BlockConflict(optimization_run_id=run.id, proposed_block_id=None,
                             conflict_type="UNSCHEDULED_REQUEST", severity="HIGH",
                             description=f"{u.request_code}: {u.reason}"))

    db.add(AuditLog(actor_reference=actor, action="OPTIMIZATION_RUN", entity_type="optimization_run",
                    entity_id=run_code, new_value=json.dumps(plan.metrics),
                    description=f"{plan.method} on timetable {version.version_code}; status {plan.status}"))
    return run


def run_both(db: Session, version_code: str, rules_in: RulesetIn, actor: str):
    version = db.scalar(select(TimetableVersion).where(TimetableVersion.version_code == version_code))
    if not version:
        raise LookupError("Timetable version not found.")
    movements, section_map = load_inputs(db, version_code)
    requests, division_id = load_requests(db)
    if not requests:
        raise LookupError("No pending maintenance requests. Either every request is already in an "
                          "approved block, or no maintenance_requests CSV has been imported.")

    rules = to_ruleset(rules_in)
    known = set(section_map)
    approved = load_approved(db)
    baseline = plan_greedy(requests, movements, known, rules, fixed=approved)
    optimized = plan_optimized(requests, movements, known, rules, fixed=approved)

    try:
        started = datetime.utcnow()
        stamp = f"{started:%Y%m%d%H%M%S}-{uuid.uuid4().hex[:6].upper()}"
        ruleset = _ruleset_row(db, rules_in, division_id)
        sections = {s.section_code: s.id for s in db.scalars(select(RailwaySection))}
        req_ids = {m.request_code: m.id for m in db.scalars(select(MaintenanceRequest))}
        base_run = _save_plan(db, baseline, f"RUN-{stamp}-BASE", version, division_id, ruleset, sections, req_ids, started, actor)
        opt_run = _save_plan(db, optimized, f"RUN-{stamp}-OPT", version, division_id, ruleset, sections, req_ids, started, actor)
        db.commit()
    except Exception:
        db.rollback()
        raise
    return base_run.run_code, baseline, opt_run.run_code, optimized, approved