from datetime import datetime

import pytest

from app.engines.conflicts import BlockIn, MovementIn
from app.engines.optimizer import RequestIn, plan_greedy, plan_optimized
from app.engines.safety import SafetyRuleset, validate_block


def dt(h, m=0):
    return datetime(2026, 12, 10, h, m)


SECTIONS = {"TSEC01", "TSEC02", "TSEC03", "TSEC04"}
RULES = SafetyRuleset()  # gap 10, block 15 to 240 min, one block at a time

_ROWS = [
    ("T0001", "EXPRESS", "TSEC01", (8, 0), (8, 10), "UP"), ("T0001", "EXPRESS", "TSEC02", (8, 10), (8, 25), "UP"),
    ("T0001", "EXPRESS", "TSEC03", (8, 25), (8, 40), "UP"), ("T0001", "EXPRESS", "TSEC04", (8, 40), (8, 50), "UP"),
    ("T0002", "PASSENGER", "TSEC01", (8, 20), (8, 40), "UP"), ("T0002", "PASSENGER", "TSEC02", (8, 40), (9, 5), "UP"),
    ("T0002", "PASSENGER", "TSEC03", (9, 5), (9, 25), "UP"), ("T0002", "PASSENGER", "TSEC04", (9, 25), (9, 40), "UP"),
    ("T0003", "FREIGHT", "TSEC04", (9, 0), (9, 15), "DOWN"), ("T0003", "FREIGHT", "TSEC03", (9, 15), (9, 35), "DOWN"),
    ("T0003", "FREIGHT", "TSEC02", (9, 35), (10, 0), "DOWN"), ("T0003", "FREIGHT", "TSEC01", (10, 0), (10, 15), "DOWN"),
]
MOVES = [MovementIn(t, c, s, dt(*a), dt(*b), d) for t, c, s, a, b, d in _ROWS]


def req(code, sec, cat, dur, earliest, latest, pref=None, prio=None):
    return RequestIn(code, sec, cat, dur, dt(*earliest), dt(*latest), dt(*pref) if pref else None, prio)


SCENARIO = [
    req("REQ-001", "TSEC01", "TRACK_INSPECTION", 20, (8, 50), (9, 30), (8, 50)),
    req("REQ-002", "TSEC01", "TRACK_REPAIR", 20, (8, 50), (9, 30), (9, 10)),
    req("REQ-003", "TSEC01", "SIGNAL_MAINTENANCE", 20, (8, 50), (9, 30), (9, 30)),
    req("REQ-004", "TSEC04", "SIGNAL_MAINTENANCE", 30, (9, 50), (11, 0), (9, 50)),
    req("REQ-005", "TSEC02", "TRACK_INSPECTION", 30, (10, 10), (10, 15), (10, 10), "HIGH"),
]


def test_greedy_picks_earliest_safe_start():
    r = req("R", "TSEC01", "TRACK_REPAIR", 20, (8, 0), (9, 30))
    res = plan_greedy([r], MOVES, SECTIONS, RULES)
    assert res.blocks[0].start == dt(8, 50)
    assert res.metrics["total_shift_minutes"] == 50


def test_greedy_leaves_narrow_request_unscheduled():
    res = plan_greedy(SCENARIO, MOVES, SECTIONS, RULES)
    assert res.metrics["scheduled"] == 4
    assert res.metrics["blocks"] == 4
    assert res.metrics["mega_blocks"] == 0
    assert [u.request_code for u in res.unscheduled] == ["REQ-005"]
    assert "CONCURRENT_BLOCKS" in res.unscheduled[0].reason


def test_forbidden_section_is_unscheduled():
    rules = SafetyRuleset(forbidden_sections=frozenset({"TSEC01"}))
    res = plan_greedy([SCENARIO[0]], MOVES, SECTIONS, rules)
    assert res.blocks == ()
    assert "no-block list" in res.unscheduled[0].reason


def test_too_long_request_is_unscheduled():
    r = req("R", "TSEC01", "TRACK_REPAIR", 300, (8, 0), (9, 0))
    res = plan_greedy([r], MOVES, SECTIONS, RULES)
    assert "longer than the maximum" in res.unscheduled[0].reason


def test_optimizer_schedules_all_and_merges():
    pytest.importorskip("ortools")
    res = plan_optimized(SCENARIO, MOVES, SECTIONS, RULES)
    assert res.status == "OPTIMAL"
    assert res.metrics["scheduled"] == 5
    assert res.metrics["unscheduled"] == 0
    assert res.metrics["blocks"] == 3
    assert res.metrics["total_shift_minutes"] == 50
    mega = [b for b in res.blocks if b.kind == "MEGA"]
    assert len(mega) == 1
    assert (mega[0].section_code, mega[0].start, mega[0].end) == ("TSEC01", dt(8, 50), dt(9, 50))
    assert [p.request_code for p in mega[0].parts] == ["REQ-001", "REQ-002", "REQ-003"]
    # adjacent blocks on different sections are never merged
    singles = {b.parts[0].request_code for b in res.blocks if b.kind == "SINGLE"}
    assert singles == {"REQ-004", "REQ-005"}


def test_optimizer_final_blocks_pass_safety():
    pytest.importorskip("ortools")
    res = plan_optimized(SCENARIO, MOVES, SECTIONS, RULES)
    for b in res.blocks:
        others = [BlockIn(o.block_code, o.section_code, o.start, o.end) for o in res.blocks if o is not b]
        mine = BlockIn(b.block_code, b.section_code, b.start, b.end)
        assert validate_block(mine, MOVES, others, RULES).approved


