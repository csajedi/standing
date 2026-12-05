"""Money: whole cents in named accounts, and what one Friday moves.

Owns
  The accounts, a two-sided move, a ledger kept in memory, and settling a Friday.

Accounts
  pool           the buyer's deposit for the season
  escrow:<plot>  what is held for one plot while its ground is in doubt
  grower:<plot>  what has been paid for one plot
  returned       what went back to the buyer

One Friday, one plot, at a weekly rate r (THEORY.md, section 3)
  paid      r from pool to grower; everything in the plot's escrow to grower
  held      r from pool to the plot's escrow
  stopped   everything in the plot's escrow to returned; nothing leaves pool

Invariants
  - Every move takes from one account exactly what it adds to another, so the total of all
    accounts is the deposit, always.
  - No account goes below zero.
  - Escrow has two exits: grower and returned.
  - Every move's memo names its Friday and its plot.

A public ledger is a second implementation of `Ledger.move` (ARCHITECTURE.md, "A new place
for money to move").
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from standing.friday import Friday

POOL = "pool"
RETURNED = "returned"


def escrow(plot: str) -> str:
    """The account that holds money for one plot."""
    raise NotImplementedError


def grower(plot: str) -> str:
    """The account paid for one plot."""
    raise NotImplementedError


class Overdrawn(ValueError):
    """A move asked for more than its account holds."""


@dataclass(frozen=True)
class Move:
    src: str
    dst: str
    cents: int
    memo: str


class Ledger:
    """Accounts in memory. Starts with the whole deposit in the pool."""

    def __init__(self, deposit: int) -> None:
        raise NotImplementedError

    @property
    def moves(self) -> tuple[Move, ...]:
        """Every move made, in order."""
        raise NotImplementedError

    def balance(self, account: str) -> int:
        raise NotImplementedError

    def total(self) -> int:
        """The sum of every account. Always the deposit."""
        raise NotImplementedError

    def move(self, src: str, dst: str, cents: int, memo: str) -> Move:
        """Move whole cents. Raises Overdrawn if `src` holds less, ValueError if `cents` < 1."""
        raise NotImplementedError


def settle(ledger: Ledger, friday: Friday, plots: Mapping[str, int], rate: int) -> list[Move]:
    """Make one Friday's moves for these plots (id to square) and return them."""
    raise NotImplementedError
