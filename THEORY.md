# Theory

Pass 1 of 4. What the system is, stated so that a stranger could build it from this page and
get the same lines we do. No reference to how the first draft did it.

## 1. The problem

Families living inside a protected forest have promised to stop clearing it, in return for help
growing coffee. A buyer of that coffee wants to pay a premium for the forest they keep. The only
evidence an outsider can check is public: satellite alerts that first say "probably cleared"
and weeks later either say "confirmed" or go quiet, and the park service's own reviews of
clearings.

Three simple ways to pay all fail. Pay on the promise, and the premium buys nothing anyone can
check. Stop at the first alert, and families whose forest is fine lose their money, because many
alerts are never confirmed. Pay until an alert is confirmed, and the premium pays for ground
while it is being cleared. A fourth problem sits under all three: a public list of who is paid
for which plot is a map of which family holds which piece of a protected forest.

So the problem is this. Each week, from public evidence alone, decide for every plot whether
its payment is made, held or stopped. Publish that decision so anyone can recompute it and
nobody has to trust the publisher. Let a grower collect without saying which plot is theirs.

## 2. Properties

### Required

| | Property | Who depends on it |
|---|---|---|
| R1 | **Recomputable.** The same public evidence and the same date give the same published ground, bit for bit. | buyer, grower, anyone checking |
| R2 | **No hindsight.** A Friday's ground depends only on evidence published on or before that Friday. | grower |
| R3 | **Standing ground never grows.** Ground that has left cannot return. | buyer, anyone checking a change |
| R4 | **One state each.** Every square of the starting ground is, each Friday, exactly one of undisputed, in doubt, or gone. | all |
| R5 | **Local.** Evidence about one square never changes the state of another. | grower |
| R6 | **Money is conserved every Friday.** The deposit equals what is paid, held, returned and not yet drawn. | buyer |
| R7 | **Held money has two exits.** It goes to the grower if the doubt lifts and back to the buyer if the clearing is confirmed. Nowhere else. | grower, buyer |
| R8 | **A change is checkable on its own.** Given last Friday's line and this Friday's, a proof shows what left and that nothing was added, without the full ground. | anyone checking |
| R9 | **Equal area.** A square is the same area wherever it is, so paying per square is paying per hectare. | buyer |
| R10 | **Every held or stopped plot has a cited reason:** who said so, when, and how much they saw. | grower |
| R11 | **Hidden claim.** A grower can show "one of my plots is on this Friday's ground" and reveal only a region of about 1,440 km² and a tag. | grower |
| R12 | **One claim per plot per Friday.** The tag is the same every week for the same plot, so a second claim shows. | buyer |

### Inherited

Things the first draft provides that nothing above requires. Each is either dropped or moved
out of the core; ARCHITECTURE.md says which.

| | Inherited | Why it is not required |
|---|---|---|
| I1 | Code that picks the demonstration plots by rule | The system takes plots as given. Which ten we show is casting. |
| I2 | Sentences written inside the payment rule | R10 needs the evidence kept, not prose. Prose belongs to whoever tells the story. |
| I3 | The share of a plot that a reviewed clearing covers | The rule is all or nothing per square. The share is only ever shown. |
| I4 | Timing every line | A measurement, taken once. |
| I5 | An open proof that each plot is in its set, every week | Needed only when someone asks about a plot in the open. |
| I6 | Comparison with two simpler rules, and park-wide tallies | They justify the design (section 5). They are not part of it. |
| I7 | Selling ground data: quotes, deliveries, receipts | A different product. |
| I8 | A proof that a hidden set has some square in a region | Served the data market. R11 needs a stronger statement. |
| I9 | A name for every square, listings of sellers, a registrar for a fleet of agents | Served the data market. |
| I10 | Generated contracts that check proofs on a chain | Nothing here checks a proof on a chain yet. They can be generated again when something does. |

## 3. Objects and operations

### Squares and ground

- A **square** is one cell of the rHEALPix grid at level 10: 2.4381 hectares, about 156 m
  across, the same area everywhere on Earth.
