from datetime import datetime, time

from app.engines.conflicts import BlockIn, MovementIn
from app.engines.safety import PeakWindow, SafetyRuleset, validate_block


def dt(h, m=0):
    return datetime(2026, 12, 10, h, m)


def block(s, e, sec="S1", code="B1"):
    return BlockIn(code, sec, s, e)


def mv(train, sec, s, e):
    return MovementIn(train, "EXPRESS", sec, s, e, "UP")


def failed(result):
    return {c.rule for c in result.checks if not c.passed}


def test_clean_block_is_approved():
    r = validate_block(block(dt(9), dt(10)), [], [], SafetyRuleset())
    assert r.approved
    assert len(r.checks) == 5
    assert all(c.passed for c in r.checks)


def test_end_before_start_is_rejected():
    r = validate_block(block(dt(10), dt(9)), [], [], SafetyRuleset())
    assert not r.approved
    assert failed(r) == {"BLOCK_DURATION"}
    assert len(r.checks) == 1


def test_too_short():
    r = validate_block(block(dt(9), dt(9, 10)), [], [], SafetyRuleset())
    assert failed(r) == {"BLOCK_DURATION"}


def test_too_long():
    r = validate_block(block(dt(9), dt(14)), [], [], SafetyRuleset())
    assert failed(r) == {"BLOCK_DURATION"}


def test_forbidden_section():
    rules = SafetyRuleset(forbidden_sections=frozenset({"S1"}))
    r = validate_block(block(dt(9), dt(10)), [], [], rules)
    assert not r.approved
    assert failed(r) == {"SECTION_ALLOWED"}


def test_peak_overlap_rejected():
    rules = SafetyRuleset(peak_windows=(PeakWindow(time(8), time(10)),))
    r = validate_block(block(dt(9), dt(10, 30)), [], [], rules)
    assert failed(r) == {"PEAK_HOURS"}


def test_peak_touching_is_ok():
    rules = SafetyRuleset(peak_windows=(PeakWindow(time(8), time(10)),))
    r = validate_block(block(dt(10), dt(11)), [], [], rules)
    assert r.approved


def test_train_inside_block():
    r = validate_block(block(dt(9), dt(10)), [mv("A", "S1", dt(9, 10), dt(9, 20))], [], SafetyRuleset())
    assert failed(r) == {"TRAIN_CLEARANCE"}
    assert "A" in r.violations[0].message


def test_gap_changes_verdict():
    trains = [mv("A", "S1", dt(8, 40), dt(8, 55))]
    assert not validate_block(block(dt(9), dt(10)), trains, [], SafetyRuleset(min_gap_minutes=10)).approved
    assert validate_block(block(dt(9), dt(10)), trains, [], SafetyRuleset(min_gap_minutes=5)).approved


def test_other_section_ignored():
    r = validate_block(block(dt(9), dt(10)), [mv("A", "S2", dt(9, 10), dt(9, 20))], [], SafetyRuleset())
    assert r.approved


def test_concurrent_blocks():
    other = [BlockIn("X", "S2", dt(9, 30), dt(10, 30))]
    r = validate_block(block(dt(9), dt(10)), [], other, SafetyRuleset(max_concurrent_blocks=1))
    assert failed(r) == {"CONCURRENT_BLOCKS"}
    assert validate_block(block(dt(9), dt(10)), [], other, SafetyRuleset(max_concurrent_blocks=2)).approved
    touching = [BlockIn("X", "S2", dt(10), dt(11))]
    assert validate_block(block(dt(9), dt(10)), [], touching, SafetyRuleset(max_concurrent_blocks=1)).approved


def test_all_violations_reported():
    rules = SafetyRuleset(forbidden_sections=frozenset({"S1"}))
    r = validate_block(block(dt(9), dt(10)), [mv("A", "S1", dt(9, 10), dt(9, 20))], [], rules)
    assert failed(r) == {"SECTION_ALLOWED", "TRAIN_CLEARANCE"}
    assert len(r.violations) == 2


def test_synthetic_corridor_gap():
    trains = [mv("T0002", "TSEC01", dt(8, 20), dt(8, 40)), mv("T0003", "TSEC01", dt(10), dt(10, 15))]
    b = block(dt(9), dt(10), "TSEC01")
    assert validate_block(b, trains, [], SafetyRuleset(min_gap_minutes=0)).approved
    r = validate_block(b, trains, [], SafetyRuleset(min_gap_minutes=10))
    assert failed(r) == {"TRAIN_CLEARANCE"}