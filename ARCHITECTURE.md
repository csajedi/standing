# Architecture

Pass 2 of 4. Where each piece of THEORY.md lives, what depends on what, and what the first
draft had that this one does not.

## Module map

### The core: `standing/` (Python)

| Module | Owns | Theory |
|---|---|---|
| `ground.py` | Squares and ground: the level, the area, the two names of a square, its region, and the three maps into squares. The only module that calls burin for geometry. | 3, squares and maps |
| `evidence.py` | A finding, the two verdicts, and the contract a source must meet. | 3, evidence |
| `friday.py` | The Friday function: start, last Friday and this Friday's findings in; standing and undisputed ground out. The status of a square. The proof of a change. | 3, a Friday; 4 |
| `money.py` | Accounts in whole cents, two-sided moves, and settling one Friday for a list of plots. | 3, plots and money |
| `record.py` | What a watcher publishes for a Friday: lines, counts, what was read, and the change proofs by digest. | 3, the record |
| `sources/glad.py` | UMD's daily alert maps, as a source. | 3, sources |
| `sources/sernanp.py` | The park boundary, and the park service's reviews as a source. | 3, sources |
| `sources/hansen.py` | The squares lost in 2021 to 2025. | 3, start |

### The hidden claim: `hidden/` (circom and JavaScript)

| File | Owns | Theory |
|---|---|---|
| `tree.mjs` | The proof root of some ground, and a square's path in it. | 3, proof root |
| `claim.circom` | The statement a claim proves. | 3, the hidden claim |
| `claim.mjs` | Making one claim and checking one claim. | 3, the hidden claim |
| `setup.sh` | Compiling the circuit and its one-time setup, from a pinned setup file. | 7, the claim |

### The telling: `replay/`

Everything that exists to show the system, not to be it.

| File | Owns |
|---|---|
| `plots.json` | The ten plots, ours, and a sentence on how they were chosen. |
| `run.py` | Fourteen real Fridays through the core. Writes the results. |
| `telling.py` | Reasons as sentences, the two simpler rules, park-wide tallies, and what the map draws. |
| `claims.mjs` | The grower's claims for those fourteen Fridays. |
| `page.html`, `build.py` | The page, and putting the results into it. |

### The edge, to come

Not in this pass. Each attaches at a contract listed under "Extension points".

| Part | What it will do |
|---|---|
| `publish/` | Put each Friday's record under a name the watcher controls. |
| `settle/` | Make a Friday's moves on a public ledger. |
| `watcher/` | Run one Friday for real, and decide whether to pay for a second look. |

## Dependency direction

```
ground  <-  evidence  <-  friday  <-  money
                             ^    <-  record
                             |
sources (ground, evidence)   |
                             |
replay  ---------------------+---->  everything in standing/
hidden  reads only the files replay writes; it shares no code with standing/
```

- `ground` and `evidence` know nothing of time, money or files.
- `friday` knows nothing of money, files or any particular source.
- `money` knows a plot's status and nothing about why.
- Files and the network are touched only in `sources/`, `replay/`, `hidden/` and the edge.
- There are no cycles.

## Extension points

Each is added by writing something new that meets a contract, not by editing the core.

### A new source of evidence

`findings(known_on) -> findings`. It must:

1. answer as published on or before `known_on`, and never use anything later;
2. be public, with the address it reads recorded, so anyone can read the same thing;
3. say which of the three maps takes it into squares;
4. give only the two verdicts, probable and confirmed;
5. attach to every finding who said it, when, and how much they saw;
6. say what it read, in a few words, for the record.

A second look that the watcher pays for is a source like any other. It adds two things known
before buying: a price and a delay.

### A new place for money to move

`move(from, to, cents, memo)`. It must:

1. move whole cents and refuse to overdraw;
2. take from one account exactly what it adds to another;
3. carry a memo that names the Friday the move belongs to.

The core settles against an in-memory ledger. A public ledger is a second implementation.

### A new place to publish

`publish(record)`. It must make the record readable by anyone under a name, and keep every
earlier Friday's record readable too.

### A new forest

Only data changes: a boundary, a loss map and the alert maps for that place. The level is a
choice per forest (THEORY.md, section 5).

## What is dropped

Everything the first draft had that the theory does not ask for.

| First draft | Lines | Why it goes | Theory |
|---|---|---|---|
| `market/deal.py` and its 14 tests | 330 | Quotes, deliveries and receipts for selling ground data. A different product. | I7 |
| `zk/circuits/coverage_membership.circom`, `build_tree.mjs`, `prove.sh`, `export_cells.py` | 353 | A proof that a hidden set has some square in a region. The claim proves more. | I8 |
| `ens/src/GroundRegistry.sol` and tests | 583 | A name for every square and listings of data sellers. | I9 |
| `ens/src/FleetRegistrar.sol` and tests | 514 | Names for a fleet of selling agents. | I9 |
| `zk/sol/` and both generated verifier contracts | 2,568 | Nothing here checks a proof on a chain yet. | I10 |
| The plot-picking code in `replay.py:121-174` | 54 | Replaced by a list of ten plots. | I1 |
| Sentence-writing inside the payment loop, `replay.py:234-275` | 40 | Moves to `replay/telling.py`. | I2 |
| The share of a plot covered by a review | 13 | Kept only in the telling. | I3 |
| Per-week timing, per-plot open proofs | 10 | Measured once; made on request. | I4, I5 |
| The Hedera scaffold | 413 | Sold data and swapped a token. Paying growers needs a different shape. | "Not yet specified" |

What stays, rewritten: the replay's rule, its three sources, the hidden-plot circuit and its
tree, and the page.

## Parity plan

The first draft is the oracle until this draft reproduces it.

### Must match bit for bit

- The park's line and its 74,576 squares.
- The 2,339 squares lost before the start.
- For each of the fourteen Fridays: which alert map was read, both lines, both counts, and how
  many squares left standing ground.
- The status of each of the ten plots on each Friday.
- Every figure in cents: per Friday what was paid out, held and returned, and the four totals.
- The two simpler rules: 3,500 wrongly withheld, 2,750 paid for cleared ground.
- The park-wide tallies: 1,698, 433, 218, 1,047, and 17 days.
- The proof roots of both sets on each Friday. The tree is defined the same way, so they must
  come out the same.
- For claims: which set each plot's claim is made against each week, and that 101 claims are
  made and 24 reused.

### Allowed to change, and why

| What | Why |
|---|---|
| Every sentence | They are rewritten in `telling.py`. |
| The shape of the results file | The page is rewritten with it. |
| Tags and the commitment | They depend on a secret salt drawn fresh. |
| Proof sizes and times | Measured again. They should land near 2.1 kB and 25 s. |
| The names in the circuit | "Clean" and "seller" came from the data market. |

### Not carried over

The first draft's fetch script. The data it fetched is carried over as files, with where each
came from. A new fetcher is owed, and its test is that it produces the same files.