- A square has two names, and the map between them is one to one.
  - As a number: `(9 + b) · 9^10 + d`, where `b` is the base cell, 0 to 5, and `d` is ten
    digits, each 0 to 8, read as one number in base 9.
  - As text: the base cell's letter (N, O, P, Q, R, S for 0 to 5) then the ten digits.
    `O4805315303` is 36764744538.
- A square's **region** is its base cell and first five digits: a level-5 cell of 1,439.7 km²
  holding 59,049 squares.
- **Ground** is a finite set of squares. Its area is its count times 2.4381 ha.
- The **line** of some ground is burin's fingerprint of the set:
  `burin:ogc-rhealpix:space:10:` followed by 64 hex digits, the root of a SHA-256 tree over the
  squares (burin SPEC, section 4). It depends on the set and nothing else: not on order, not on
  who computes it.
- The **proof root** of some ground is the root of a tree of the same shape made with the
  Poseidon hash: a leaf is 1 if the square is in the set and 0 if not, a node is the hash of its
  nine children, and the root is the hash of the six base cells. It also depends on the set and
  nothing else. It exists because Poseidon is cheap to check inside a proof and SHA-256 is not.

### Maps into squares

All three lose information, and section 7 says how much.

| From | To | Rule |
|---|---|---|
| a point (longitude, latitude) | one square | the square that contains the point |
| a large polygon (the park) | ground | the squares whose centre lies strictly inside it (burin SPEC, section 3) |
| a small polygon (a reviewed clearing) | ground | the squares that hold any level-12 cell centre inside it, plus the squares that hold a corner of its outer ring |

### Evidence

- A **finding** says: this square, this verdict, this source, published this day, with these
  details. The verdict is **probable** or **confirmed**. Nothing else.
- A **source** answers one question: what did you say, as published on or before day D? For a
  source that republishes a whole map daily, that is its latest map dated on or before D. For a
  source of dated records, it is the records dated on or before D.
- The sources used here:

| Source | Publishes | Probable | Confirmed |
|---|---|---|---|
| UMD GLAD Landsat alerts | a map per day; each pixel 0.077 ha, with the date of the image | pixel value 2 | pixel value 3 |
| SERNANP deforestation monitoring | dated polygons with an area, a cause and a confidence | low confidence | high confidence |
| Hansen global forest change | one map per year of loss | not used | loss in 2021 to 2025 fixes the start |

- A square with several pixels has one finding per source: confirmed if any pixel is, with the
  counts of each kept as details.

### A Friday

Let `park` be the ground inside the park boundary and `lost` the squares holding a 2021 to 2025
loss pixel.

- **Start:** `S0 = park − lost`. Fixed for good.
- **Cleared by Friday t:** `C(t) = C(t−1) ∪ {squares of S0 with a confirmed finding known on t}`,
  with `C` empty before the first Friday. It only grows.
- **In doubt on Friday t:** `D(t) = {squares of S0 with a probable finding known on t} − C(t)`.
- **Standing:** `standing(t) = S0 − C(t)`.
- **Undisputed:** `undisputed(t) = standing(t) − D(t)`.

So there is one chain, `park ⊇ S0 ⊇ standing(t) ⊇ undisputed(t)`, and `standing` is
non-increasing in t. Everything else is a membership test or a difference on that chain.

The **record** a watcher publishes each Friday holds:

- the date, and for each source what was read (for a daily map, its date);
- the line and the proof root of `standing(t)` and of `undisputed(t)`, with their counts;
- against the previous Friday: burin's proof of `standing(t−1) − standing(t)`, and burin's
  proof that `standing(t)` lies within `standing(t−1)`.

### Plots and money

- A **plot** is one square of `S0` that a grower is paid to keep. A holding of several squares
  is several plots.
- Its **status** on Friday t is two membership tests:
  - **paid** if it is in `undisputed(t)`;
  - **held** if it is in `standing(t)` but not in `undisputed(t)`;
  - **stopped** if it is not in `standing(t)`.
- Money is whole cents in named accounts: the buyer's `pool`, one `escrow` per plot, one
  `grower` per plot, and `returned`. The buyer puts the whole season's deposit in `pool`. Each
  Friday, for each plot, at weekly rate `r`:

