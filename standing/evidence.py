"""Evidence: what a source said about a square, and when it said it.

Owns
  A finding, the two verdicts, a reading, and the contract every source must meet.

Encodings
  verdict     "probable" or "confirmed". Nothing else.
  published   the day the source said it: the date of a daily map, or of a record's review
  details     whatever the source counted, kept so a reason can be given later

The contract of a source (ARCHITECTURE.md, "A new source of evidence")
  1. It answers as published on or before the day asked, and never uses anything later.
  2. It is public, and records the address it reads.
  3. It says which map takes it into squares.
  4. It gives only the two verdicts.
  5. Every finding says who, when, and how much they saw.
  6. It says what it read, in a few words, for the record.

Invariants
  - A reading holds at most one finding per square.
  - No finding in a reading for day D is published after D.
"""
from __future__ import annotations

import datetime as dt
import enum
from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any, Protocol


class Verdict(enum.Enum):
    PROBABLE = "probable"
    CONFIRMED = "confirmed"


@dataclass(frozen=True)
class Finding:
    """One source's word on one square."""

    square: int
    verdict: Verdict
    source: str
    published: dt.date
    details: Mapping[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class Reading:
    """Everything one source said, as known on one day."""

    source: str
    what: str
    """What was read, for the record: "map of 2026-09-02"."""
    findings: tuple[Finding, ...]


class Source(Protocol):
    name: str

    def read(self, known_on: dt.date) -> Reading:
        """What this source had said as published on or before `known_on`."""
        ...
