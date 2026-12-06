# Standing

Pays growers each week for forest that can still be shown to be standing, on evidence anyone
can recompute, without publishing which plot is whose.

Built during ETHGlobal Agentic Markets, 3 to 10 December 2026, on
[burin](https://pypi.org/project/burin-core/), a library that turns any piece of the Earth into
equal-area squares and one checkable line.

## The story this extends

This is not our story. It is Conservation International's published account of the Alto Mayo
Protected Forest in Peru, and we add one step to it.

- Since the 1970s families have migrated into the forest and cleared it for small coffee farms.
  Nearly 1,500 families live inside it.
- In 2011 Conservation International and Peru's park service, SERNANP, began offering
  agreements: a family stops clearing forest and gets training, seeds, fertiliser and access to
  buyers of specialty coffee. About 1,211 agreements have been signed, roughly four families
  in five.
- In December 2014, 71 of those families met to form a co-op, COOPBAM. It has almost 400
  members and has exported more than 1,500 tonnes of coffee. On 1 February 2025 five tonnes
  left the port of Paita for Nagoya.
- Conservation International reports deforestation there down 59 percent as of 2020.

Sources: [the account](https://www.conservation.org/blog/a-peruvian-forest-was-vanishing-coffee-and-a-communitys-trust-saved-it),
[the co-op](https://peru.conservation.org/en/iniciativas/coopbam),
[the shipment to Japan](https://peru.conservation.org/en/news/alto-mayo-protected-forest-coffee-makes-its-way-to-the-japanese-market).

None of those pages says how anyone checks, week to week, that a promise not to clear was kept.
Clearing has not stopped: the public forest-loss map shows 822 hectares lost inside the park
from 2021 to 2025, and the park service reviewed 336 clearings there in 2026.

## The step we add

The same promise, checked every Friday against public satellite alerts and paid by the plot.

- A plot with no alert on it is **paid**.
- A plot under an alert nobody has confirmed has its payment **held**, because in this forest
  many alerts are never confirmed.
- A plot with a confirmed clearing is **stopped**, and what was held goes back to the buyer.
- The ground still standing is published each Friday as one line that anyone can recompute.
- A grower can collect without saying which plot is theirs.

The forest, the alerts and the park service's reviews are real public data. This is an
independent project built on them.

## How this repository was made

- **There was a first draft.** From 3 to 5 December we built this as a run of prototypes in a
  folder that was never under version control. On the evening of 5 December we set it down and
  started again here.
- **This is the second draft.** It is written fresh, in four passes: theory, architecture, a
  skeleton with failing tests, then code. The first draft is read while writing and nothing of
  ours is copied from it. Two things do come across: the public data it fetched, and its
  results, which are the fixed values this draft has to reproduce.
- **What the first draft taught us** is in [notes/first-draft.md](notes/first-draft.md).
- **How AI was used.** Cameron Sajedi set the idea (paying growers for forest still standing, on
  real Alto Mayo data), chose and cut the scope, turned down two earlier directions, and wrote
  burin, the library underneath. The documents and code here were written with Claude Code,
  Anthropic's coding agent, under that direction. The commit history shows the work at the
  times it was done.

## Live on Hedera's test network

The watcher is an AI agent with one decision to make each Friday, and it makes it on Hedera.

- **The situation.** The buyer's pool is in HBAR. Growers are paid in a token of their choosing.
  What is owed today has to be converted. What is held may go to the grower later, or back to
  the buyer, and converting it now wastes two fees and a price risk if it goes back.
- **The decision.** The watcher reads the Friday's ground, gets a live quote from SaucerSwap,
  and asks a language model how much of the pool to convert now, with a reason for each held
  plot drawn from what became of past alerts in this forest.
- **The limits.** Code, not the model, holds the answer to limits: a cap on the amount, a cap on
  slippage, a ceiling on price impact, never more than is owed plus held, and a stop switch.
  Anything the limits changed is logged.
- **The action.** It swaps that much HBAR on SaucerSwap V2.
- **The trail.** The record (burin's two lines for that Friday), the decision with its brief and
  reasons, and the swap are each written to a Hedera Consensus Service topic.

| | |
|---|---|
| The watcher's account | [0.0.11764196](https://hashscan.io/testnet/account/0.0.11764196) |
| Its log | [topic 0.0.11764591](https://hashscan.io/testnet/topic/0.0.11764591) |
| First record | [transaction](https://hashscan.io/testnet/transaction/0.0.11764196@1796571224.735526556) |
| First decision | [transaction](https://hashscan.io/testnet/transaction/0.0.11764196@1796571250.252644836) |
| First swap, 5 HBAR on SaucerSwap | [transaction](https://hashscan.io/testnet/transaction/0.0.11764196@1796571249.159157700) |

### A season of decisions

The watcher has run all fourteen Fridays on Hedera: 14 records, 14 decisions and
14 swaps, 34 HBAR in all, in 63 messages on its log.

- **It leaves held money alone.** For eleven Fridays it converted only what was owed, because
  two alerts in three here end up confirmed and that money goes back to the buyer.
- **Until the evidence changes.** On 20 November one plot had been held for twelve Fridays, far
  longer than an alert takes to confirm. The model converted that plot's money early and left
  the newer hold alone. Its reason, from the log: "Held 12 Fridays (84 days), about five times the 17-day median to confirm, so confirmation is now unlikely and the 3000 cents most likely goes to the grower, at only 1 bps impact today."
- **It was right.** Two Fridays later that alert was gone and the grower was paid.

| Friday | Owed, converted | Held | The model's call on held money | Swap |
|---|---|---|---|---|
| 2026-09-04 | $22.50 | 1 plot | left all $2.50 in HBAR | [2.25 HBAR](https://hashscan.io/testnet/transaction/0.0.11764196@1796571288.868570532) |
| 2026-09-11 | $17.50 | 3 plots | left all $10.00 in HBAR | [1.75 HBAR](https://hashscan.io/testnet/transaction/0.0.11764196@1796571312.760929065) |
| 2026-09-18 | $17.50 | 3 plots | left all $17.50 in HBAR | [1.75 HBAR](https://hashscan.io/testnet/transaction/0.0.11764196@1796571342.124191991) |
| 2026-09-25 | $17.50 | 3 plots | left all $25.00 in HBAR | [1.75 HBAR](https://hashscan.io/testnet/transaction/0.0.11764196@1796571380.438842522) |
| 2026-10-02 | $17.50 | 2 plots | left all $22.50 in HBAR | [1.75 HBAR](https://hashscan.io/testnet/transaction/0.0.11764196@1796571412.883121784) |
| 2026-10-09 | $17.50 | 2 plots | left all $27.50 in HBAR | [1.75 HBAR](https://hashscan.io/testnet/transaction/0.0.11764196@1796571473.123776591) |
| 2026-10-16 | $17.50 | 2 plots | left all $32.50 in HBAR | [1.75 HBAR](https://hashscan.io/testnet/transaction/0.0.11764196@1796571497.589176379) |
| 2026-10-23 | $17.50 | 2 plots | left all $37.50 in HBAR | [1.75 HBAR](https://hashscan.io/testnet/transaction/0.0.11764196@1796571528.620383142) |
| 2026-10-30 | $17.50 | 2 plots | left all $42.50 in HBAR | [1.75 HBAR](https://hashscan.io/testnet/transaction/0.0.11764196@1796571559.219260975) |
| 2026-11-06 | $17.50 | 1 plot | left all $25.00 in HBAR | [1.75 HBAR](https://hashscan.io/testnet/transaction/0.0.11764196@1796571602.675872313) |
| 2026-11-13 | $17.50 | 1 plot | left all $27.50 in HBAR | [1.75 HBAR](https://hashscan.io/testnet/transaction/0.0.11764196@1796571627.390037936) |
| 2026-11-20 | $15.00 | 2 plots | converted 1 of 2 held amounts | [4.5 HBAR](https://hashscan.io/testnet/transaction/0.0.11764196@1796571690.034859327) |
| 2026-11-27 | $15.00 | 2 plots | converted 1 of 2 held amounts | [4.75 HBAR](https://hashscan.io/testnet/transaction/0.0.11764196@1796571727.938675293) |
| 2026-12-04 | $50.00 | 1 plot | left all $7.50 in HBAR | [5 HBAR](https://hashscan.io/testnet/transaction/0.0.11764196@1796571249.159157700) |

```
node watcher/friday.mjs --dry        # a live quote and a real decision, nothing sent
node watcher/friday.mjs              # the latest Friday, for real
node watcher/friday.mjs 2026-10-02   # any Friday of the replay
```

It needs `npm install` in `watcher/`, a test account in `.env` (see the top of
`watcher/hedera.mjs`), and the Claude command line signed in, which is how the model is asked.

## Status

| Part | State |
|---|---|
| Theory and architecture | Written: [THEORY.md](THEORY.md), [ARCHITECTURE.md](ARCHITECTURE.md) |
| The core: ground, evidence, a Friday, money, the record | Written and tested |
| The three sources of evidence | Written and tested against the real files |
| The replay of fourteen Fridays | Runs, and matches the first draft to the cent |
| The hidden claim | Written and tested: the circuit, its tree, making and checking a claim |
| The grower's claims for the fourteen Fridays | Made and checked: 101, with 24 reused, as in the first draft |
| The page | Written. Open `out/index.html` after building it |
| The watcher on Hedera: its record, its decision and its swap, each on a public log | Runs on the test network |

## Running it

```
uv run pytest                  # 62 tests, including that this draft matches the first
uv run python -m replay.run    # fourteen Fridays, written to out/
uv run python -m replay.build  # the page, written to out/index.html
```

The hidden claims need a compiler and a setup file that are not in this repository;
`hidden/setup.sh` says where to get them.

```
cd hidden && npm install && ./setup.sh && npm test   # the circuit and its tests
node replay/claims.mjs                               # the fourteen Fridays' claims, about 13 minutes
```

## Next

- Pay each grower's own account, straight from a checked claim.
- Publish each Friday's record under an ENS name the watcher controls.
- Let the watcher buy a second look at ground in doubt, and settle it sooner.