| Status | Moves |
|---|---|
| paid | `r` from `pool` to `grower`; everything in the plot's `escrow` to `grower` |
| held | `r` from `pool` to the plot's `escrow` |
| stopped | everything in the plot's `escrow` to `returned`; nothing leaves `pool` |

  Every move takes from one account and adds to another, so the total never changes.

### The hidden claim

- A grower's plots form a set `P`. The grower picks a secret `salt` once and publishes the
  **commitment** `K = Poseidon(proof root of P, salt)`.
- A **claim** against some published proof root `ρ` is a proof of this statement: there is a
  square `x` such that `x` is in the set behind `K`, `x` is in the set behind `ρ`, and `x`
  lies in the stated region. The proof also outputs the **tag** `Poseidon(salt, b · 9^10 + d)`.
- Public: `K`, `ρ`, the region, the account the proof was made for, and the tag. Private: `x`,
  the salt, and the paths in both trees.
- Each Friday the grower claims against `undisputed(t)`, and failing that against
  `standing(t)`. The payer reads the result as the status: a valid claim against undisputed
  ground is paid, against standing ground only is held, and no claim is nothing.

## 4. Invariants under change

| When this changes | The outputs must move like this |
|---|---|
| A square gets a confirmed finding | It leaves standing ground for good. Both lines change. Its plot is stopped. No other square's state changes. |
| A square gets a probable finding | It leaves undisputed ground and stays standing. Only the undisputed line changes. Its plot is held. |
| A probable finding is no longer listed | The square returns to undisputed ground. Only the undisputed line changes. Its plot is paid, with everything held for it. |
| A confirmed finding is no longer listed | Nothing. `C` only grows. |
| No new evidence | Both lines are the same as last Friday's, byte for byte. Claims made last Friday are still valid. |
| A source has published nothing new by Friday | Its latest earlier map is read, and the record names that date. |
| A source is added | Earlier records do not change, because each names what it read. Later Fridays use it. |
| A week passes for a plot | Paid and held can alternate. Either can become stopped. Stopped is final. |
| A week passes for a tag | The tag is the same. The proof behind it is remade only if the root it was made against changed. |
| Any Friday's moves are made | `pool + escrow + grower + returned` equals the deposit. |

## 5. The design space and the chosen point

### What to do with a probable alert

| Rule | On the ten plots over fourteen Fridays, at $2.50 a week |
|---|---|
| Stop at the first alert | withholds $35.00 from a plot whose alert was never confirmed |
| Pay until confirmed | pays $27.50 for two plots while they were being cleared |
| **Hold** (chosen) | neither. The cost is delay: one plot waited thirteen weeks for $32.50. |

Park-wide in the same weeks, 1,698 alert pixels were first seen as probable. 433 were later
confirmed, 218 were no longer listed, and 1,047 were still open at the end. The median wait
for a confirmation was 17 days. Doubt is common and slow to settle, so the rule has to have an
answer for it.

### How big a square

| Level | Area | Squares in the park | Alert pixels per square |
|---|---|---|---|
| 9 | 21.9 ha | 8,300 | 286 |
| **10** (chosen) | 2.44 ha | 74,576 | 32 |
| 11 | 0.27 ha | 671,000 | 3.5 |
| 12 | 0.03 ha | 6,040,000 | 0.4 |

- A square must be bigger than an alert pixel, which rules out level 12.
- A square should be about the size of a smallholding, so that a plot means something to its
  grower. That points at level 10.
- A hidden claim costs one nine-way hash per level in each of two trees, so finer squares make
  slower proofs. At level 10 a claim takes about 15 s to make on a laptop (22 s when
  three are made at once), is 2.1 kB and takes 13 ms to check.
- The price of level 10 is bluntness: one alert pixel, 3 percent of a square, holds the whole
  square. Section 6 lists this as a limit.

### How the line and the proof root are tied

| Option | Verdict |
|---|---|
| One hash for both | burin's lines are SHA-256, which is too slow to prove on a laptop. |
| A proof that the two roots are of the same set | A second, much larger circuit. |
| **Publish both; anyone can recompute both** (chosen) | Costs nothing. A watcher who publishes a mismatched pair is caught by the first person who recomputes, not prevented. |

### Cleared ground: read afresh or ratchet

