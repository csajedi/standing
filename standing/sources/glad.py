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
  - A confirmed finding says which map first confirmed it, looking only at maps published by
    the day asked.
"""
from __future__ import annotations

import bisect
import datetime as dt
from pathlib import Path

import numpy as np

from standing import ground
from standing.evidence import Finding, Reading, Verdict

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
        with np.load(path) as held:
            self.days = [dt.date.fromisoformat(str(day)) for day in held["days"]]
            self.lon, self.lat = held["lon"], held["lat"]
            self.conf, self.doy = held["conf"], held["doy"]
        if self.days != sorted(self.days):
            raise ValueError(f"the maps in {path} are not in date order")
        self.square = ground.at(self.lon, self.lat)

    def map_on(self, known_on: dt.date) -> int:
        """The index of the latest map dated on or before `known_on`. LookupError if none."""
        index = bisect.bisect_right(self.days, known_on) - 1
        if index < 0:
            raise LookupError(f"no map on or before {known_on}; the first is dated {self.days[0]}")
        return index

    def image_day(self, day_of_year: int) -> dt.date:
        """The date of an image from its day of the year."""
        return dt.date(YEAR - 1, 12, 31) + dt.timedelta(days=int(day_of_year))

    def read(self, known_on: dt.date) -> Reading:
        index = self.map_on(known_on)
        published = self.days[index]
        conf, doy = self.conf[index], self.doy[index]
        flagged = np.nonzero(conf)[0]
        findings = []
        for square in np.unique(self.square[flagged]):
            pixels = flagged[self.square[flagged] == square]
            confirmed = int((conf[pixels] == CONFIRMED).sum())
            first_confirmed = None
            if confirmed:
                # The first map, among those published by now, that confirmed any pixel here.
                ever = (self.conf[: index + 1][:, self.square == square] == CONFIRMED).any(axis=1)
                first_confirmed = self.days[int(np.argmax(ever))]
            findings.append(Finding(
                square=int(square),
                verdict=Verdict.CONFIRMED if confirmed else Verdict.PROBABLE,
                source=NAME,
                published=published,
                details={
                    "probable_px": int((conf[pixels] == PROBABLE).sum()),
                    "confirmed_px": confirmed,
                    "image": self.image_day(doy[pixels].min()),
                    "first_confirmed": first_confirmed,
                },
            ))
        return Reading(NAME, f"map of {published}", tuple(findings))
