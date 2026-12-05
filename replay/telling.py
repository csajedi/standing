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

from standing.friday import Friday, Start, Status
from standing.sources.glad import GladDaily
from standing.sources.sernanp import Reviews


def day_month(day: dt.date) -> str:
    """A date as people say it: "25 May"."""
    raise NotImplementedError


def dollars(cents: int) -> str:
    """Cents as "$2.50"."""
    raise NotImplementedError


def reason(friday: Friday, square: int, held_cents: int) -> str:
    """Why this square is held or stopped this Friday, citing who said so, when and how much."""
    raise NotImplementedError


def simpler_rules(statuses: Mapping[str, Sequence[Status]], rate: int) -> dict[str, int]:
    """What two simpler rules would have cost on the same plots, in cents.

    stop_at_first_alert_withholds         a plot once held is never paid again, so a plot whose
                                          alert goes away loses every week from the first hold
    pay_until_confirmed_pays_for_cleared  held weeks are paid, including for ground that ends
                                          up stopped
    """
    raise NotImplementedError


def park_wide(alerts: GladDaily, reviews: Reviews) -> dict[str, float]:
    """What became of every alert pixel first seen as probable, across the whole park."""
    raise NotImplementedError


def layers(start: Start, park_outline: Sequence[Sequence[float]], alerts: GladDaily, reviews: Reviews,
           fridays: Sequence[Friday]) -> dict:
    """What the map draws: the park, the ground lost before the start, each alert pixel's state on
    each Friday, and the outlines of the reviewed clearings."""
    raise NotImplementedError
