"""Squares and ground.

Owns
  The grid level, a square's two names, its region, its area, and the three maps that take the
  world into squares. This is the only module that asks burin about geometry.

Encodings
  square, as a number   (9 + b) * 9**LEVEL + d    b in 0..5, d in 0..9**LEVEL - 1
  square, as text       the letter of b (N O P Q R S), then LEVEL digits 0..8       one to one
  region                the square's level-5 ancestor: its number with five digits dropped
  line                  "burin:ogc-rhealpix:space:10:" + 64 hex, a SHA-256 tree root (burin SPEC 4)
  position              longitude then latitude, degrees, WGS84

Invariants
  - Ground is a set. Order and repeats never change its line or its area.
  - Area is exact: the count times SQUARE_HA.
  - Every map into squares is a function. The same input gives the same squares.

Why level 10 (THEORY.md, section 5)
  level   area      squares in the park   alert pixels per square
  9       21.9 ha   8,300                 286
  10      2.44 ha   74,576                32     <- chosen
  11      0.27 ha   671,000               3.5
  12      0.03 ha   6,040,000             0.4
"""
from __future__ import annotations

from collections.abc import Iterable, Mapping

import burin
import numpy as np

LEVEL = 10
REGION_LEVEL = 5
SQUARE_HA: float = burin.cell_area_m2(LEVEL) / 1e4
REGION_KM2: float = burin.cell_area_m2(REGION_LEVEL) / 1e6

Polygon = Mapping[str, object]
"""A GeoJSON Polygon or MultiPolygon geometry, longitude then latitude."""


def name(square: int) -> str:
    """The text name of a square or of a region: 36764744538 is "O4805315303"."""
    raise NotImplementedError


def number(text: str) -> int:
    """The number of a square from its text name. The inverse of `name`."""
    raise NotImplementedError


def region(square: int) -> int:
    """The level-5 cell a square lies in, as a number. `name` gives its six characters."""
    raise NotImplementedError


def centre(square: int) -> tuple[float, float]:
    """The longitude and latitude of a square's centre."""
    raise NotImplementedError


def outline(square: int) -> list[list[float]]:
    """A closed ring around a square or a region, for drawing. Not for deciding anything."""
    raise NotImplementedError


def at(lon: Iterable[float], lat: Iterable[float]) -> np.ndarray:
    """Points to squares: for each point, the square that contains it."""
    raise NotImplementedError


def inside(polygon: Polygon) -> frozenset[int]:
    """A large polygon to ground: the squares whose centre lies strictly inside it."""
    raise NotImplementedError


def touched(polygon: Polygon) -> dict[int, float]:
    """A small polygon to the squares it touches, each with the share of the square it covers.

    A square is touched if it holds a level-12 cell centre that lies inside the polygon, or a
    corner of the polygon's outer ring. The share counts those centres out of 81, so a square
    that holds only a corner has a share of zero and is still touched.
    """
    raise NotImplementedError


def tree(squares: Iterable[int]) -> burin.Tree:
    """Ground as burin holds it. Order and repeats do not matter."""
    raise NotImplementedError


def line(ground: burin.Tree | Iterable[int]) -> str:
    """The line of some ground: burin's fingerprint of the set, as text."""
    raise NotImplementedError


def hectares(count: int) -> float:
    """The area of `count` squares."""
    raise NotImplementedError
