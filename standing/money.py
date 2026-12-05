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
  - A Friday settles whole or not at all: if the pool cannot cover it, nothing moves.

A public ledger is a second implementation of `Ledger.move` (ARCHITECTURE.md, "A new place
for money to move").
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from standing.friday import Friday, Status

POOL = "pool"
RETURNED = "returned"


def escrow(plot: str) -> str:
    """The account that holds money for one plot."""
    return f"escrow:{plot}"


def grower(plot: str) -> str:
    """The account paid for one plot."""
    return f"grower:{plot}"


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
        if not isinstance(deposit, int) or deposit < 0:
            raise ValueError(f"a deposit is a whole number of cents, not {deposit!r}")
        self._balances: dict[str, int] = {POOL: deposit}
        self._moves: list[Move] = []

    @property
    def moves(self) -> tuple[Move, ...]:
        """Every move made, in order."""
        return tuple(self._moves)

    def balance(self, account: str) -> int:
        return self._balances.get(account, 0)

    def total(self) -> int:
        """The sum of every account. Always the deposit."""
        return sum(self._balances.values())

    def move(self, src: str, dst: str, cents: int, memo: str) -> Move:
        """Move whole cents. Raises Overdrawn if `src` holds less, ValueError if `cents` < 1."""
        if not isinstance(cents, int) or cents < 1:
            raise ValueError(f"a move is a whole number of cents, at least one, not {cents!r}")
        if self.balance(src) < cents:
            raise Overdrawn(f"{src} holds {self.balance(src)} cents, and {memo!r} asks for {cents}")
        self._balances[src] = self.balance(src) - cents
        self._balances[dst] = self.balance(dst) + cents
        made = Move(src, dst, cents, memo)
        self._moves.append(made)
        return made


def settle(ledger: Ledger, friday: Friday, plots: Mapping[str, int], rate: int) -> list[Move]:
    """Make one Friday's moves for these plots (id to square) and return them."""
    status = {plot: friday.status(square) for plot, square in plots.items()}
    owed = rate * sum(s is not Status.STOPPED for s in status.values())
    if ledger.balance(POOL) < owed:
        raise Overdrawn(f"the pool holds {ledger.balance(POOL)} cents, and {friday.day} needs {owed}")

    made: list[Move] = []
    for plot, now in status.items():
        held = ledger.balance(escrow(plot))
        if now is Status.PAID:
            made.append(ledger.move(POOL, grower(plot), rate, f"{friday.day} paid {plot}"))
            if held:
                made.append(ledger.move(escrow(plot), grower(plot), held, f"{friday.day} released {plot}"))
        elif now is Status.HELD:
            made.append(ledger.move(POOL, escrow(plot), rate, f"{friday.day} held {plot}"))
        elif held:
            made.append(ledger.move(escrow(plot), RETURNED, held, f"{friday.day} returned {plot}"))
    return made
