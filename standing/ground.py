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

from collections import Counter
from collections.abc import Iterable, Mapping

import burin
import numpy as np

LEVEL = 10
REGION_LEVEL = 5
SQUARE_HA: float = burin.cell_area_m2(LEVEL) / 1e4
REGION_KM2: float = burin.cell_area_m2(REGION_LEVEL) / 1e6

FINE_LEVEL = LEVEL + 2
"""Small polygons are measured on cells two levels finer: 81 to a square, about 17 m across."""
FINE_PER_SQUARE = 9 ** (FINE_LEVEL - LEVEL)

Polygon = Mapping[str, object]
"""A GeoJSON Polygon or MultiPolygon geometry, longitude then latitude."""


def name(square: int) -> str:
    """The text name of a square or of a region: 36764744538 is "O4805315303"."""
    return burin.cid_to_suid(int(square))


def number(text: str) -> int:
    """The number of a square from its text name. The inverse of `name`."""
    return int(burin.suid_to_cid(text))


def region(square: int) -> int:
    """The level-5 cell a square lies in, as a number. `name` gives its six characters."""
    return int(square) // 9 ** (LEVEL - REGION_LEVEL)


def centre(square: int) -> tuple[float, float]:
    """The longitude and latitude of a square's centre."""
    lon, lat = burin.cells_to_lonlat(np.array([int(square)], np.uint64))
    return float(lon[0]), float(lat[0])


def outline(square: int) -> list[list[float]]:
    """A closed ring around a square or a region, for drawing. Not for deciding anything."""
    return burin.cells_geojson([int(square)], n=1)["features"][0]["geometry"]["coordinates"][0]


def patches(ground: burin.Tree | Iterable[int]) -> list[list[list[float]]]:
    """Closed rings that cover some ground, for drawing. Nine sibling squares come back as one
    ring around their parent, so a large clearing is a few rings and not hundreds."""
    held = ground if isinstance(ground, burin.Tree) else tree(ground)
    return [feature["geometry"]["coordinates"][0] for feature in held.geojson(1)["features"]]


def at(lon: Iterable[float], lat: Iterable[float]) -> np.ndarray:
    """Points to squares: for each point, the square that contains it."""
    return burin.cells_from_lonlat(np.asarray(lon, float), np.asarray(lat, float), level=LEVEL)


def inside(polygon: Polygon) -> frozenset[int]:
    """A large polygon to ground: the squares whose centre lies strictly inside it."""
    return frozenset(int(square) for square in burin.Tree.from_geojson(polygon, LEVEL).leaves())


def touched(polygon: Polygon) -> dict[int, float]:
    """A small polygon to the squares it touches, each with the share of the square it covers.

    A square is touched if it holds a level-12 cell centre that lies inside the polygon, or a
    corner of the polygon's outer ring. The share counts those centres out of 81, so a square
    that holds only a corner has a share of zero and is still touched.
    """
    centres = Counter(int(fine) // FINE_PER_SQUARE for fine in burin.Tree.from_geojson(polygon, FINE_LEVEL).leaves())
    share = {square: count / FINE_PER_SQUARE for square, count in centres.items()}
    parts = polygon["coordinates"] if polygon["type"] == "MultiPolygon" else [polygon["coordinates"]]
    for part in parts:
        outer = np.asarray(part[0], float)
        for square in at(outer[:, 0], outer[:, 1]):
            share.setdefault(int(square), 0.0)
    return share


def tree(squares: Iterable[int]) -> burin.Tree:
    """Ground as burin holds it. Order and repeats do not matter."""
    return burin.Tree.from_cells(sorted({int(square) for square in squares}), LEVEL)


def line(ground: burin.Tree | Iterable[int]) -> str:
    """The line of some ground: burin's fingerprint of the set, as text."""
    held = ground if isinstance(ground, burin.Tree) else tree(ground)
    return str(held.fingerprint)


def hectares(count: int) -> float:
    """The area of `count` squares."""
    return count * SQUARE_HA
