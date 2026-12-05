"""A Friday: the ground still standing, and the ground nobody disputes.

Owns
  The start, the Friday function, the status of a square, and the proof of a change.

The chain (THEORY.md, section 3)
  park  >=  start  >=  standing(t)  >=  undisputed(t)

  start          park - lost                                  fixed for good
  cleared(t)     cleared(t-1) | confirmed, known on t, in start          only grows
  doubt(t)       probable, known on t, in start, less cleared(t)
  standing(t)    start - cleared(t)                                      never grows
  undisputed(t)  standing(t) - doubt(t)

Status is two membership tests
  paid      in undisputed
  held      in standing, not in undisputed
  stopped   not in standing

Invariants
  - Evidence about one square never changes the state of another.
  - A confirmation that a source later takes back changes nothing.
  - With no new evidence, both lines are last Friday's, byte for byte.
  - A Friday is never built from a finding published after its day.
  - Fridays go forward in time.
"""
from __future__ import annotations

import datetime as dt
import enum
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any

import burin

from standing.evidence import Finding, Reading
from standing.ground import Polygon


class Status(enum.Enum):
    PAID = "paid"
    HELD = "held"
    STOPPED = "stopped"


@dataclass(frozen=True)
class Start:
    """The ground at the start of the season: the park, less what was already lost."""

    park: burin.Tree
    lost: frozenset[int]
    """Squares of the park lost before the start."""
    ground: burin.Tree

    @staticmethod
    def of(park: Polygon, lost: Iterable[int]) -> Start:
        """From the park's boundary and the squares lost before the start."""
        raise NotImplementedError

    @staticmethod
    def of_squares(park: Iterable[int], lost: Iterable[int] = ()) -> Start:
        """From a list of the park's squares. For small examples and tests."""
        raise NotImplementedError


@dataclass(frozen=True)
class Friday:
    """What is known on one Friday, and the two pieces of ground that follow from it."""

    day: dt.date
    read: Mapping[str, str]
    """For each source, what was read."""
    cleared: frozenset[int]
    doubt: frozenset[int]
    standing: burin.Tree
    undisputed: burin.Tree
    findings: Mapping[int, tuple[Finding, ...]]
    """The findings behind each square that is cleared or in doubt."""

    @property
    def standing_line(self) -> str:
        raise NotImplementedError

    @property
    def undisputed_line(self) -> str:
        raise NotImplementedError

    def status(self, square: int) -> Status:
        """Paid, held or stopped, by two membership tests."""
        raise NotImplementedError

    def reasons(self, square: int) -> tuple[Finding, ...]:
        """The findings that hold or stop this square. Empty for a paid square."""
        raise NotImplementedError


def friday(start: Start, day: dt.date, readings: Sequence[Reading], previous: Friday | None = None) -> Friday:
    """This Friday, from the start, what each source says today, and last Friday.

    Raises ValueError if `day` is not after `previous.day`, or if any finding is published
    after `day`.
    """
    raise NotImplementedError


@dataclass(frozen=True)
class Change:
    """What left standing ground between two Fridays, with proof."""

    left: burin.Tree
    left_proof: Mapping[str, Any]
    """burin's proof that `left` is last Friday's standing ground less this Friday's."""
    within_proof: Mapping[str, Any]
    """burin's proof that this Friday's standing ground lies within last Friday's."""


def change(previous: Friday, current: Friday) -> Change:
    """The squares that left standing ground, and the two proofs."""
    raise NotImplementedError


def check_change(previous_line: str, current_line: str, found: Change) -> bool:
    """Whether the proofs hold for these two lines. Needs neither Friday's ground."""
    raise NotImplementedError
