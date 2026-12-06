<h1 align="center">Standing</h1>

<p align="center">
  <b>An AI agent that pays growers every Friday for forest still standing,<br>
  and decides on Hedera what to do with the money in doubt.</b>
</p>

<p align="center">
  <a href="https://csajedi.github.io/standing/"><b>Live demo</b></a> ·
  <a href="https://hashscan.io/testnet/topic/0.0.11764591"><b>Live log on Hedera</b></a> ·
  <a href="https://hashscan.io/testnet/transaction/0.0.11764196@1796571690.034859327">A swap on SaucerSwap</a> ·
  <a href="https://pypi.org/project/burin-core/">Built on burin</a> ·
  ETHGlobal Agentic Markets 2026
</p>

![A stopped plot in the Alto Mayo forest, with the confirmed clearing in red, the line the watcher published that Friday, and the grid of ten plots over fourteen Fridays](docs/hero.jpg)

## The problem

Inside Peru's Alto Mayo Protected Forest, about 1,200 families have signed the same deal since
2011: stop clearing, and get help growing coffee the world will pay more for. Their co-op has
shipped 1,500 tonnes. The deal rests on a promise that nobody outside can check week to week.

Satellites can check it, but their alerts are noisy. In three months here, 1,698 alert pixels
were flagged as probable clearing. 433 were later confirmed. 218 simply went away.

- Stop paying at the first alert, and you punish a family whose forest is fine.
- Keep paying until it is confirmed, and you pay for a clearing.

## What Standing does

Every Friday a watcher reads the public alerts and sorts every plot into one of three states.

| | State | What happens to the money |
|---|---|---|
| ✅ | **Paid** | No alert on the ground. The grower is paid. |
| ⏸ | **Held** | An alert nobody has confirmed. The payment waits. |
| ❌ | **Stopped** | A confirmed clearing. What was held goes back to the buyer. |

