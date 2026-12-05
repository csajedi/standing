# The second draft, closed

Written on 5 December 2026, when the fourth pass finished. Lines of code are reported here,
never aimed at.

## Before and after

| | First draft | Second draft |
|---|---|---|
| Lines of ours, without tests | about 2,970 | 2,490 |
| of which, the part both drafts share (replay, page, hidden plot) | 1,724 | 2,490 |
| Lines of tests | 873, none of them on the payment rule | 744 |
| Tests | 14 in Python and 5 Solidity files | 62 in Python, 13 in JavaScript |
| Documents | none | README, THEORY, ARCHITECTURE, two notes, the data's sources |
| Under version control | no | yes, one concept per commit |

The part both drafts share grew, from 1,724 lines to 2,490. That is the price of giving the
rule a home: seven small modules with headers and docstrings in place of one long function.
The whole shrank because about half of the first draft served a product we dropped.

## Does it match

Everything ARCHITECTURE.md said must match, does, bit for bit:

- the park's line and its 74,576 squares, and the 2,339 squares lost before the start;
- both lines, both counts and both proof roots on each of fourteen Fridays (56 values);
- the status of ten plots on fourteen Fridays (140 values);
- every figure in cents, and the four totals, which sum to the deposit;
- what the two simpler rules would have cost, and the park-wide tallies;
- which ground each claim is made against each Friday, with 101 made and 24 reused.

## Measured again

| | First draft | Second draft |
|---|---|---|
| Circuit, non-linear constraints | 14,950 | 10,499 |
| Circuit, PLONK constraints, of the 65,536 the setup file allows | 58,689 | 51,497 |
| One claim made alone | about 15.3 s | about 14.7 s |
| All 101 claims, three at a time | 867 s | 791 s |
| A claim's size | 2,091 to 2,104 bytes | 2,090 to 2,107 bytes |
| Checking a claim | 15 ms | 13 ms |

The circuit is smaller because placing a child among its siblings now also holds its position
in range, so the separate range checks and the per-child selectors went.

## Special cases

The first draft's notes list sixteen. Five are gone, nine are kept and now named, and two went
with the fetch script.

### Gone

| Was | Now |
|---|---|
| The ten plots picked in code, with hindsight | A list, `replay/plots.json`, that says how they were chosen |
| Standing ground shrinks only if sources never take a confirmation back | Cleared ground is carried forward and only grows |
| Last week's status found by position in a list | Each plot's history is kept by its id |
| The burin version falls back to a typed string | Read from burin |
| "No proof can be made" found by catching any error | Membership is checked first; that the circuit itself refuses is tested separately |

### Kept, and now named

| What | Where it is stated |
|---|---|
| A square holding only a corner of a reviewed clearing counts as touched | `ground.touched`, with a test |
| A Friday with no map of its own reads the latest earlier one | The contract of a source, with a test |
| A low-confidence review holds a plot until something confirms it | THEORY.md, section 6 |
| The year is fixed in how an alert's image date is read | `sources/glad.py`; THEORY.md, section 6, the turn of the year |
| The day an alert went away is found by reading the maps backwards | `telling.went_quiet` |
| When a satellite and the park service both confirm, the satellite's reason is given | `telling.reason` |
| The two simpler rules are worked out afterwards from each plot's statuses | `telling.simpler_rules` |
| The account a claim is made for is made up | `replay/claims.mjs` says so |
| The account is carried in a claim, not checked | `hidden/claim.circom` says so |

### Went with the fetch script

Its fixed year and map tile, and its three inputs fetched by hand. The data is here; a fetcher
is owed.

### Also changed, from the same notes

- Money was checked once, at the end. Every move is now two-sided, the total is checked every
  Friday, and a Friday the pool cannot cover moves nothing.
- Sentences were written inside the payment loop. They are in `replay/telling.py`.
- An alert that went away was called "withdrawn". It is "no longer listed", because the source
  does not say why.

## Invariants, and the test that holds each

| | Invariant | Held by |
|---|---|---|
| R1 | Recomputable | `test_parity.py`: the same lines as the first draft, from the same data |
| R2 | No hindsight | a finding from the future is refused; alerts never use a later map |
| R3 | Standing ground never grows | a confirmation taken back changes nothing; stopped is final |
| R4 | One state each | every square of the start is in exactly one state |
| R5 | Local | a finding holds or stops its square and no other |
| R6 | Money is conserved | the total is the deposit after every Friday |
| R7 | Held money has two exits | escrow moves only to its grower or to returned |
| R8 | A change is checkable on its own | it checks against its two lines and against no others |
| R9 | Equal area | area is the count times one square |
| R10 | Every held or stopped plot has a cited reason | the findings are kept, and a stopped square keeps the one that stopped it |
| R11 | Hidden claim | a claim shows only the region and the tag; a wrong region cannot be claimed |
| R12 | One claim per plot per Friday | the same tag every time, whoever the claim is for; two plots, two tags |

## Modules

- **Dropped:** the sale checks, the coverage proof, both ENS contracts, both generated verifier
  contracts, the Hedera scaffold. ARCHITECTURE.md gives the reason for each.
- **Added:** `evidence.py`, `friday.py`, `money.py`, `record.py`, three sources, `telling.py`,
  and a test file for each.
- **Split:** the replay's one function into the core and the telling; the hidden-plot scripts
  into the tree, one claim, and the replay's claims.

## Not checked

- The page was looked at in Chrome at 1280 wide, in the dark theme, in both views. Not at
  other widths, not in the light theme, not in another browser, and not with a screen reader.
- Nothing has run on any network.
