# Standing (working title)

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

Nobody named above takes part in this or has endorsed it. The forest, the alerts and the park
service's reviews are real public data. The plots, the rate and the payments are ours.

## How this repository was made

- **There was a first draft.** From 3 to 5 December we built this as a run of prototypes in a
  folder that was never under version control. On the evening of 5 December we set it down and
  started again here.
- **This is the second draft.** It is written fresh, in four passes: theory, architecture, a
  skeleton with failing tests, then code. The first draft is read while writing and nothing of
  ours is copied from it. Two things do come across: the public data it fetched, and its
  results, which are the fixed values this draft has to reproduce.
- **What the first draft taught us** is in [notes/first-draft.md](notes/first-draft.md).
- **AI wrote most of it.** The documents and code are written with Claude Code, Anthropic's
  coding agent, directed by Cameron Sajedi. The commit history shows the work at the times it
  was done.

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
| Publishing under a name, paying on a ledger, the watcher's decision | Not started, and not yet specified |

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

## What is still owed

- A fetcher for the public data, tested by producing the files in `data/`.
- The three live parts, each of which needs a section in THEORY.md before it gets code:
  publishing the record under a name, paying on a public ledger, and the watcher's decision to
  pay for a second look.
- A licence for this repository, and a check of each data publisher's terms.
- A name. "Standing" is a working title.
