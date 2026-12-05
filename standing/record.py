"""The record: what a watcher publishes for one Friday.

Owns
  The fields of the record and their order. Nothing else writes them.

Fields
  date         the Friday, as YYYY-MM-DD
  read         for each source, what was read
  standing     line, squares, hectares
  undisputed   line, squares, hectares
  change       against the previous Friday: how many squares left standing ground, and the two
               burin proofs, each by SHA-256 digest and size in bytes. Absent on the first Friday.
  proof_roots  the Poseidon roots of both sets, as decimal text. Filled in by hidden/, which is
               the only place that can compute them. None until then.

The proofs themselves are too big to publish inline (about 100 kB in a busy week), so the record
carries their digests and they travel beside it.

Invariant
  - The same Friday and the same previous Friday give the same record, byte for byte.
"""
from __future__ import annotations

from typing import Any

from standing.friday import Change, Friday


def record(friday: Friday, found: Change | None = None) -> dict[str, Any]:
    """The record for a Friday. `found` is its change against the previous Friday, if any."""
    raise NotImplementedError


def to_bytes(document: dict[str, Any]) -> bytes:
    """A record as bytes: JSON with sorted keys and no spare spaces, so equal records are equal bytes."""
    raise NotImplementedError
