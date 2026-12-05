"""SERNANP, Peru's park service: the park's boundary, and the clearings it reviewed in 2026.

Owns
  Reading data/park.geojson and data/park_service_2026.geojson.

The reviews file (data/README.md says where it came from)
  md_alert    the review's id
  md_conf     1 high confidence, 2 low
  md_fecrev   the day it was reviewed, in milliseconds since 1970
  md_fecimg   the day of the image it was read from, the same way
  md_sup      area in hectares
  md_causa    the cause recorded, as a code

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
import json
from dataclasses import dataclass
from pathlib import Path

from standing import ground
from standing.evidence import Finding, Reading, Verdict
from standing.ground import Polygon

NAME = "SERNANP deforestation monitoring"
HIGH = 1


def park(path: Path) -> Polygon:
    """The park's boundary."""
    return json.loads(Path(path).read_text())["features"][0]["geometry"]


@dataclass(frozen=True)
class Review:
    id: str
    reviewed: dt.date
    image: dt.date
    hectares: float
    high: bool
    cause: int
    outline: list[list[float]]
    share: dict[int, float]
    """The squares it touches, each with the share of the square it covers."""


def _day(milliseconds: int) -> dt.date:
    return (dt.datetime(1970, 1, 1) + dt.timedelta(milliseconds=milliseconds)).date()


class Reviews:
    name = NAME

    records: list[Review]
    """Every review in the file, earliest first."""

    def __init__(self, path: Path) -> None:
        self.records = []
        for feature in json.loads(Path(path).read_text())["features"]:
            said, shape = feature["properties"], feature["geometry"]
            self.records.append(Review(
                id=str(said["md_alert"]),
                reviewed=_day(said["md_fecrev"]),
                image=_day(said["md_fecimg"]),
                hectares=float(said["md_sup"]),
                high=said["md_conf"] == HIGH,
                cause=int(said["md_causa"]),
                outline=shape["coordinates"][0] if shape["type"] == "Polygon" else shape["coordinates"][0][0],
                share=ground.touched(shape),
            ))
        self.records.sort(key=lambda review: (review.reviewed, review.id))

    def read(self, known_on: dt.date) -> Reading:
        known = [review for review in self.records if review.reviewed <= known_on]
        chosen: dict[int, Review] = {}
        for review in known:  # earliest first, so the first of each kind to reach a square stays
            for square in review.share:
                held = chosen.get(square)
                if held is None or (review.high and not held.high):
                    chosen[square] = review
        findings = tuple(
            Finding(
                square=square,
                verdict=Verdict.CONFIRMED if review.high else Verdict.PROBABLE,
                source=NAME,
                published=review.reviewed,
                details={
                    "id": review.id,
                    "confidence": "high" if review.high else "low",
                    "hectares": review.hectares,
                    "share": review.share[square],
                    "image": review.image,
                    "cause": review.cause,
                },
            )
            for square, review in sorted(chosen.items())
        )
        return Reading(NAME, f"{len(known)} reviews dated up to {known_on}", findings)
