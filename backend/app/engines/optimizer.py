"""Block optimizer. Pure Python plus OR-Tools CP-SAT: no database, no web framework.

Safety rules are hard constraints. The solver only chooses among safe options and
every final block is verified again by the safety engine before it is returned.
Default values are TEST values, not official railway rules.
"""
import math
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timedelta

from app.engines.conflicts import BlockIn
from app.engines.safety import validate_block

PRIORITY_WEIGHT = {"HIGH": 3, "NORMAL": 2, "LOW": 1}
DEFAULT_WEIGHT = 2
# Test assumption: these work categories may be merged into one mega-block.
COMPATIBLE_GROUPS = (frozenset({"TRACK_INSPECTION", "TRACK_REPAIR", "SIGNAL_MAINTENANCE"}),)
BIG = 1_000_000  # one scheduled request outweighs any possible total shift
DEFAULT_MERGE_BONUS = 30  # minutes of shifting that merging two compatible jobs is worth
GREEDY = "GREEDY_BASELINE"
CPSAT = "CP_SAT_OPTIMIZER"


@dataclass(frozen=True)
class RequestIn:
    request_code: str
    section_code: str
    work_category: str
    duration_minutes: int
    earliest_start: datetime
    latest_start: datetime
    preferred_start: datetime | None = None
    priority: str | None = None


@dataclass(frozen=True)
class Placement:
    request: RequestIn
    start: datetime

    @property
    def end(self) -> datetime:
        return self.start + timedelta(minutes=self.request.duration_minutes)


@dataclass(frozen=True)
class Part:
    request_code: str
    work_category: str
    start: datetime
    end: datetime


@dataclass(frozen=True)
class FinalBlock:
    block_code: str
    section_code: str
    start: datetime
    end: datetime
    kind: str  # SINGLE or MEGA
    parts: tuple
    shift_minutes: int
    explanation: str
    checks: tuple


@dataclass(frozen=True)
class Unscheduled:
    request_code: str
    reason: str


@dataclass(frozen=True)
class PlanResult:
    method: str
    status: str
    blocks: tuple
    unscheduled: tuple
    metrics: dict


def _weight(r):
    return PRIORITY_WEIGHT.get((r.priority or "").upper(), DEFAULT_WEIGHT)


def _preferred(r):
    return r.preferred_start or r.earliest_start


