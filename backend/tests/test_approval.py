from app.engines.approval import check_decision


def test_approve_passed_block_is_allowed():
    assert check_decision("APPROVED", "PASSED", None).allowed


def test_reject_is_allowed_even_when_validation_failed():
    assert check_decision("REJECTED", "FAILED", None).allowed


def test_no_validation_blocks_any_decision():
    for d in ("APPROVED", "REJECTED"):
        r = check_decision(d, None, None)
        assert not r.allowed
        assert "no safety validation" in r.reason


def test_approve_requires_passed():
    for status in ("FAILED", "WARNING"):
        r = check_decision("APPROVED", status, None)
        assert not r.allowed
        assert status in r.reason


def test_same_section_overlap_is_refused():
    r = check_decision("APPROVED", "PASSED", None, same_section_overlaps=["B-OLD"], max_concurrent=5)
    assert not r.allowed
    assert "B-OLD" in r.reason


def test_concurrency_limit_is_enforced():
    r = check_decision("APPROVED", "PASSED", None, other_overlaps=["B-OTHER"], max_concurrent=1)
    assert not r.allowed
    assert "at most 1" in r.reason


def test_higher_concurrency_limit_allows_it():
    assert check_decision("APPROVED", "PASSED", None, other_overlaps=["B-OTHER"], max_concurrent=2).allowed


def test_second_decision_is_refused():
    for d in ("APPROVED", "REJECTED"):
        r = check_decision(d, "PASSED", "APPROVED")
        assert not r.allowed
        assert "already has a final decision" in r.reason


def test_rejecting_ignores_overlaps():
    r = check_decision("REJECTED", "PASSED", None, same_section_overlaps=["X"],
                       other_overlaps=["Y"], max_concurrent=1)
    assert r.allowed