- **One line anyone can check.** [burin](https://pypi.org/project/burin-core/) cuts the forest
  into 74,576 equal-area squares and turns the ground still standing into one fingerprint.
  Take away one square, 156 metres across, and the line changes.
- **Plots stay hidden.** A grower proves "one of my plots is on this week's ground" with a
  two-kilobyte zero-knowledge proof. The buyer sees a tag, never a location.
- **Real data.** University of Maryland alerts as published on each of 80 days, and 336
  clearings reviewed by Peru's park service.

## The agent, live on Hedera

![The watcher's log on Hedera: a swap on SaucerSwap, and under it the model's decision with a reason for each held plot](docs/hashscan.jpg)

The buyer's pool is in HBAR and growers are paid in a token of their choosing. Each Friday the
watcher has a real decision: **how much of the pool to convert.** Money owed today must be
converted. Money that is held might go to the grower, or back to the buyer, and converting it
too early wastes a fee twice.

1. **Publish.** The Friday's record, with burin's two lines, goes to a Hedera Consensus Service topic.
2. **Quote.** A live price from SaucerSwap V2.
3. **Decide.** A language model chooses how much to convert, with a reason for every held plot.
4. **Guard.** Code holds that answer to limits the model cannot change: caps on amount, slippage
   and price impact, one named pool, and a stop switch.
5. **Act.** It swaps on SaucerSwap, and the decision, its reasons and the swap go on the same log.

| | |
|---|---|
| The watcher's account | [0.0.11764196](https://hashscan.io/testnet/account/0.0.11764196) |
| Its log | [topic 0.0.11764591](https://hashscan.io/testnet/topic/0.0.11764591) |
| Fourteen Fridays | 14 records, 14 decisions, 14 swaps, 34 HBAR, 63 messages |

### The call it got right

For eleven Fridays the agent converted only what was owed and left held money in HBAR, because
two alerts in three here end up confirmed and that money goes back to the buyer.

On 20 November one plot had been held for twelve Fridays. The agent converted that plot's money
early and left a newer hold alone:

```
Friday 2026-11-20
2. Owed today $15.00 to 6 plots; held $32.50 for 2.
   Live quote: 4.7500 HBAR buys 247.5081 SAUCE, price impact 1 bps.
3. Asking the model...
   held 0x23ec0c63: leave in HBAR. "Held only 1 Friday (7 days) against a 17-day median to
     confirm and a 67% confirmation record, so it more likely returns to the buyer."
   held 0x0e5210cc: convert now. "Held 12 Fridays (84 days), about five times the 17-day median
     to confirm, so confirmation is now unlikely and the 3000 cents most likely goes to the grower."
   After the limits: convert $45.00 at up to 50 bps. Nothing had to be changed.
4. Swapping 4.5000 HBAR for at least 233.2885 SAUCE on SaucerSwap...
   Done  https://hashscan.io/testnet/transaction/0.0.11764196@1796571690.034859327
```

**Two Fridays later that alert was gone, and the grower was paid.**

<details>
<summary><b>All fourteen Fridays, with every swap</b></summary>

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

</details>

### What Hedera's Smartest DeFi Agent track asks for

| Asked for | Here |
|---|---|
| An AI agent that decides on and executes a DeFi action | A model decides the conversion; the agent swaps on SaucerSwap V2 |
| Live data | Real satellite alerts, and a live quote before every swap |
| Guardrails | Limits in code that clamp the model's answer, logged when they bite |
| An audit trail on the Consensus Service | Every record, decision and swap, on one topic |

## Hidden plots

![The buyer's view: tags in place of plots, and the two regions a claim reveals](docs/buyer.jpg)

The buyer's view of the same week. Each plot is a tag that stays the same every Friday, so no
plot can be paid twice, and nothing says where it is. Each claim is a PLONK proof, 2,100 bytes,
made in about fifteen seconds on a laptop and checked in 13 milliseconds. 101 proofs cover
all 125 claims of the season.

## How it works

```mermaid
flowchart LR
  A["Satellite alerts<br/>and park service reviews"] --> W["The watcher"]
  W -->|"burin: standing ground<br/>as one line"| H[("Hedera<br/>Consensus Service")]
  G["A grower's agent"] -->|"hidden claim<br/>2 kB proof"| W
  W --> M{"Model decides<br/>how much to convert"}
  M --> L["Limits in code"]
  L --> S["Swap on<br/>SaucerSwap V2"]
  S --> H
```

| Built with | For |
|---|---|
| **Hedera Consensus Service** | the watcher's public log |
| **Hedera Token Service** and **SaucerSwap V2** | the growers' token, and the swap |
| **burin-core** | equal-area squares, the fingerprint, and proofs of what changed |
| **circom** and **snarkjs** (PLONK) | the hidden claim |
| **Claude** | the model the watcher asks |

## By the numbers

| | |
|---|---|
| 14 | real Fridays, 4 September to 4 December 2026 |
| 74,576 | squares in the park, 2.44 hectares each |
| 62 + 13 | tests in Python and JavaScript, all passing |
| 101 | zero-knowledge proofs made and checked |
| 14 | swaps on Hedera, each with its reason on the log |

## Run it

```
uv run pytest                    # 62 tests
uv run python -m replay.run      # fourteen Fridays, written to out/
uv run python -m replay.build    # the page, at out/index.html

node watcher/friday.mjs --dry    # a live quote and a real decision, nothing sent
node watcher/friday.mjs          # the latest Friday, for real, on Hedera's test network
```

The watcher needs `npm install` in `watcher/`, a test account in `.env`, and the Claude
command line. The hidden claims need a compiler and a setup file; `hidden/setup.sh` says where
to get them.

## The story it extends

The Alto Mayo agreements are Conservation International's work with Peru's park service, told in
[its own account](https://www.conservation.org/blog/a-peruvian-forest-was-vanishing-coffee-and-a-communitys-trust-saved-it).
Standing is an independent project that adds one step: the same promise, checked every Friday
and paid by the plot.

## How it was built

Theory first, then architecture, then tests, then code, one concept per commit.
[THEORY.md](THEORY.md) · [ARCHITECTURE.md](ARCHITECTURE.md) · [the process](notes/process.md)

## Next

- Pay each grower's own account, straight from a checked claim.
- Publish each Friday's record under an ENS name the watcher controls.
- Let the watcher buy a second look at ground in doubt, and settle it sooner.
