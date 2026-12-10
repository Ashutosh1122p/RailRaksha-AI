"""Conflict detection engine. Pure Python: no database, no web framework."""
from dataclasses import dataclass
from datetime import datetime, timedelta
from itertools import combinations

PRIORITY = {"EXPRESS": 1, "MAIL": 1, "PASSENGER": 2, "FREIGHT": 3}
DEFAULT_PRIORITY = 3


@dataclass(frozen=True)
class MovementIn:
    train_number: str
    category: str | None
    section_code: str
    entry: datetime
    exit: datetime
    direction: str | None = None


@dataclass(frozen=True)
class SectionIn:
    section_code: str
    track_count: int


@dataclass(frozen=True)
class BlockIn:
    block_code: str
    section_code: str
    start: datetime
    end: datetime


@dataclass(frozen=True)
class Conflict:
    kind: str
    severity: str
    section_code: str
    start: datetime
    end: datetime
    trains: tuple[str, ...]
    explanation: str


def conflict_window(a_start, a_end, b_start, b_end, buffer_minutes=0):
    """None if no conflict, else (start, end, overlapped).

    Touching intervals (one ends exactly when the other starts) do not conflict.
    If they do not overlap but are closer than the buffer, overlapped is False
    and (start, end) is the too-short gap.
    """
    gap = timedelta(minutes=buffer_minutes)
    if not (b_start < a_end + gap and a_start < b_end + gap):
        return None
    start, end = max(a_start, b_start), min(a_end, b_end)
    if start < end:
        return start, end, True
    return min(a_end, b_end), max(a_start, b_start), False


def _t(dt: datetime) -> str:
    return dt.strftime("%H:%M")


def _mins(a: datetime, b: datetime) -> int:
    return int((b - a).total_seconds() // 60)


def _priority(category):
    return PRIORITY.get((category or "").upper(), DEFAULT_PRIORITY)


def _severity(movements) -> str:
    return "HIGH" if min(_priority(m.category) for m in movements) <= 2 else "MEDIUM"


def _single_track(code, items, buffer_minutes):
    out = []
    for a, b in combinations(items, 2):
        if a.train_number == b.train_number:
            continue
        window = conflict_window(a.entry, a.exit, b.entry, b.exit, buffer_minutes)
        if window is None:
            continue
        start, end, overlapped = window
        opposite = bool(a.direction and b.direction and a.direction != b.direction)

        if overlapped and opposite:
            kind, severity = "HEAD_ON", "CRITICAL"
            text = (f"{a.train_number} ({a.direction}) and {b.train_number} ({b.direction}) "
                    f"are scheduled on single-track section {code} in opposite directions "
                    f"between {_t(start)} and {_t(end)}. They cannot pass each other here.")
        elif overlapped:
            kind, severity = "SAME_TRACK_OVERLAP", _severity((a, b))
            text = (f"{a.train_number} and {b.train_number} both occupy single-track "
                    f"section {code} between {_t(start)} and {_t(end)}.")
        else:
            kind, severity = "SEPARATION_VIOLATION", _severity((a, b))
            text = (f"{a.train_number} and {b.train_number} are only {_mins(start, end)} "
                    f"minute(s) apart on section {code}; the required separation is "
                    f"{buffer_minutes} minute(s).")
        out.append(Conflict(kind, severity, code, start, end,
                            (a.train_number, b.train_number), text))
    return out


def _multi_track(code, items, tracks, gap):
    events = []
    for m in items:
        events.append((m.entry, 1, m))
        events.append((m.exit + gap, -1, m))
    events.sort(key=lambda e: (e[0], e[1]))  # exits before entries at the same time

    out, active, start, involved, cats = [], [], None, set(), []
    for t, delta, m in events:
        if delta == 1:
            active.append(m)
            if len(active) > tracks:
                if start is None:
                    start = t
                involved.update(x.train_number for x in active)
                cats = list(active)
        else:
            active.remove(m)
            if start is not None and len(active) <= tracks:
                trains = tuple(sorted(involved))
                out.append(Conflict(
                    "CAPACITY_EXCEEDED", _severity(cats), code, start, t, trains,
                    f"{len(trains)} trains ({', '.join(trains)}) are on section {code} "
                    f"between {_t(start)} and {_t(t)}, but it has only {tracks} tracks."))
                start, involved, cats = None, set(), []
    return out


def detect_train_conflicts(movements, sections, buffer_minutes=0):
    """sections: dict[section_code, SectionIn]. Unknown sections are treated as single track (safe side)."""
    gap = timedelta(minutes=buffer_minutes)
    by_section: dict[str, list[MovementIn]] = {}
    for m in movements:
        by_section.setdefault(m.section_code, []).append(m)

    found = []
    for code, items in by_section.items():
        tracks = sections[code].track_count if code in sections else 1
        items = sorted(items, key=lambda m: (m.entry, m.train_number))
        if tracks <= 1:
            found += _single_track(code, items, buffer_minutes)
        else:
            found += _multi_track(code, items, tracks, gap)
    return sorted(found, key=lambda c: (c.start, c.section_code, c.kind))


def detect_block_conflicts(block: BlockIn, movements, buffer_minutes=0):
    """Whole section is treated as blocked (conservative)."""
    found = []
    for m in movements:
        if m.section_code != block.section_code:
            continue
        window = conflict_window(block.start, block.end, m.entry, m.exit, buffer_minutes)
        if window is None:
            continue
        start, end, overlapped = window
        if overlapped:
            kind = "TRAIN_BLOCK_OVERLAP"
            text = (f"Block {block.block_code} on {block.section_code} "
                    f"({_t(block.start)} to {_t(block.end)}) overlaps train {m.train_number} "
                    f"({_t(m.entry)} to {_t(m.exit)}) between {_t(start)} and {_t(end)}.")
        else:
            kind = "SEPARATION_VIOLATION"
            text = (f"Train {m.train_number} on {block.section_code} is only "
                    f"{_mins(start, end)} minute(s) from block {block.block_code}; "
                    f"the required separation is {buffer_minutes} minute(s).")
        found.append(Conflict(kind, _severity((m,)), block.section_code, start, end,
                              (m.train_number,), text))
    return sorted(found, key=lambda c: (c.start, c.trains))