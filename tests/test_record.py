"""The record: what a watcher publishes for one Friday."""
import datetime as dt
import hashlib
import json

from standing import ground
from standing.evidence import Finding, Reading, Verdict
from standing.friday import Friday, Start, change, friday
from standing.record import record, to_bytes

A = 36764744538
B = A + 1
D1, D2 = dt.date(2026, 9, 4), dt.date(2026, 9, 11)


def two_fridays() -> tuple[Friday, Friday]:
    start = Start.of_squares([A, B])
    f1 = friday(start, D1, [Reading("a test", "made up for week one", ())])
    stopped = Finding(A, Verdict.CONFIRMED, "a test", D2)
    f2 = friday(start, D2, [Reading("a test", "made up for week two", (stopped,))], f1)
    return f1, f2


def test_a_record_names_the_day_what_was_read_and_both_grounds():
    f1, _ = two_fridays()
    r = record(f1)
    assert r["date"] == "2026-09-04"
    assert r["read"] == {"a test": "made up for week one"}
    assert r["standing"] == {"line": f1.standing_line, "squares": 2, "hectares": round(ground.hectares(2), 2)}
    assert r["undisputed"] == r["standing"]
    assert r["proof_roots"] is None


def test_the_first_friday_has_no_change():
    f1, _ = two_fridays()
    assert record(f1)["change"] is None


def test_a_later_friday_carries_its_change_by_digest_and_size():
    f1, f2 = two_fridays()
    found = change(f1, f2)
    r = record(f2, found)
    assert r["standing"]["squares"] == 1
    assert r["change"]["left_squares"] == 1
    for name, proof in (("left_proof", found.left_proof), ("within_proof", found.within_proof)):
        raw = to_bytes(dict(proof))
        assert r["change"][name] == {"sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw)}


def test_equal_records_are_equal_bytes():
    f1, _ = two_fridays()
    g1, _ = two_fridays()
    assert to_bytes(record(f1)) == to_bytes(record(g1))
    assert json.loads(to_bytes(record(f1))) == record(f1)
