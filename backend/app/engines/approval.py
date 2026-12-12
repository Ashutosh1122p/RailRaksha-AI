"""Approval rules. Pure Python: no database, no web framework.

A human decision never overrides safety: a block can be approved only if its stored
safety validation PASSED and it does not clash with blocks that are already approved.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class ApprovalCheck:
    allowed: bool
    reason: str | None = None


def _no(reason: str) -> ApprovalCheck:
    return ApprovalCheck(False, reason)


def check_decision(decision, validation_status, already_decided,
                   same_section_overlaps=(), other_overlaps=(), max_concurrent=1):
    if already_decided:
        return _no(f"This block already has a final decision ({already_decided}); it cannot be changed.")
    if validation_status is None:
        return _no("This block has no safety validation on record, so no decision can be recorded.")
    if decision == "REJECTED":
        return ApprovalCheck(True)
    if decision != "APPROVED":
        return _no(f"Unknown decision: {decision}")
    if validation_status != "PASSED":
        return _no(f"Safety validation status is {validation_status}; only blocks that PASSED can be approved.")
    if same_section_overlaps:
        return _no("This block overlaps already approved block(s) "
                   + ", ".join(same_section_overlaps) + " on the same section.")
    total = len(other_overlaps) + 1
    if total > max_concurrent:
        return _no(f"Approving would put {total} blocks at the same time "
                   f"({', '.join(other_overlaps)} already approved); "
                   f"at most {max_concurrent} may run at once.")
    return ApprovalCheck(True)