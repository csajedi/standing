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

from standing import ground
from standing.evidence import Finding, Reading, Verdict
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
        return Start.of_squares(ground.inside(park), lost)

    @staticmethod
    def of_squares(park: Iterable[int], lost: Iterable[int] = ()) -> Start:
        """From a list of the park's squares. For small examples and tests."""
        all_of_it = frozenset(int(square) for square in park)
        gone = frozenset(int(square) for square in lost) & all_of_it
        whole = ground.tree(all_of_it)
        return Start(whole, gone, whole.difference(ground.tree(gone)))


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
        return ground.line(self.standing)

    @property
    def undisputed_line(self) -> str:
        return ground.line(self.undisputed)

    def status(self, square: int) -> Status:
        """Paid, held or stopped, by two membership tests."""
        if self.undisputed.covers(square):
            return Status.PAID
        return Status.HELD if self.standing.covers(square) else Status.STOPPED

    def reasons(self, square: int) -> tuple[Finding, ...]:
        """The findings that hold or stop this square. Empty for a paid square."""
        return self.findings.get(square, ())


def friday(start: Start, day: dt.date, readings: Sequence[Reading], previous: Friday | None = None) -> Friday:
    """This Friday, from the start, what each source says today, and last Friday.

    Raises ValueError if `day` is not after `previous.day`, or if any finding is published
    after `day`.
    """
    if previous is not None and day <= previous.day:
        raise ValueError(f"{day} is not after the previous Friday, {previous.day}")

    confirmed: dict[int, list[Finding]] = {}
    probable: dict[int, list[Finding]] = {}
    for reading in readings:
        for finding in reading.findings:
            if finding.published > day:
                raise ValueError(f"{reading.source} gave a finding published {finding.published}, after {day}")
            if not start.ground.covers(finding.square):
                continue  # outside the park, or lost before the start
            said = confirmed if finding.verdict is Verdict.CONFIRMED else probable
            said.setdefault(finding.square, []).append(finding)

    already = previous.cleared if previous is not None else frozenset()
    cleared = already | confirmed.keys()
    doubt = frozenset(probable) - cleared
    standing = start.ground.difference(ground.tree(cleared))
    undisputed = standing.difference(ground.tree(doubt))

    # A cleared square keeps the findings that first stopped it, whatever its source says later.
    findings: dict[int, tuple[Finding, ...]] = {}
    for square in cleared:
        findings[square] = previous.findings[square] if square in already else tuple(confirmed[square])
    for square in doubt:
        findings[square] = tuple(probable[square])

    return Friday(day, {reading.source: reading.what for reading in readings}, cleared, doubt, standing, undisputed, findings)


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
    within = current.standing.prove_relation(previous.standing, "within")
    if within is None:
        raise ValueError(f"standing ground on {current.day} is not within that of {previous.day}")
    return Change(
        left=previous.standing.difference(current.standing),
        left_proof=previous.standing.prove(current.standing, "difference"),
        within_proof=within.to_json(),
    )


def check_change(previous_line: str, current_line: str, found: Change) -> bool:
    """Whether the proofs hold for these two lines. Needs neither Friday's ground."""
    try:
        before, after = burin.Fingerprint.parse(previous_line), burin.Fingerprint.parse(current_line)
        proof = found.left_proof
        return (
            proof.get("op") == "difference"
            and proof.get("root_a") == before.root_hex
            and proof.get("root_b") == after.root_hex
            and proof.get("root_c") == found.left.root_hex
            and burin.verify_setop(dict(proof))
            and after.check_relation("within", before, dict(found.within_proof))
        )
    except (burin.InvalidProof, ValueError):
        return False