def test_incompatible_categories_are_not_merged():
    pytest.importorskip("ortools")
    reqs = [
        req("X1", "TSEC01", "TRACK_REPAIR", 20, (8, 50), (9, 30), (8, 50)),
        req("X2", "TSEC01", "OHE_MAINTENANCE", 20, (8, 50), (9, 30), (9, 10)),
    ]
    res = plan_optimized(reqs, MOVES, SECTIONS, RULES)
    assert res.metrics["blocks"] == 2
    assert res.metrics["mega_blocks"] == 0


def test_priority_decides_when_only_one_fits():
    pytest.importorskip("ortools")
    reqs = [
        req("REQ-X", "TSEC01", "TRACK_REPAIR", 40, (8, 50), (9, 10), prio="HIGH"),
        req("REQ-Y", "TSEC01", "TRACK_REPAIR", 40, (8, 50), (9, 10), prio="LOW"),
    ]
    res = plan_optimized(reqs, MOVES, SECTIONS, RULES)
    assert [p.request_code for b in res.blocks for p in b.parts] == ["REQ-X"]
    assert [u.request_code for u in res.unscheduled] == ["REQ-Y"]
    assert "on its own" in res.unscheduled[0].reason


GAPPED = [
    req("G1", "TSEC01", "TRACK_INSPECTION", 20, (8, 50), (9, 30), (8, 50)),
    req("G2", "TSEC01", "TRACK_REPAIR", 20, (8, 50), (9, 30), (9, 30)),
]


def test_optimizer_moves_a_job_to_enable_a_merge():
    res = plan_optimized(GAPPED, MOVES, SECTIONS, RULES)
    assert res.metrics["scheduled"] == 2
    assert res.metrics["blocks"] == 1
    assert res.metrics["mega_blocks"] == 1
    assert res.metrics["total_shift_minutes"] == 20
    b = res.blocks[0]
    assert (b.start, b.end) == (dt(8, 50), dt(9, 30))
    assert "moved 20 min in total" in b.explanation


def test_bonus_too_small_to_justify_the_shift():
    res = plan_optimized(GAPPED, MOVES, SECTIONS, RULES, merge_bonus_minutes=10)
    assert res.metrics["blocks"] == 2
    assert res.metrics["mega_blocks"] == 0
    assert res.metrics["total_shift_minutes"] == 0


def test_bonus_zero_means_no_merging_incentive():
    res = plan_optimized(GAPPED, MOVES, SECTIONS, RULES, merge_bonus_minutes=0)
    assert res.metrics["blocks"] == 2
    assert res.metrics["total_shift_minutes"] == 0


def test_bonus_never_merges_incompatible_work():
    reqs = [
        req("H1", "TSEC01", "TRACK_INSPECTION", 20, (8, 50), (9, 30), (8, 50)),
        req("H2", "TSEC01", "OHE_MAINTENANCE", 20, (8, 50), (9, 30), (9, 30)),
    ]
    res = plan_optimized(reqs, MOVES, SECTIONS, RULES)
    assert res.metrics["mega_blocks"] == 0
    assert res.metrics["total_shift_minutes"] == 0


def test_bonus_respects_max_block_length():
    rules = SafetyRuleset(max_block_minutes=30)
    res = plan_optimized(GAPPED, MOVES, SECTIONS, rules)
    assert res.metrics["mega_blocks"] == 0
    assert res.metrics["total_shift_minutes"] == 0

@pytest.mark.parametrize("planner", [plan_greedy, plan_optimized])
@pytest.mark.parametrize("limit", [1, 3])
def test_approved_block_is_never_overlapped(planner, limit):
    approved = BlockIn("OLD", "TSEC01", dt(8, 50), dt(9, 10))
    r = req("R", "TSEC01", "TRACK_REPAIR", 20, (8, 50), (9, 30), (8, 50))
    res = planner([r], MOVES, SECTIONS, SafetyRuleset(max_concurrent_blocks=limit), fixed=[approved])
    assert res.metrics["scheduled"] == 1
    assert res.blocks[0].start == dt(9, 10)


@pytest.mark.parametrize("planner", [plan_greedy, plan_optimized])
def test_approved_block_uses_up_concurrency(planner):
    approved = BlockIn("OLD", "TSEC04", dt(8, 50), dt(9, 50))
    r = req("R", "TSEC01", "TRACK_REPAIR", 20, (8, 50), (9, 10))
    res = planner([r], MOVES, SECTIONS, RULES, fixed=[approved])
    assert res.blocks == ()
    assert "CONCURRENT_BLOCKS" in res.unscheduled[0].reason


def test_overlapping_approved_blocks_do_not_break_the_solver():
    """Looser limit par approve hue blocks, baad mein sakht limit se run."""
    approved = [BlockIn("A", "TSEC02", dt(8, 50), dt(9, 0)), BlockIn("B", "TSEC03", dt(8, 50), dt(9, 0))]
    r = req("R", "TSEC01", "TRACK_REPAIR", 20, (8, 50), (9, 30))
    res = plan_optimized([r], MOVES, SECTIONS, RULES, fixed=approved)
    assert res.metrics["scheduled"] == 1
    assert res.blocks[0].start == dt(9, 0)
