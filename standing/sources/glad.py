"""UMD's GLAD Landsat alerts, as published on each day.

Owns
  Reading data/gladl_daily.npz, and turning one day's map into findings.

The file (data/README.md says where it came from)
  days      the dates of the maps found, as YYYY-MM-DD
  lon, lat  the centre of every pixel inside the park that was ever flagged
  conf      [day, pixel]  0 not flagged that day, 2 probable, 3 confirmed
  doy       [day, pixel]  the day of 2026 of the image that raised the alert
  pixel_ha  the area of each pixel, about 0.077 ha

Map into squares
  A pixel's centre, by `ground.at`. About 32 pixels fit in a square.

Invariants
  - A reading for day D uses the latest map dated on or before D. Never a later one.
  - One finding per square: confirmed if any of its pixels is, with both counts kept.
"""
from __future__ import annotations

import datetime as dt
from pathlib import Path

import numpy as np

from standing.evidence import Reading

NAME = "UMD GLAD Landsat alerts"
PROBABLE, CONFIRMED = 2, 3
YEAR = 2026


class GladDaily:
    name = NAME

    days: list[dt.date]
    """The dates of the maps held, in order."""
    lon: np.ndarray
    lat: np.ndarray
    conf: np.ndarray
    doy: np.ndarray
    square: np.ndarray
    """The square each pixel falls in."""

    def __init__(self, path: Path) -> None:
        raise NotImplementedError

    def map_on(self, known_on: dt.date) -> int:
        """The index of the latest map dated on or before `known_on`. LookupError if none."""
        raise NotImplementedError

    def read(self, known_on: dt.date) -> Reading:
        raise NotImplementedError
