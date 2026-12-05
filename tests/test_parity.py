"""The second draft reproduces the first: fourteen real Fridays, bit for bit.

The first draft's results are in tests/golden/first_draft.json. ARCHITECTURE.md, "Parity plan",
says what must match and what may change.
"""
import hashlib
import json
from pathlib import Path

import pytest

from standing.sources import glad

OUT = Path(__file__).parent.parent / "out"


@pytest.fixture(scope="module")
def result() -> dict:
    from replay import run

    return run.run()


def test_the_park_and_the_start_match(result, golden):
    assert result["park"]["squares"] == golden["park"]["squares"]
    assert result["park"]["line"] == golden["park"]["line"]
    assert result["lost"]["squares"] == golden["lost_squares"]


def test_fourteen_fridays_read_the_same_maps_and_give_the_same_lines(result, golden):
    assert [f["date"] for f in result["fridays"]] == [f["date"] for f in golden["fridays"]]
    for got, want in zip(result["fridays"], golden["fridays"]):
        assert got["read"][glad.NAME] == f"map of {want['map_read']}", want["date"]
        for which in ("standing", "undisputed"):
            assert got[which]["line"] == want[which]["line"], (want["date"], which)
            assert got[which]["squares"] == want[which]["squares"], (want["date"], which)
        left = got["change"]["left_squares"] if got["change"] else None
        assert left == want["left_standing"], want["date"]


def test_every_plot_has_the_same_status_every_friday(result, golden):
    assert {p["id"]: p["square"] for p in result["plots"]} == golden["plots"]
    for got, want in zip(result["fridays"], golden["fridays"]):
        assert {p["id"]: p["status"] for p in got["plots"]} == want["statuses"], want["date"]


def test_every_cent_matches(result, golden):
    assert result["rate_cents"] == golden["rate"] and result["deposit_cents"] == golden["deposit"]
    for got, want in zip(result["fridays"], golden["fridays"]):
        for figure in ("paid_out", "held_total", "returned"):
            assert got[figure] == want[figure], (want["date"], figure)
    assert result["totals"] == golden["totals"]
    assert sum(result["totals"].values()) == golden["deposit"]


def test_the_simpler_rules_cost_the_same(result, golden):
    assert result["simpler_rules"] == golden["simpler_rules"]


def test_the_park_wide_tallies_match(result, golden):
    assert result["park_wide"] == golden["park_wide"]


def test_the_hidden_claims_match(golden):
    """Needs out/claims.json, which replay/claims.mjs takes about a quarter of an hour to make."""
    if not (OUT / "claims.json").exists():
        pytest.skip("run replay/claims.mjs first")
    claims = json.loads((OUT / "claims.json").read_text())
    if claims["inputs"] != hashlib.sha256((OUT / "fridays.json").read_bytes()).hexdigest():
        pytest.skip("out/claims.json was made for another run of the replay")
    assert (claims["made"], claims["reused"]) == (golden["claims"]["made"], golden["claims"]["reused"])
    for got, want in zip(claims["fridays"], golden["fridays"]):
        assert got["date"] == want["date"]
        assert got["proof_roots"] == {which: want[which]["proof_root"] for which in ("standing", "undisputed")}, want["date"]
        assert {c["id"]: {"against": c["against"], "reused": c["reused"]} for c in got["plots"]} == want["claims"], want["date"]
