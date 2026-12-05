"""Money: what one Friday moves, and that nothing is ever lost or made.

Two plots at $2.50 a week. Each test says what the sources said, week by week.
"""
import datetime as dt

import pytest

from standing.evidence import Finding, Reading, Verdict
from standing.friday import Friday, Start, friday
from standing.money import POOL, RETURNED, Ledger, Overdrawn, escrow, grower, settle

A = 36764744538
B = A + 1
PLOTS = {"P1": A, "P2": B}
RATE = 250
FIRST = dt.date(2026, 9, 4)


def fridays(*weeks: dict) -> list[Friday]:
    """Consecutive Fridays. Each week is {"probable": [...], "confirmed": [...]}; both optional."""
    start = Start.of_squares([A, B])
    out: list[Friday] = []
    for i, week in enumerate(weeks):
        day = FIRST + dt.timedelta(days=7 * i)
        findings = [Finding(s, Verdict.PROBABLE, "a test", day) for s in week.get("probable", ())]
        findings += [Finding(s, Verdict.CONFIRMED, "a test", day) for s in week.get("confirmed", ())]
        out.append(friday(start, day, [Reading("a test", "made up", tuple(findings))], out[-1] if out else None))
    return out


def run(deposit: int, *weeks: dict) -> Ledger:
    ledger = Ledger(deposit)
    for f in fridays(*weeks):
        settle(ledger, f, PLOTS, RATE)
        assert ledger.total() == deposit
    return ledger


def test_the_deposit_starts_in_the_pool():
    ledger = Ledger(1000)
    assert ledger.balance(POOL) == 1000 == ledger.total()
    assert ledger.balance(grower("P1")) == 0
    assert ledger.moves == ()


def test_a_paid_plot_draws_the_rate():
    ledger = run(2 * RATE, {})
    assert ledger.balance(grower("P1")) == RATE == ledger.balance(grower("P2"))
    assert ledger.balance(POOL) == 0


def test_a_held_plot_fills_its_escrow_and_is_paid_nothing():
    ledger = run(4 * RATE, {"probable": [A]}, {"probable": [A]})
    assert ledger.balance(escrow("P1")) == 2 * RATE
    assert ledger.balance(grower("P1")) == 0
    assert ledger.balance(grower("P2")) == 2 * RATE


def test_when_doubt_lifts_everything_held_is_paid_out():
    ledger = run(6 * RATE, {"probable": [A]}, {"probable": [A]}, {})
    assert ledger.balance(escrow("P1")) == 0
    assert ledger.balance(grower("P1")) == 3 * RATE
    assert ledger.balance(RETURNED) == 0


def test_when_clearing_is_confirmed_what_was_held_goes_back():
    ledger = run(6 * RATE, {"probable": [A]}, {"probable": [A]}, {"confirmed": [A]})
    assert ledger.balance(escrow("P1")) == 0
    assert ledger.balance(grower("P1")) == 0
    assert ledger.balance(RETURNED) == 2 * RATE


def test_a_stopped_plot_draws_nothing():
    ledger = run(6 * RATE, {"confirmed": [A]}, {}, {})
    assert ledger.balance(grower("P1")) == 0 == ledger.balance(escrow("P1"))
    assert ledger.balance(POOL) == 3 * RATE  # P1's three weeks were never drawn
    assert ledger.balance(RETURNED) == 0


def test_settling_returns_that_fridays_moves():
    f1, f2 = fridays({"probable": [A]}, {})
    ledger = Ledger(4 * RATE)
    first = settle(ledger, f1, PLOTS, RATE)
    second = settle(ledger, f2, PLOTS, RATE)
    assert [(m.src, m.dst, m.cents) for m in first] == [(POOL, escrow("P1"), RATE), (POOL, grower("P2"), RATE)]
    assert sorted((m.src, m.dst, m.cents) for m in second) == sorted([
        (POOL, grower("P1"), RATE), (escrow("P1"), grower("P1"), RATE), (POOL, grower("P2"), RATE)])
    assert ledger.moves == tuple(first + second)


def test_escrow_has_only_two_exits():
    ledger = run(20 * RATE, {"probable": [A, B]}, {"probable": [A]}, {"confirmed": [A]}, {}, {"probable": [B]})
    for move in ledger.moves:
        if move.src.startswith("escrow:"):
            plot = move.src.removeprefix("escrow:")
            assert move.dst in (grower(plot), RETURNED)
        assert move.dst != POOL


def test_every_move_names_its_friday_and_its_plot():
    ledger = run(4 * RATE, {"probable": [A]}, {})
    for move in ledger.moves:
        assert move.memo.startswith(("2026-09-04 ", "2026-09-11 "))
        assert move.memo.endswith((" P1", " P2"))


def test_a_friday_the_pool_cannot_cover_moves_nothing():
    (f1,) = fridays({})
    ledger = Ledger(RATE)  # enough for one plot, not two
    with pytest.raises(Overdrawn):
        settle(ledger, f1, PLOTS, RATE)
    assert ledger.moves == ()
    assert ledger.balance(POOL) == RATE


def test_a_move_of_nothing_is_refused():
    ledger = Ledger(RATE)
    with pytest.raises(ValueError):
        ledger.move(POOL, RETURNED, 0, "nothing")
