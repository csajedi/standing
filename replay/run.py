"""Fourteen real Fridays through the core, over ten plots of ours.

    uv run python -m replay.run

Reads data/ (see data/README.md) and replay/plots.json. Writes two files into out/:

out/replay.json, for the page and the parity test
  rate_cents, deposit_cents, level, square_hectares, burin
  maps          first, last, count              the alert maps held
  park          squares, hectares, line
  lost          squares, hectares, pixels, pixel_hectares
  plots         id, square (its text name), role, lon, lat, outline
  regions       name, km2, outline            what a hidden claim gives away
  fridays[]     date
                read          for each source, what was read
                standing      line, squares, hectares
                undisputed    line, squares, hectares
                proof_roots   None here; replay/claims.mjs supplies them
                doubt_squares, cleared_squares
                change        left_squares, left_hectares, left_proof, within_proof (digest and
                              size), entered_doubt, confirmed_from_doubt, doubt_lifted.
                              None on the first Friday.
                plots[]       id, status, paid, released, returned, held (so far),
                              probable_px, confirmed_px, why
                events[]      plot, what, text     only the weeks a plot's status changed
                paid, held, stopped             how many plots
                paid_out, held_total, returned  cents
  totals        paid, returned, held, not_drawn       they sum to the deposit
  simpler_rules what two simpler rules would have cost
  park_wide     what happened to doubt across the whole park
  map           what the page draws

out/fridays.json, for the hidden claims
  depth, plots (id and square, as numbers in text), and for each Friday its date, the squares of
  both grounds in burin's compact form, and each plot's status.
"""
from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

import burin

from replay import telling
from standing import ground
from standing.friday import Friday, Start, Status, change, check_change, friday
from standing.money import POOL, RETURNED, Ledger, escrow, grower, settle
from standing.record import record
from standing.sources import glad, hansen, sernanp

ROOT = Path(__file__).parent.parent
DATA, OUT = ROOT / "data", ROOT / "out"


