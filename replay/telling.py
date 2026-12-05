"""The telling: everything the replay says that the system itself does not need.

Owns
  Reasons as sentences, the comparison with two simpler rules, the park-wide tallies, and the
  layers the map draws. The core keeps evidence; this turns it into words and figures.

Wording rules (THEORY.md, section 7)
  - An alert that goes away is "no longer listed". The source does not say why, so neither do we.
  - A stop says the ground changed. It never says who changed it.
  - Dates read "25 May", with the year only where it is not 2026.
"""
from __future__ import annotations

import datetime as dt
from collections.abc import Mapping, Sequence

import numpy as np

from standing import ground
from standing.evidence import Finding
from standing.friday import Friday, Start, Status
from standing.sources import glad, sernanp
from standing.sources.glad import GladDaily
from standing.sources.sernanp import Reviews

MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December")
CAUSES = {1: "agriculture"}
"""The park service's cause codes that appear in the 2026 reviews. Every one of them is 1."""


def day_month(day: dt.date) -> str:
    """A date as people say it: "25 May"."""
    said = f"{day.day} {MONTHS[day.month - 1]}"
    return said if day.year == glad.YEAR else f"{said} {day.year}"


def dollars(cents: int) -> str:
    """Cents as "$2.50"."""
    return f"${cents // 100}.{cents % 100:02d}"


def pixel_counts(alerts: GladDaily, square: int, day: dt.date) -> tuple[int, int]:
    """How many probable and confirmed alert pixels the map known on `day` shows in a square."""
    conf = alerts.conf[alerts.map_on(day)][alerts.square == square]
    return int((conf == glad.PROBABLE).sum()), int((conf == glad.CONFIRMED).sum())


def went_quiet(alerts: GladDaily, square: int, day: dt.date) -> dt.date:
    """The date of the first map, in the run of maps up to `day`, that shows no alert in a square."""
    flagged = (alerts.conf[: alerts.map_on(day) + 1][:, alerts.square == square] > 0).any(axis=1)
    index = len(flagged) - 1
    while index > 0 and not flagged[index - 1]:
        index -= 1
    return alerts.days[index]


def _from(findings: Sequence[Finding], source: str) -> Finding | None:
    return next((finding for finding in findings if finding.source == source), None)


def _plural(count: int, word: str) -> str:
    return f"{count} {word}" if count == 1 else f"{count} {word}s"


def reason(today: Friday, previous: Friday | None, square: int, moved: Mapping[str, int], alerts: GladDaily) -> str:
    """Why this square is paid, held or stopped this Friday, citing who said so, when and how much.

    `moved` is what this Friday did for the plot, in cents: paid, released, returned, and held (the
    balance held for it afterwards).
    """
    status = today.status(square)
    before = previous.status(square) if previous is not None else None
    if status is Status.PAID:
        if not moved["released"]:
            return "No alert on this ground."
        quiet = day_month(went_quiet(alerts, square, today.day))
        return f"The alert was no longer listed from {quiet}. It was never confirmed. {dollars(moved['released'])} held is paid out."

    findings = today.reasons(square)
    by_satellite, by_park = _from(findings, glad.NAME), _from(findings, sernanp.NAME)
    if status is Status.HELD:
        if by_satellite is not None:
            seen = (f"{_plural(by_satellite.details['probable_px'], 'probable alert pixel')}, from a satellite image of "
                    f"{day_month(by_satellite.details['image'])}.")
        elif by_park is not None:
            seen = f"A low-confidence park service review ({by_park.details['id']}, {day_month(by_park.published)})."
        else:  # a source this telling has no words for yet
            seen = f"{findings[0].source} lists a probable clearing here, as of {day_month(findings[0].published)}."
        return f"{seen} Nobody has confirmed it. {dollars(moved['held'])} held so far."

    confirmed_on = by_satellite.details["first_confirmed"] if by_satellite is not None else findings[0].published
    if before is Status.STOPPED:
        return f"Clearing confirmed on {day_month(confirmed_on)}. No payment."
    if by_satellite is not None:
        said = (f"The University of Maryland confirmed the alert on {day_month(confirmed_on)} "
                f"({_plural(by_satellite.details['confirmed_px'], 'pixel')}).")
    elif by_park is None:
        said = f"{findings[0].source} confirmed a clearing here on {day_month(confirmed_on)}."
    else:
        d = by_park.details
        cause = CAUSES.get(d["cause"], f"cause code {d['cause']}")
        said = (f"The park service reviewed a clearing here on {day_month(confirmed_on)}: {d['id']}, {d['hectares']:.2f} ha, "
                f"recorded as {cause}, covering {d['share']:.0%} of this plot.")
        if previous is not None and _from(previous.reasons(square), glad.NAME) is not None:
            said += " The satellite alert was still unconfirmed."
    back = f" {dollars(moved['returned'])} held goes back to the buyer." if moved["returned"] else ""
    return f"{said} Payment stopped.{back}"


