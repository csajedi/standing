# Notes on the first draft

Read once, in full, on 5 December 2026, before writing anything here. File and line numbers
refer to the first draft, which is not in this repository.

## What it held

| Part | Lines | What it is | Written for |
|---|---|---|---|
| `replay/` | 1,290 | fourteen Fridays of real alerts over ten plots, and a page that shows them | paying growers (the idea we kept) |
| `zk/` | 1,045 | two proof circuits, their scripts and tests | one for each idea |
| `ens/` | 1,160 | two ENS contracts and their tests | selling ground data |
| `market/`, `tests/` | 330 | checks on a sale of ground data | selling ground data |
| `spikes/` | 1,050 | Hedera scaffold, alert analysis scripts | exploring |

About 3,850 lines of ours, plus 2,460 lines of generated proof-checking contracts.

## What re-reading it showed

1. **About half of it predates the idea.** Roughly 1,900 lines serve a market for ground data
   that we no longer want to build.
2. **The rule that is the product has no home.** Paid, held and stopped are about 50 lines in
   the middle of one 290-line function (`replay/replay.py:221-276`), mixed with the code that
   writes sentences. Every test in the draft is for the data market. None covers this rule.
3. **The watcher is a loop, not a thing.** "What does the watcher publish this Friday" cannot
   be asked without running the whole replay.
4. **Standing ground only shrinks by luck.** Each Friday's cleared ground is read afresh from
   that day's alerts (`replay.py:109`). Nothing stops a source from taking a confirmation
   back, which would let ground return. The draft asserts it did not happen (`replay.py:212`)
   and would crash if it did.
5. **The ground has two roots.** The line shown is burin's SHA-256 fingerprint. The
   hidden-plot proof checks against a second root, made with a different hash over the same
   squares (`zk/poseidon_tree.mjs`). Nothing ties the two together except that both are built
   from the same list.
6. **Nothing touches a network.** The Hedera scaffold only compiles, and it is for the data
   market.
7. **The story is not in it.** There is no README, and the Alto Mayo agreements appear nowhere.

## What it guaranteed

Stated in comments or enforced by an assertion:

- Each Friday uses the latest alert snapshot published on or before that day (`replay.py:102`).
- Standing ground this Friday lies within last Friday's, shown by two burin proofs, one of what
  left and one that nothing was added (`replay.py:208-212`).
- A paid plot can be shown to be on undisputed ground, a held plot on standing ground but not
  undisputed ground, and a stopped plot on neither (`replay.py:229-255`).
- Every cent of the buyer's deposit is paid, returned, still held or never drawn
  (`replay.py:342-343`, checked once, at the end).
- A hidden-plot proof exists exactly when the plot is in the set it is made against, and each
  week's proofs agree with the replay's statuses (`zk/prove_replay.mjs:116-136`).
- The same plot gives the same tag every week, whoever the proof is made for, and two proofs
  of one plot differ (`zk/clean_plot.sh`, steps 6 and 7).

## Fixed values to carry across

From the first draft's last run. They are in `tests/golden/first_draft.json` once the skeleton
exists.

- The park: 74,576 squares, and its line.
- Starting loss: 10,736 loss pixels (822.0 ha) mark 2,339 squares.
- For each of fourteen Fridays: the snapshot read, both lines, both counts, how many squares
  left standing ground, and what was paid, held and returned.
- The ten plots and their status on every Friday.
- Totals in cents: paid 27,750, returned 2,750, still held 750, never drawn 3,750, which sum to
  the deposit of 35,000.
- The two simpler rules: stopping at the first alert wrongly withholds 3,500; paying until
  confirmation pays 2,750 for ground being cleared.
- Park-wide: 1,698 probable alert pixels seen, 433 later confirmed, 218 no longer listed,
  1,047 still open, and a median of 17 days to confirm.
- Hidden-plot proofs: 101 made and verified, 24 reused, 2,091 to 2,104 bytes, 25 s each to
  make and 15 ms to check.

## Special cases found

| Where | What |
|---|---|
| `replay.py:48-60` | A square that holds only a corner of a reviewed clearing counts as touched, with a share of zero. |
| `replay.py:102` | Three Fridays have no snapshot of their own and read an earlier one (2 September for 4 September, 14 October for 16 and 23 October). |
| `replay.py:108` | A low-confidence park service review puts a square in doubt for good, because reviews are never withdrawn. 37 of the 336 reviews are low-confidence. |
| `replay.py:109-110` | Cleared and doubtful ground are recomputed from scratch each Friday. See point 4 above. |
| `replay.py:121-174` | The ten plots are picked in code, with hindsight: the clearest case of each of four endings, then six quiet squares spread out 0.4 to 3 km from the first. |
| `replay.py:226` | Last week's status is found by position in a list. |
| `replay.py:238` | The day an alert went away is found by scanning snapshots backwards. |
| `replay.py:249` | An alert's image date is day-of-year added to 31 December 2025. The year is fixed in the code. |
| `replay.py:260-268` | When a satellite confirmation and a park service review both apply, the reason given is the satellite's. |
| `replay.py:292-298` | The two simpler rules are worked out afterwards from the status sequences. |
| `replay.py:325` | The burin version falls back to a string typed in the code. |
| `fetch.py:19-25` | Three of the five inputs were fetched by hand, not by the script. |
| `fetch.py:46-47` | The year and the map tile are fixed in the address. |
| `prove_replay.mjs:26` | The account a proof is made for is a made-up constant. |
| `prove_replay.mjs:113-120` | "No proof can be made" is detected by catching any error from the prover. |
| `clean_plot.circom:113-115` | The account is carried in the proof but nothing is claimed about it. |
