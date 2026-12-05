"""A Friday: the chain of ground, the three statuses, and the proof of a change.

A start of three squares, A, B and C, with a fourth already lost and a fifth outside the park.
"""
import datetime as dt

import pytest

from standing import ground
from standing.evidence import Finding, Reading, Verdict
from standing.friday import Start, Status, change, check_change, friday

A = 36764744538
B, C, LOST, OUTSIDE = A + 1, A + 2, A + 3, A + 4
D1, D2, D3 = dt.date(2026, 9, 4), dt.date(2026, 9, 11), dt.date(2026, 9, 18)
PAID, HELD, STOPPED = Status.PAID, Status.HELD, Status.STOPPED


def said(day: dt.date, probable=(), confirmed=(), source: str = "a test") -> Reading:
    findings = [Finding(s, Verdict.PROBABLE, source, day) for s in probable]
    findings += [Finding(s, Verdict.CONFIRMED, source, day) for s in confirmed]
    return Reading(source, f"made up for {day}", tuple(findings))


def squares(tree) -> set[int]:
    return set(tree.leaves())


@pytest.fixture
def start() -> Start:
    return Start.of_squares([A, B, C, LOST], lost=[LOST])


def test_the_start_is_the_park_less_what_was_lost(start):
    assert squares(start.park) == {A, B, C, LOST}
    assert start.lost == {LOST}
    assert squares(start.ground) == {A, B, C}


def test_with_no_evidence_all_of_the_start_is_undisputed(start):
    f = friday(start, D1, [said(D1)])
    assert squares(f.standing) == {A, B, C} == squares(f.undisputed)
    assert f.standing_line == ground.line([A, B, C]) == f.undisputed_line
    assert f.status(A) is PAID


def test_a_probable_finding_holds_its_square_and_no_other(start):
    f = friday(start, D1, [said(D1, probable=[A])])
    assert (f.status(A), f.status(B), f.status(C)) == (HELD, PAID, PAID)
    assert squares(f.standing) == {A, B, C}
    assert squares(f.undisputed) == {B, C}


def test_a_confirmed_finding_stops_its_square_and_no_other(start):
    f = friday(start, D1, [said(D1, confirmed=[B])])
    assert (f.status(A), f.status(B), f.status(C)) == (PAID, STOPPED, PAID)
    assert squares(f.standing) == {A, C} == squares(f.undisputed)


def test_confirmed_by_one_source_beats_probable_from_another(start):
    f = friday(start, D1, [said(D1, probable=[A], source="one"), said(D1, confirmed=[A], source="two")])
    assert f.status(A) is STOPPED
    assert A in f.cleared and A not in f.doubt


def test_every_square_of_the_start_is_in_exactly_one_state(start):
    f = friday(start, D1, [said(D1, probable=[A, B], confirmed=[B])])
    for square in (A, B, C):
        assert sum([square in squares(f.undisputed), square in f.doubt, square in f.cleared]) == 1
    assert (f.status(A), f.status(B), f.status(C)) == (HELD, STOPPED, PAID)


def test_evidence_outside_the_start_changes_nothing(start):
    f = friday(start, D1, [said(D1, probable=[OUTSIDE], confirmed=[LOST, OUTSIDE])])
    assert not f.cleared and not f.doubt
    assert f.standing_line == ground.line([A, B, C]) == f.undisputed_line


def test_standing_ground_does_not_grow_when_a_confirmation_is_taken_back(start):
    f1 = friday(start, D1, [said(D1, confirmed=[A])])
    f2 = friday(start, D2, [said(D2)], f1)
    assert f2.status(A) is STOPPED
    assert f2.standing_line == f1.standing_line


def test_doubt_lifts_when_the_finding_is_no_longer_listed(start):
    f1 = friday(start, D1, [said(D1, probable=[A])])
    f2 = friday(start, D2, [said(D2)], f1)
    assert f2.status(A) is PAID
    assert f2.undisputed_line == ground.line([A, B, C])
    assert f2.standing_line == f1.standing_line


def test_no_new_evidence_gives_the_same_two_lines(start):
    same = [said(D1, probable=[A], confirmed=[B])]
    f1 = friday(start, D1, same)
    f2 = friday(start, D2, same, f1)
    assert (f2.standing_line, f2.undisputed_line) == (f1.standing_line, f1.undisputed_line)


def test_stopped_is_final(start):
    f1 = friday(start, D1, [said(D1, confirmed=[A])])
    f2 = friday(start, D2, [said(D2, probable=[A])], f1)
    f3 = friday(start, D3, [said(D3)], f2)
    assert [f.status(A) for f in (f1, f2, f3)] == [STOPPED, STOPPED, STOPPED]
    assert A not in f2.doubt


def test_the_reasons_for_a_held_or_stopped_square_are_kept(start):
    f = friday(start, D1, [said(D1, probable=[A], source="one"), said(D1, confirmed=[B], source="two")])
    assert [r.source for r in f.reasons(A)] == ["one"]
    assert [r.verdict for r in f.reasons(B)] == [Verdict.CONFIRMED]
    assert f.reasons(C) == ()


def test_a_stopped_square_keeps_the_finding_that_stopped_it(start):
    f1 = friday(start, D1, [said(D1, confirmed=[A])])
    f2 = friday(start, D2, [said(D2)], f1)
    assert [(r.verdict, r.published) for r in f2.reasons(A)] == [(Verdict.CONFIRMED, D1)]


def test_what_each_source_read_is_kept(start):
    f = friday(start, D1, [said(D1, source="one"), said(D1, source="two")])
    assert f.read == {"one": f"made up for {D1}", "two": f"made up for {D1}"}


def test_a_finding_from_the_future_is_refused(start):
    with pytest.raises(ValueError):
        friday(start, D1, [said(D2, probable=[A])])


def test_fridays_go_forward(start):
    f2 = friday(start, D2, [said(D2)])
    with pytest.raises(ValueError):
        friday(start, D1, [said(D1)], f2)
    with pytest.raises(ValueError):
        friday(start, D2, [said(D2)], f2)


def test_a_change_can_be_checked_from_the_two_lines_alone(start):
    f1 = friday(start, D1, [said(D1)])
    f2 = friday(start, D2, [said(D2, confirmed=[A])], f1)
    found = change(f1, f2)
    assert squares(found.left) == {A}
    assert check_change(f1.standing_line, f2.standing_line, found)


def test_a_change_does_not_check_against_other_lines(start):
    f1 = friday(start, D1, [said(D1)])
    f2 = friday(start, D2, [said(D2, confirmed=[A])], f1)
    found = change(f1, f2)
    assert not check_change(f1.standing_line, f1.standing_line, found)
    assert not check_change(f2.standing_line, f2.standing_line, found)
    assert not check_change(ground.line([A]), f2.standing_line, found)
    assert not check_change(f2.standing_line, f1.standing_line, found)


def test_a_quiet_week_is_an_empty_change_that_still_checks(start):
    f1 = friday(start, D1, [said(D1, probable=[A])])
    f2 = friday(start, D2, [said(D2)], f1)
    found = change(f1, f2)
    assert squares(found.left) == set()
    assert check_change(f1.standing_line, f2.standing_line, found)