def _shift(r, start):
    return abs(int((start - _preferred(r)).total_seconds() // 60))


def _hm(dt):
    return dt.strftime("%H:%M")


def _origin(requests, step):
    first = min(r.earliest_start for r in requests).replace(second=0, microsecond=0)
    return first - timedelta(minutes=first.minute % step)


def _grid(r, origin, step):
    unit = 60 * step
    lo = -((-int((r.earliest_start - origin).total_seconds())) // unit)
    hi = int((r.latest_start - origin).total_seconds()) // unit
    return lo, hi


def _precheck(r, known_sections, rules, origin, step):
    if r.section_code not in known_sections:
        return f"Section {r.section_code} is not in the network data."
    if r.section_code in rules.forbidden_sections:
        return f"Section {r.section_code} is on the no-block list; blocks are never allowed there."
    if r.duration_minutes < rules.min_block_minutes:
        return (f"The work needs {r.duration_minutes} min, shorter than the minimum "
                f"block of {rules.min_block_minutes} min.")
    if r.duration_minutes > rules.max_block_minutes:
        return (f"The work needs {r.duration_minutes} min, longer than the maximum "
                f"block of {rules.max_block_minutes} min.")
    lo, hi = _grid(r, origin, step)
    if lo > hi:
        return (f"No start time on the {step}-minute grid lies between "
                f"{_hm(r.earliest_start)} and {_hm(r.latest_start)}.")
    return None


def _fail_text(fails, r, lo, hi):
    top = ", ".join(f"{rule} ({n})" for rule, n in sorted(fails.items(), key=lambda kv: (-kv[1], kv[0])))
    return (f"Tried {hi - lo + 1} start time(s) between {_hm(r.earliest_start)} and "
            f"{_hm(r.latest_start)}; every one failed: {top}.")


def _diagnose(r, movements, rules, origin, step, fixed=()):
    """Why could this request not be scheduled? Tested with only the already approved blocks."""
    lo, hi = _grid(r, origin, step)
    fails = Counter()
    for k in range(lo, hi + 1):
        start = origin + timedelta(minutes=k * step)
        block = BlockIn(r.request_code, r.section_code, start, start + timedelta(minutes=r.duration_minutes))
        res = validate_block(block, movements, fixed, rules)
        if res.approved:
            return "It fits on its own, but no start time is left once the other requests are placed."
        fails.update(c.rule for c in res.violations)
    return _fail_text(fails, r, lo, hi)


def _compatible(a, b):
    return a == b or any(a in g and b in g for g in COMPATIBLE_GROUPS)


def _merge(placements, movements, rules, fixed=()):
    """Merge only back-to-back blocks on one section with compatible work, and only if the
    merged block passes every safety rule."""
    by_section = {}
    for p in placements:
        by_section.setdefault(p.request.section_code, []).append(p)

    groups = []
    for section, items in by_section.items():
        items.sort(key=lambda p: (p.start, p.request.request_code))
        current = [items[0]]
        for p in items[1:]:
            ok = (current[-1].end == p.start and
                  all(_compatible(q.request.work_category, p.request.work_category) for q in current))
            if ok:
                merged = BlockIn("MERGED", section, current[0].start, p.end)
                members = {id(q) for q in current} | {id(p)}
                others = list(fixed) + [BlockIn(q.request.request_code, q.request.section_code, q.start, q.end)
                          for q in placements if id(q) not in members]
                ok = validate_block(merged, movements, others, rules).approved
            if ok:
                current.append(p)
            else:
                groups.append(current)
                current = [p]
        groups.append(current)
    return groups


def _explain(group, method, movements, rules, others, block):
    if len(group) > 1:
        listing = ", ".join(f"{p.request.request_code} ({p.request.work_category}, "
                            f"{_hm(p.start)}-{_hm(p.end)})" for p in group)
        minutes = int((block.end - block.start).total_seconds() // 60)
        moved = sum(_shift(p.request, p.start) for p in group)
        text = (f"Mega-block: merged {len(group)} requests on {block.section_code}: {listing}. "
                f"They run back-to-back, their work categories are compatible, the merged block is "
                f"{minutes} min (limit {rules.max_block_minutes} min) and it passed every safety rule.")
        if moved:
            text += f" Start times were moved {moved} min in total from their preferred starts to make them back-to-back."
        return text
    p = group[0]
    r = p.request
    base = f"{r.request_code} ({r.work_category}) placed {_hm(p.start)}-{_hm(p.end)} on {r.section_code}."
    pref = _preferred(r)
    if p.start == pref:
        return base + " It starts at its preferred time and passed every safety rule."

    shift = _shift(r, p.start)
    direction = "later" if p.start > pref else "earlier"
    test = BlockIn(r.request_code, r.section_code, pref, pref + timedelta(minutes=r.duration_minutes))
    res = validate_block(test, movements, others, rules)
    if res.approved:
        tail = ("so that more requests fit overall." if method == CPSAT
                else "because the baseline takes the earliest safe start.")
        return f"{base} Placed {shift} min {direction} than its preferred start {_hm(pref)} {tail}"
    failed = ", ".join(sorted({c.rule for c in res.violations}))
    return (f"{base} Placed {shift} min {direction} than its preferred start {_hm(pref)}; "
            f"starting at the preferred time would break: {failed}.")


def _finish(method, status, groups, total, unscheduled, movements, rules, fixed=()):
    unscheduled = list(unscheduled)

    # Final safety gate: every block (merged or not) is validated against the blocks accepted so far.
    gate, accepted = list(fixed), []
    for g in sorted(groups, key=lambda g: (g[0].start, g[0].request.request_code)):
        block = BlockIn("+".join(p.request.request_code for p in g),
                        g[0].request.section_code, g[0].start, g[-1].end)
        res = validate_block(block, movements, gate, rules)
        if res.approved:
            gate.append(block)
            accepted.append((g, block, res))
        else:
            reason = "Rejected by the final safety check: " + " ".join(c.message for c in res.violations)
            unscheduled += [Unscheduled(p.request.request_code, reason) for p in g]

    finals = []
    for i, (g, block, res) in enumerate(accepted, start=1):
        others = [b for b in gate if b is not block]
        finals.append(FinalBlock(
            block_code=f"B{i:02d}", section_code=block.section_code, start=block.start, end=block.end,
            kind="MEGA" if len(g) > 1 else "SINGLE",
            parts=tuple(Part(p.request.request_code, p.request.work_category, p.start, p.end) for p in g),
            shift_minutes=sum(_shift(p.request, p.start) for p in g),
            explanation=_explain(g, method, movements, rules, others, block),
            checks=res.checks,
        ))

    scheduled = sum(len(f.parts) for f in finals)
    metrics = {
        "requests_total": total,
        "scheduled": scheduled,
        "unscheduled": total - scheduled,
        "blocks": len(finals),
        "mega_blocks": sum(1 for f in finals if f.kind == "MEGA"),
        "total_block_minutes": sum(int((f.end - f.start).total_seconds() // 60) for f in finals),
        "total_shift_minutes": sum(f.shift_minutes for f in finals),
        "safety_violations": 0,  # every returned block passed all safety rules
    }
    return PlanResult(method, status, tuple(finals),
                      tuple(sorted(unscheduled, key=lambda u: u.request_code)), metrics)


def _fixed_load(fixed, rel, capacity):
    """(start, length, demand) pieces for approved blocks. Demand is capped at capacity so that
    blocks approved earlier under a looser limit cannot make the whole model infeasible."""
    edges = sorted({rel(t) for b in fixed for t in (b.start, b.end)})
    for a, b in zip(edges, edges[1:]):
        load = sum(1 for f in fixed if rel(f.start) < b and a < rel(f.end))
        if load:
            yield a, b - a, min(load, capacity)


def plan_greedy(requests, movements, known_sections, rules, step=5, fixed=()):
    """Baseline: requests in order of earliest start; each gets the first safe start."""
    if not requests:
        return _finish(GREEDY, "COMPLETE", [], 0, [], movements, rules, fixed)
    origin = _origin(requests, step)
    placed, placements, unscheduled = list(fixed), [], []

    for r in sorted(requests, key=lambda r: (r.earliest_start, r.request_code)):
        problem = _precheck(r, known_sections, rules, origin, step)
        if problem:
            unscheduled.append(Unscheduled(r.request_code, problem))
            continue
        lo, hi = _grid(r, origin, step)
        fails, chosen = Counter(), None
        for k in range(lo, hi + 1):
            start = origin + timedelta(minutes=k * step)
            block = BlockIn(r.request_code, r.section_code, start, start + timedelta(minutes=r.duration_minutes))
            res = validate_block(block, movements, placed, rules)
            if res.approved:
                chosen = (start, block)
                break
            fails.update(c.rule for c in res.violations)
        if chosen:
            placed.append(chosen[1])
            placements.append(Placement(r, chosen[0]))
        else:
            unscheduled.append(Unscheduled(r.request_code, _fail_text(fails, r, lo, hi)))

    return _finish(GREEDY, "COMPLETE", [[p] for p in placements], len(requests), unscheduled, movements, rules, fixed)

def plan_optimized(requests, movements, known_sections, rules, step=5, time_limit=10.0, merge=True,
                   merge_bonus_minutes=DEFAULT_MERGE_BONUS, fixed=()):
    """CP-SAT: maximise weighted scheduled requests, then minimise minutes moved from the
    preferred start. Safety rules are hard constraints; blocks are merged afterwards."""
    if not requests:
        return _finish(CPSAT, "NO_REQUESTS", [], 0, [], movements, rules, fixed)

    from ortools.sat.python import cp_model

    origin = _origin(requests, step)

    def rel(dt):
        return int((dt - origin).total_seconds() // 60)

    model = cp_model.CpModel()
    gap = rules.min_gap_minutes
    items, unscheduled, terms = [], [], []

    for n, r in enumerate(sorted(requests, key=lambda r: r.request_code)):
        problem = _precheck(r, known_sections, rules, origin, step)
        if problem:
            unscheduled.append(Unscheduled(r.request_code, problem))
            continue

        d = r.duration_minutes
        lo, hi = _grid(r, origin, step)
        k = model.NewIntVar(lo, hi, f"k{n}")
        start = model.NewIntVar(lo * step, hi * step, f"s{n}")
        model.Add(start == k * step)
        present = model.NewBoolVar(f"p{n}")
        interval = model.NewOptionalFixedSizeIntervalVar(start, d, present, f"i{n}")

        # Train clearance: the block ends gap minutes before a train enters, or starts gap minutes after it leaves.
        for j, m in enumerate(movements):
            if m.section_code != r.section_code:
                continue
            before = model.NewBoolVar(f"b{n}_{j}")
            model.Add(start + d + gap <= rel(m.entry)).OnlyEnforceIf([present, before])
            model.Add(start >= rel(m.exit) + gap).OnlyEnforceIf([present, before.Not()])

        # Peak windows: the block must stay entirely before or after each window.
        day, last = r.earliest_start.date(), (r.latest_start + timedelta(minutes=d)).date()
        while day <= last:
            for q, w in enumerate(rules.peak_windows):
                ws = rel(datetime.combine(day, w.start))
                we = rel(datetime.combine(day, w.end))
                side = model.NewBoolVar(f"w{n}_{day.toordinal()}_{q}")
                model.Add(start + d <= ws).OnlyEnforceIf([present, side])
                model.Add(start >= we).OnlyEnforceIf([present, side.Not()])
            day += timedelta(days=1)

        # Approved blocks on the same section: entirely before or after them.
        for j, f in enumerate(fixed):
            if f.section_code != r.section_code:
                continue
            side = model.NewBoolVar(f"f{n}_{j}")
            model.Add(start + d <= rel(f.start)).OnlyEnforceIf([present, side])
            model.Add(start >= rel(f.end)).OnlyEnforceIf([present, side.Not()])

        pref = rel(_preferred(r))
        dev = model.NewIntVar(0, max(abs(lo * step - pref), abs(hi * step - pref)), f"d{n}")
        model.Add(dev >= start - pref).OnlyEnforceIf(present)
        model.Add(dev >= pref - start).OnlyEnforceIf(present)

        terms.append(BIG * _weight(r) * present)
        terms.append(-dev)
        items.append((r, start, present, interval))
    # Reward back-to-back compatible requests on one section: the merge step can then turn them
    # into a mega-block. The reward is worth merge_bonus_minutes of shifting, never a whole request.
    if merge and merge_bonus_minutes > 0:
        for a in range(len(items)):
            for b in range(len(items)):
                if a == b:
                    continue
                ra, sa, pa, _ = items[a]
                rb, sb, pb, _ = items[b]
                if ra.section_code != rb.section_code:
                    continue
                if not _compatible(ra.work_category, rb.work_category):
                    continue
                if ra.duration_minutes + rb.duration_minutes > rules.max_block_minutes:
                    continue
                adj = model.NewBoolVar(f"adj{a}_{b}")
                model.AddImplication(adj, pa)
                model.AddImplication(adj, pb)
                model.Add(sb == sa + ra.duration_minutes).OnlyEnforceIf(adj)
                terms.append(merge_bonus_minutes * adj)
    placements = []
    status_name = "NO_FEASIBLE_REQUESTS"
    if items:
        intervals, demands = [it[3] for it in items], [1] * len(items)
        for q, (a, length, load) in enumerate(_fixed_load(fixed, rel, rules.max_concurrent_blocks)):
            intervals.append(model.NewFixedSizeIntervalVar(a, length, f"a{q}"))
            demands.append(load)
        model.AddCumulative(intervals, demands, rules.max_concurrent_blocks)
        for code in {it[0].section_code for it in items}:
            model.AddNoOverlap([it[3] for it in items if it[0].section_code == code])
        model.Maximize(sum(terms))
        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = time_limit
        solver.parameters.random_seed = 1
        status = solver.Solve(model)
        status_name = solver.StatusName(status)
        ok = status in (cp_model.OPTIMAL, cp_model.FEASIBLE)
        for r, start, present, _ in items:
            if ok and solver.Value(present):
                placements.append(Placement(r, origin + timedelta(minutes=solver.Value(start))))
            elif ok:
                unscheduled.append(Unscheduled(r.request_code, _diagnose(r, movements, rules, origin, step, fixed)))
            else:
                unscheduled.append(Unscheduled(r.request_code, f"The solver found no plan (status {status_name})."))

    groups = _merge(placements, movements, rules, fixed) if (merge and placements) else [[p] for p in placements]
    return _finish(CPSAT, status_name, groups, len(requests), unscheduled, movements, rules, fixed)