Reading cleared ground afresh each Friday makes R3 depend on sources never taking a
confirmation back. Keeping it as a set that only grows makes R3 true by construction. We
ratchet. On this data the two give the same lines.

### How often

Weekly. The alerts republish most days (80 of the 94 days here) and take weeks to settle, so
a daily rule would mostly repeat itself.

## 6. Out of scope

Each of these is a predicted limit, not a bug.

- **Clearing the sources do not flag:** under cloud, smaller than a pixel, or slow thinning.
- **Who cleared.** A stopped plot says the ground changed. It says nothing about the grower.
- **Getting ground back.** There is no appeal. Stopped is final.
- **Enrolment.** That a committed plot is land the grower really holds, and how many plots a
  commitment may claim for, has to be settled by someone the buyer trusts. A claim shows
  membership and nothing more.
- **Privacy at the moment of change.** While a plot stays paid it is one of 59,049 squares in
  its region. In the week its tag moves to held or stopped, it is one of the squares whose
  state changed that week, which may be a dozen or two.
- **Part-cleared plots.** A square is paid, held or stopped whole.
- **A probable finding that is never withdrawn.** A source of dated records, such as the park
  service, does not take records back. A low-confidence record holds a plot until something
  confirms it.
- **The turn of the year.** The alert maps are kept per calendar year. A season that crosses
  1 January needs both years' maps, which is not handled.

## 7. Where error can arise

| Where | Kind | How it shows |
|---|---|---|
| Point to square | Exact for the point. A pixel that straddles two squares counts only for the one holding its centre: at most half a pixel, 14 m. | The pixel counts are kept with each finding. |
| Park to squares | Bounded by one ring of squares along the boundary. | Reported: 74,576 squares are 181,823 ha against the park's legal 182,000 ha. |
| Loss pixels to starting ground | Over-cautious by design: 822 ha of loss pixels exclude 2,339 squares, 5,703 ha. | Reported with the start. |
| Reviewed clearing to squares | Over-inclusive by design: any touch counts. | The telling can state the share. |
| What "known on Friday" means | It lags the ground. An image, its alert and its publication are different days. | The record names the map read, and each finding carries its image date. |
| An alert that goes away | The source does not say whether it was withdrawn or lapsed. | We say "no longer listed" and never "the forest was fine". |
| Line and proof root | Not proven equal. | Visible to anyone who recomputes. Both are in the record, and a test here builds both from the same squares. |
| The claim | Sound if PLONK and its setup file are. The account in a claim is carried, not checked. | The setup file's checksum is pinned. |
| Money | Exact: whole cents, every move two-sided. | The total is checked every Friday. |
| The ten plots | Chosen by us, with hindsight, so that each ending appears. | Said wherever they are shown. |

## 8. The watcher's decision

Added on 6 December, with the code, not before it as the other sections were.

The buyer's pool is in one currency (HBAR) and growers are paid in another. Each Friday the
watcher decides how much to convert.

- **Owed money** has one future. It is converted today.
- **Held money** has two. If the alert goes away it is paid to the grower, in the grower's
  token. If the alert is confirmed it goes back to the buyer, in HBAR.
- **The cost of converting held money now** is the pool's fee, 30 bps, and the price risk until
  it settles. If it then goes back to the buyer, the fee is paid a second time.
- **The cost of waiting** is nothing extra: the fee is paid once, on the day the doubt lifts.
- So held money should be converted early only if it is likely to be paid out and the price is
  expected to get worse. In this forest 67 percent of settled alerts were confirmed, so the
  default is to wait.

The model is given what the paying side can see: the two lines, what is owed, what is held and
for how long by tag, what became of past alerts, and a live quote with its price impact. It
never sees where a plot is. It answers with a choice and a reason for each held amount.

Code holds that answer to limits the model cannot change: a cap on the amount, a cap on
slippage, a ceiling on price impact, never more than is owed plus held, one named pool, and a
stop switch. The record, the decision with its brief and reasons, whatever the limits changed,
and the action are each written to a public log.

## Not yet specified

Paying into growers' own accounts, publishing the record under a name the watcher controls,
and the watcher's other decision, which is whether to pay for a second look at a square in
doubt.
