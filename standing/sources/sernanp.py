"""SERNANP, Peru's park service: the park's boundary, and the clearings it reviewed in 2026.

Owns
  Reading data/park.geojson and data/park_service_2026.geojson.

The reviews file (data/README.md says where it came from)
  md_alert    the review's id
  md_conf     1 high confidence, 2 low
  md_fecrev   the day it was reviewed, in milliseconds since 1970
  md_fecimg   the day of the image it was read from, the same way
  md_sup      area in hectares
  md_causa    the cause recorded

Map into squares
  A reviewed clearing is a small polygon, by `ground.touched`.

Invariants
  - A review is known from the day it was reviewed, not from the day of its image.
  - High confidence is confirmed. Low confidence is probable.
  - One finding per square. Where several reviews touch a square, a confirmed one wins, then
    the earliest.
"""
from __future__ import annotations

import datetime as dt
from dataclasses import dataclass
from pathlib import Path

from standing.evidence import Reading
from standing.ground import Polygon

NAME = "SERNANP deforestation monitoring"


def park(path: Path) -> Polygon:
    """The park's boundary."""
    raise NotImplementedError


@dataclass(frozen=True)
class Review:
    id: str
    reviewed: dt.date
    image: dt.date
    hectares: float
    high: bool
    cause: str
    outline: list[list[float]]
    share: dict[int, float]
    """The squares it touches, each with the share of the square it covers."""


class Reviews:
    name = NAME

    records: list[Review]

    def __init__(self, path: Path) -> None:
        raise NotImplementedError

    def read(self, known_on: dt.date) -> Reading:
        raise NotImplementedError
