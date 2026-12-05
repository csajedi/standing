"""Fourteen real Fridays through the core, over ten plots of ours.

    uv run python replay/run.py

Reads data/ (see data/README.md) and replay/plots.json. Writes two files into out/:

out/replay.json, for the page and the parity test
  rate_cents, deposit_cents
  park          squares, hectares, line
  lost          squares, hectares, pixels, pixel_hectares
  plots         id, square (its text name), role, lon, lat, outline
  regions       name, km2, outline            what a hidden claim gives away
  fridays[]     date
                read          for each source, what was read
                standing      line, squares, hectares
                undisputed    line, squares, hectares
                doubt_squares, cleared_squares
                change        left_squares, left_hectares, left_proof, within_proof (digest and
                              size), entered_doubt, confirmed_from_doubt, doubt_lifted.
                              None on the first Friday.
                plots[]       id, status, paid, released, returned, held (so far),
                              probable_px, confirmed_px, why
                events[]      plot, what, text     only the weeks a plot's status changed
                paid, held, stopped             how many plots
                paid_out, held_total, returned  cents
  totals        paid, returned, held, not_drawn       they sum to the deposit
  simpler_rules what two simpler rules would have cost
  park_wide     what happened to doubt across the whole park
  map           what the page draws

out/fridays.json, for the hidden claims
  depth, plots (id and square, as numbers in text), and for each Friday its date, the squares of
  both grounds in burin's compact form, and each plot's status.
"""
from __future__ import annotations


def run() -> dict:
    """Run the replay and return what goes into out/replay.json."""
    raise NotImplementedError


def main() -> None:
    """Run the replay, write both files, and print a line per Friday."""
    raise NotImplementedError


if __name__ == "__main__":
    main()
