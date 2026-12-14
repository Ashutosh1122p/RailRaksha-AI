"""Safety validation engine. Pure Python: no database, no web framework.

Safety is a hard constraint: if any rule fails, the block is rejected.
Default values are TEST values for the demo, not official railway rules.
"""
from dataclasses import dataclass
from datetime import datetime, time, timedelta

from app.engines.conflicts import BlockIn, conflict_window, detect_block_conflicts


@dataclass(frozen=True)
class PeakWindow:
    start: time
    end: time  # same-day window, end must be after start


@dataclass(frozen=True)
class SafetyRuleset:
    name: str = "DEFAULT_TEST"
    min_gap_minutes: int = 10
    min_block_minutes: int = 15
    max_block_minutes: int = 240
    forbidden_sections: frozenset = frozenset()
    peak_windows: tuple = ()
    max_concurrent_blocks: int = 1


@dataclass(frozen=True)
class RuleCheck:
    rule: str
    passed: bool
    message: str


@dataclass(frozen=True)
class ValidationResult:
    approved: bool
    checks: tuple

    @property
    def violations(self):
        return tuple(c for c in self.checks if not c.passed)


def _peak_hits(block, windows):
    hits = []
    day, last = block.start.date(), block.end.date()
    while day <= last:
        for w in windows:
            ws, we = datetime.combine(day, w.start), datetime.combine(day, w.end)
            win = conflict_window(block.start, block.end, ws, we, 0)
            if win and win[2]:
                hits.append((w, win[0], win[1]))
        day += timedelta(days=1)
    return hits


def validate_block(block: BlockIn, movements, existing_blocks, rules: SafetyRuleset) -> ValidationResult:
    if block.end <= block.start:
        return ValidationResult(False, (RuleCheck("BLOCK_DURATION", False, "End must be after start."),))

    checks = []

    # 1. Duration
    minutes = int((block.end - block.start).total_seconds() // 60)
    if minutes < rules.min_block_minutes:
        checks.append(RuleCheck("BLOCK_DURATION", False,
                                f"Block is {minutes} min, shorter than the minimum of {rules.min_block_minutes} min."))
    elif minutes > rules.max_block_minutes:
        checks.append(RuleCheck("BLOCK_DURATION", False,
                                f"Block is {minutes} min, longer than the maximum of {rules.max_block_minutes} min."))
    else:
        checks.append(RuleCheck("BLOCK_DURATION", True,
                                f"Block length is {minutes} min (allowed {rules.min_block_minutes} to {rules.max_block_minutes} min)."))

    # 2. Section allowed
    if block.section_code in rules.forbidden_sections:
        checks.append(RuleCheck("SECTION_ALLOWED", False,
                                f"Section {block.section_code} is on the no-block list; blocks are never allowed here."))
    else:
        checks.append(RuleCheck("SECTION_ALLOWED", True,
                                f"Section {block.section_code} is not on the no-block list."))

    # 3. Peak hours
    hits = _peak_hits(block, rules.peak_windows)
    if hits:
        text = "; ".join(f"overlaps peak window {w.start:%H:%M}-{w.end:%H:%M} between {s:%H:%M} and {e:%H:%M}"
                         for w, s, e in hits)
        checks.append(RuleCheck("PEAK_HOURS", False, "Block " + text + "."))
    else:
        checks.append(RuleCheck("PEAK_HOURS", True,
                                "Block is outside all peak windows." if rules.peak_windows
                                else "No peak windows are configured."))

    # 4. Train clearance (conflict engine, hard constraint)
    conflicts = detect_block_conflicts(block, movements, rules.min_gap_minutes)
    if conflicts:
        checks.append(RuleCheck("TRAIN_CLEARANCE", False, " ".join(c.explanation for c in conflicts)))
    else:
        checks.append(RuleCheck("TRAIN_CLEARANCE", True,
                                f"No train is on {block.section_code} during the block or within "
                                f"{rules.min_gap_minutes} min of it."))

    # 5. Concurrent blocks (counted across all sections: shared maintenance resources)
    overlapping, same_section = [], []
    for other in existing_blocks:
        win = conflict_window(block.start, block.end, other.start, other.end, 0)
        if win and win[2]:
            overlapping.append(other.block_code)
            if other.section_code == block.section_code:
                same_section.append(other.block_code)
    total = len(overlapping) + 1
    if same_section:
        checks.append(RuleCheck("CONCURRENT_BLOCKS", False,
                                f"Section {block.section_code} already has a block at this time "
                                f"({', '.join(same_section)})."))
    elif total > rules.max_concurrent_blocks:
        checks.append(RuleCheck("CONCURRENT_BLOCKS", False,
                                f"{len(overlapping)} other block(s) already run at this time ({', '.join(overlapping)}); "
                                f"at most {rules.max_concurrent_blocks} block(s) may run at once, including this one."))
    else:
        checks.append(RuleCheck("CONCURRENT_BLOCKS", True,
                                f"{total} block(s) at this time, within the limit of {rules.max_concurrent_blocks}."))

    return ValidationResult(all(c.passed for c in checks), tuple(checks))