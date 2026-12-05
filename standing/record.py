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

import hashlib
import json
from collections.abc import Mapping
from typing import Any

import burin

from standing import ground
from standing.friday import Change, Friday


def record(friday: Friday, found: Change | None = None) -> dict[str, Any]:
    """The record for a Friday. `found` is its change against the previous Friday, if any."""
    return {
        "date": friday.day.isoformat(),
        "read": dict(friday.read),
        "standing": _piece(friday.standing),
        "undisputed": _piece(friday.undisputed),
        "change": None if found is None else {
            "left_squares": found.left.leaf_count(),
            "left_proof": _by_digest(found.left_proof),
            "within_proof": _by_digest(found.within_proof),
        },
        "proof_roots": None,
    }


def to_bytes(document: Mapping[str, Any]) -> bytes:
    """A record as bytes: JSON with sorted keys and no spare spaces, so equal records are equal bytes."""
    return json.dumps(document, sort_keys=True, separators=(",", ":")).encode()


def _piece(held: burin.Tree) -> dict[str, Any]:
    count = held.leaf_count()
    return {"line": ground.line(held), "squares": count, "hectares": round(ground.hectares(count), 2)}


def _by_digest(proof: Mapping[str, Any]) -> dict[str, Any]:
    raw = to_bytes(dict(proof))
    return {"sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw)}