def _replay() -> tuple[dict, dict]:
    cast = json.loads((Path(__file__).parent / "plots.json").read_text())
    rate = cast["rate_cents"]
    plots = {plot["id"]: ground.number(plot["square"]) for plot in cast["plots"]}
    first, last = dt.date.fromisoformat(cast["first_friday"]), dt.date.fromisoformat(cast["last_friday"])
    days = [first + dt.timedelta(days=7 * week) for week in range((last - first).days // 7 + 1)]

    alerts = glad.GladDaily(DATA / "gladl_daily.npz")
    reviews = sernanp.Reviews(DATA / "park_service_2026.geojson")
    park = sernanp.park(DATA / "park.geojson")
    start = Start.of(park, hansen.lost(DATA / "hansen_loss.npz"))
    for plot, square in plots.items():
        if not start.ground.covers(square):
            raise ValueError(f"{plot} is not on the starting ground")

    deposit = rate * len(plots) * len(days)
    ledger = Ledger(deposit)
    seen: list[Friday] = []
    rows: list[dict] = []
    history: dict[str, list[Status]] = {plot: [] for plot in plots}

    for day in days:
        previous = seen[-1] if seen else None
        today = friday(start, day, [alerts.read(day), reviews.read(day)], previous)
        found = change(previous, today) if previous is not None else None
        if found is not None and not check_change(previous.standing_line, today.standing_line, found):
            raise AssertionError(f"{day}: the change does not check against the two lines")
        moves = settle(ledger, today, plots, rate)
        if ledger.total() != deposit:
            raise AssertionError(f"{day}: the accounts sum to {ledger.total()}, not the deposit of {deposit}")

        row = record(today, found)
        row["doubt_squares"], row["cleared_squares"] = len(today.doubt), len(today.cleared)
        if found is not None:
            row["change"] |= {
                "left_hectares": round(ground.hectares(found.left.leaf_count()), 2),
                "entered_doubt": len(today.doubt - previous.doubt - previous.cleared),
                "confirmed_from_doubt": len(previous.doubt & today.cleared),
                "doubt_lifted": len(previous.doubt - today.doubt - today.cleared),
            }

        row["plots"], row["events"] = [], []
        for plot, square in plots.items():
            status = today.status(square)
            before = history[plot][-1] if history[plot] else None
            moved = {
                "paid": sum(m.cents for m in moves if (m.src, m.dst) == (POOL, grower(plot))),
                "released": sum(m.cents for m in moves if (m.src, m.dst) == (escrow(plot), grower(plot))),
                "returned": sum(m.cents for m in moves if (m.src, m.dst) == (escrow(plot), RETURNED)),
                "held": ledger.balance(escrow(plot)),
            }
            probable_px, confirmed_px = telling.pixel_counts(alerts, square, day)
            why = telling.reason(today, previous, square, moved, alerts)
            row["plots"].append({"id": plot, "status": status.value, **moved,
                                 "probable_px": probable_px, "confirmed_px": confirmed_px, "why": why})
            if moved["released"]:
                row["events"].append({"plot": plot, "what": "released", "text": why})
            elif status is not before and status is not Status.PAID:
                row["events"].append({"plot": plot, "what": status.value, "text": why})
            history[plot].append(status)

        for status in Status:
            row[status.value] = sum(p["status"] == status.value for p in row["plots"])
        row["paid_out"] = sum(p["paid"] + p["released"] for p in row["plots"])
        row["held_total"] = sum(ledger.balance(escrow(plot)) for plot in plots)
        row["returned"] = sum(p["returned"] for p in row["plots"])
        rows.append(row)
        seen.append(today)

    role = {plot["id"]: plot["role"] for plot in cast["plots"]}
    plot_rows = []
    for plot, square in plots.items():
        lon, lat = ground.centre(square)
        plot_rows.append({"id": plot, "square": ground.name(square), "role": role[plot], "lon": lon, "lat": lat,
                          "outline": ground.outline(square)})
    regions = [{"name": ground.name(r), "km2": round(ground.REGION_KM2, 1), "outline": ground.outline(r)}
               for r in sorted({ground.region(square) for square in plots.values()})]

    lost_path = DATA / "hansen_loss.npz"
    result = {
        "about": cast["about"],
        "rate_cents": rate, "deposit_cents": deposit,
        "level": ground.LEVEL, "square_hectares": round(ground.SQUARE_HA, 4), "burin": burin.__version__,
        "maps": {"first": alerts.days[0].isoformat(), "last": alerts.days[-1].isoformat(), "count": len(alerts.days)},
        "park": _piece(start.park),
        "lost": {"squares": len(start.lost), "hectares": round(ground.hectares(len(start.lost)), 1),
                 "pixels": hansen.lost_pixels(lost_path), "pixel_hectares": round(hansen.lost_hectares(lost_path), 1)},
        "start": _piece(start.ground),
        "plots": plot_rows, "regions": regions, "fridays": rows,
        "totals": {
            "paid": sum(ledger.balance(grower(plot)) for plot in plots),
            "returned": ledger.balance(RETURNED),
            "held": sum(ledger.balance(escrow(plot)) for plot in plots),
            "not_drawn": ledger.balance(POOL),
        },
        "simpler_rules": telling.simpler_rules(history, rate),
        "park_wide": telling.park_wide(alerts, reviews),
        "map": telling.layers(start, park["coordinates"][0], alerts, reviews, seen),
    }
    for_claims = {
        "depth": ground.LEVEL,
        "plots": [{"id": plot, "square": str(square)} for plot, square in plots.items()],
        "fridays": [{"date": f.day.isoformat(),
                     "standing": [str(cell) for cell in f.standing.cells()],
                     "undisputed": [str(cell) for cell in f.undisputed.cells()],
                     "statuses": {plot: f.status(square).value for plot, square in plots.items()}} for f in seen],
    }
    return result, for_claims


def _piece(held: burin.Tree) -> dict:
    count = held.leaf_count()
    return {"squares": count, "hectares": round(ground.hectares(count), 1), "line": ground.line(held)}


def run() -> dict:
    """Run the replay and return what goes into out/replay.json."""
    return _replay()[0]


def main() -> None:
    """Run the replay, write both files, and print a line per Friday."""
    result, for_claims = _replay()
    OUT.mkdir(exist_ok=True)
    (OUT / "replay.json").write_text(json.dumps(result, separators=(",", ":")))
    (OUT / "fridays.json").write_text(json.dumps(for_claims, separators=(",", ":")))

    print(f"park {result['park']['squares']:,} squares; lost before the start {result['lost']['squares']:,}; "
          f"start {result['start']['squares']:,}")
    for plot in result["plots"]:
        marks = " ".join(next(p["status"][0] for p in f["plots"] if p["id"] == plot["id"]) for f in result["fridays"])
        print(f"  {plot['id']} {plot['square']}  {marks}  {plot['role']}")
    for f in result["fridays"]:
        left = f["change"]["left_squares"] if f["change"] else "-"
        print(f"{f['date']}  standing {f['standing']['squares']:,}  undisputed {f['undisputed']['squares']:,}  left {left}  "
              f"paid {f['paid']} held {f['held']} stopped {f['stopped']}  out {telling.dollars(f['paid_out'])}")
        for event in f["events"]:
            print(f"    {event['plot']} {event['what']}: {event['text']}")
    print("totals", {name: telling.dollars(cents) for name, cents in result["totals"].items()})
    print("simpler rules", {name: telling.dollars(cents) for name, cents in result["simpler_rules"].items()})
    print("park-wide", result["park_wide"])


if __name__ == "__main__":
    main()
