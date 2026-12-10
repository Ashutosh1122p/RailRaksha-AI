from datetime import datetime

from app.engines.conflicts import (
    BlockIn, MovementIn, SectionIn, detect_block_conflicts, detect_train_conflicts,
)


def dt(h, m=0):
    return datetime(2026, 12, 10, h, m)


SECTIONS = {"S1": SectionIn("S1", 1), "S2": SectionIn("S2", 2)}


def mv(train, sec, s, e, d="UP", cat="EXPRESS"):
    return MovementIn(train, cat, sec, s, e, d)


def test_head_on_on_single_track():
    result = detect_train_conflicts(
        [mv("A", "S1", dt(9, 5), dt(9, 25), "UP"), mv("B", "S1", dt(9, 15), dt(9, 35), "DOWN")],
        SECTIONS)
    assert len(result) == 1
    c = result[0]
    assert (c.kind, c.severity, c.start, c.end) == ("HEAD_ON", "CRITICAL", dt(9, 15), dt(9, 25))
    assert c.trains == ("A", "B")
    assert "single-track" in c.explanation


def test_touching_intervals_are_not_conflicts():
    result = detect_train_conflicts(
        [mv("A", "S1", dt(9, 0), dt(9, 10), "UP"), mv("B", "S1", dt(9, 10), dt(9, 20), "DOWN")],
        SECTIONS)
    assert result == []


def test_same_direction_overlap_on_single_track():
    result = detect_train_conflicts(
        [mv("A", "S1", dt(9, 0), dt(9, 20)), mv("B", "S1", dt(9, 10), dt(9, 30))], SECTIONS)
    assert [c.kind for c in result] == ["SAME_TRACK_OVERLAP"]


def test_buffer_flags_trains_too_close():
    trains = [mv("A", "S1", dt(9, 0), dt(9, 10)), mv("B", "S1", dt(9, 12), dt(9, 20))]
    assert detect_train_conflicts(trains, SECTIONS, buffer_minutes=0) == []
    result = detect_train_conflicts(trains, SECTIONS, buffer_minutes=5)
    assert [c.kind for c in result] == ["SEPARATION_VIOLATION"]
    assert "2 minute(s)" in result[0].explanation


def test_double_track_two_trains_ok():
    result = detect_train_conflicts(
        [mv("A", "S2", dt(9, 0), dt(9, 30), "UP"), mv("B", "S2", dt(9, 0), dt(9, 30), "DOWN")],
        SECTIONS)
    assert result == []


def test_double_track_capacity_exceeded():
    result = detect_train_conflicts(
        [mv("A", "S2", dt(9, 0), dt(9, 30)), mv("B", "S2", dt(9, 0), dt(9, 30)),
         mv("C", "S2", dt(9, 0), dt(9, 30), "DOWN")], SECTIONS)
    assert len(result) == 1
    assert result[0].kind == "CAPACITY_EXCEEDED"
    assert result[0].trains == ("A", "B", "C")
    assert (result[0].start, result[0].end) == (dt(9, 0), dt(9, 30))


def test_block_overlap_detected():
    block = BlockIn("B1", "S1", dt(9, 0), dt(10, 0))
    result = detect_block_conflicts(block, [mv("A", "S1", dt(9, 30), dt(9, 50))])
    assert [c.kind for c in result] == ["TRAIN_BLOCK_OVERLAP"]
    assert (result[0].start, result[0].end) == (dt(9, 30), dt(9, 50))


def test_block_boundary_touch_ok():
    block = BlockIn("B1", "S1", dt(9, 0), dt(10, 0))
    assert detect_block_conflicts(block, [mv("A", "S1", dt(8, 40), dt(9, 0))]) == []
    assert detect_block_conflicts(block, [mv("A", "S1", dt(10, 0), dt(10, 20))]) == []


def test_block_other_section_ignored():
    block = BlockIn("B1", "S1", dt(9, 0), dt(10, 0))
    assert detect_block_conflicts(block, [mv("A", "S2", dt(9, 30), dt(9, 50))]) == []


def test_block_severity_follows_train_priority():
    block = BlockIn("B1", "S1", dt(9, 0), dt(10, 0))
    express = detect_block_conflicts(block, [mv("A", "S1", dt(9, 10), dt(9, 20), cat="EXPRESS")])
    freight = detect_block_conflicts(block, [mv("F", "S1", dt(9, 10), dt(9, 20), cat="FREIGHT")])
    assert express[0].severity == "HIGH"
    assert freight[0].severity == "MEDIUM"


def test_synthetic_corridor_has_exactly_one_conflict():
    sections = {"TSEC01": SectionIn("TSEC01", 2), "TSEC02": SectionIn("TSEC02", 2),
                "TSEC03": SectionIn("TSEC03", 1), "TSEC04": SectionIn("TSEC04", 2)}
    rows = [
        ("T0001", "EXPRESS", "TSEC01", (8, 0), (8, 10), "UP"), ("T0001", "EXPRESS", "TSEC02", (8, 10), (8, 25), "UP"),
        ("T0001", "EXPRESS", "TSEC03", (8, 25), (8, 40), "UP"), ("T0001", "EXPRESS", "TSEC04", (8, 40), (8, 50), "UP"),
        ("T0002", "PASSENGER", "TSEC01", (8, 20), (8, 40), "UP"), ("T0002", "PASSENGER", "TSEC02", (8, 40), (9, 5), "UP"),
        ("T0002", "PASSENGER", "TSEC03", (9, 5), (9, 25), "UP"), ("T0002", "PASSENGER", "TSEC04", (9, 25), (9, 40), "UP"),
        ("T0003", "FREIGHT", "TSEC04", (9, 0), (9, 15), "DOWN"), ("T0003", "FREIGHT", "TSEC03", (9, 15), (9, 35), "DOWN"),
        ("T0003", "FREIGHT", "TSEC02", (9, 35), (10, 0), "DOWN"), ("T0003", "FREIGHT", "TSEC01", (10, 0), (10, 15), "DOWN"),
    ]
    movements = [MovementIn(t, c, s, dt(*a), dt(*b), d) for t, c, s, a, b, d in rows]
    result = detect_train_conflicts(movements, sections)
    assert len(result) == 1
    assert result[0].kind == "HEAD_ON"
    assert result[0].section_code == "TSEC03"
    assert (result[0].start, result[0].end) == (dt(9, 15), dt(9, 25))


def test_same_train_not_flagged_against_itself():
    result = detect_train_conflicts(
        [mv("A", "S1", dt(9, 0), dt(9, 20)), mv("A", "S1", dt(9, 10), dt(9, 30))], SECTIONS)
    assert result == []