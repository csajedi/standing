"""Hansen global forest change: the ground already lost before the season starts.

Owns
  Reading data/hansen_loss.npz.

The file (data/README.md says where it came from)
  lon, lat  the centre of every pixel inside the park lost in 2021 to 2025
  year      the year of loss
  pixel_ha  the area of each pixel

Map into squares
  A pixel's centre, by `ground.at`. One loss pixel anywhere in a square removes the square
  from the start, which is cautious on purpose: 822 ha of pixels remove 5,703 ha of squares.
"""
from __future__ import annotations

from pathlib import Path


def lost(path: Path) -> frozenset[int]:
    """The squares that hold a loss pixel."""
    raise NotImplementedError


def lost_hectares(path: Path) -> float:
    """The area of the loss pixels themselves."""
    raise NotImplementedError