def simpler_rules(statuses: Mapping[str, Sequence[Status]], rate: int) -> dict[str, int]:
    """What two simpler rules would have cost on the same plots, in cents.

    stop_at_first_alert_withholds         a plot once held is never paid again, so a plot whose
                                          alert goes away loses every week from the first hold
    pay_until_confirmed_pays_for_cleared  held weeks are paid, including for ground that ends
                                          up stopped
    """
    withheld = paid_for_cleared = 0
    for sequence in statuses.values():
        sequence = list(sequence)
        if sequence[-1] is Status.PAID and Status.HELD in sequence:
            withheld += rate * (len(sequence) - sequence.index(Status.HELD))
        if sequence[-1] is Status.STOPPED:
            paid_for_cleared += rate * sequence.count(Status.HELD)
    return {"stop_at_first_alert_withholds": withheld, "pay_until_confirmed_pays_for_cleared": paid_for_cleared}


def park_wide(alerts: GladDaily, reviews: Reviews) -> dict[str, float]:
    """What became of every alert pixel first seen as probable, across the whole park."""
    conf = alerts.conf
    each = np.arange(conf.shape[1])
    first_seen = np.argmax(conf > 0, axis=0)
    began_probable = conf[first_seen, each] == glad.PROBABLE
    at_end = conf[-1]
    # Days from first sight to confirmation, for pixels first seen after the first map.
    waits = [(alerts.days[int(np.argmax(conf[:, pixel] == glad.CONFIRMED))] - alerts.days[int(first_seen[pixel])]).days
             for pixel in np.nonzero((first_seen > 0) & (at_end == glad.CONFIRMED))[0]]
    return {
        "probable_seen": int(began_probable.sum()),
        "confirmed": int((began_probable & (at_end == glad.CONFIRMED)).sum()),
        "no_longer_listed": int((began_probable & (at_end == 0)).sum()),
        "open": int((began_probable & (at_end == glad.PROBABLE)).sum()),
        "median_days_to_confirm": float(np.median(waits)) if waits else None,
        "reviews": len(reviews.records),
    }


def _rounded(ring: Sequence[Sequence[float]]) -> list[list[float]]:
    return [[round(float(x), 6), round(float(y), 6)] for x, y in ring]


def layers(start: Start, park_outline: Sequence[Sequence[float]], alerts: GladDaily, reviews: Reviews,
           fridays: Sequence[Friday]) -> dict:
    """What the map draws: the park, the ground lost before the start, each alert pixel's state on
    each Friday, and the outlines of the reviewed clearings."""
    return {
        "park": _rounded(park_outline[::4]),
        "lost": [_rounded(ring[:4]) for ring in ground.patches(start.lost)],
        "pixels": {
            "lon": np.round(alerts.lon, 6).tolist(),
            "lat": np.round(alerts.lat, 6).tolist(),
            "size_deg": 0.00025,
            # One character per pixel per Friday: 0 not flagged, 2 probable, 3 confirmed.
            "by_friday": ["".join(map(str, alerts.conf[alerts.map_on(f.day)])) for f in fridays],
        },
        "reviews": [{"id": r.id, "reviewed": r.reviewed.isoformat(), "hectares": round(r.hectares, 2), "high": r.high,
                     "outline": _rounded(r.outline)} for r in reviews.records],
    }
