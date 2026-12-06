// The watcher's decision: how much of the buyer's pool to convert into the growers' token now.
//
// Owns
//   The brief the model is given, the question it is asked, and the limits its answer is held to.
//
// The situation
//   The buyer's pool is in HBAR. Growers are paid in a token of their choosing. Money owed today
//   has to be converted. Money that is held may go to the grower later, or back to the buyer,
//   and converting it now costs a fee and a price risk that is wasted if it goes back.
//
// Who decides what
//   The model   whether to convert what is owed, whether to convert each held amount now, and
//               how much slippage to accept. It gives a reason for each.
//   The code    the limits. The model's answer is clamped to them, and what was clamped is logged.
//
// Limits (each can be set in the environment)
//   MAX_CONVERT_CENTS     the most one run may convert                      default 10000
//   MAX_SLIPPAGE_BPS      the most slippage the model may accept            default 300
//   MAX_IMPACT_BPS        above this price impact, nothing is converted     default 500
//   WATCHER_STOP          set to anything, and nothing is converted
//   Never more than is owed plus held. Never a token or a pool other than the one named.
import { execFile } from "node:child_process";

export const LIMITS = {
  max_convert_cents: Number(process.env.MAX_CONVERT_CENTS ?? 10000),
  max_slippage_bps: Number(process.env.MAX_SLIPPAGE_BPS ?? 300),
  max_impact_bps: Number(process.env.MAX_IMPACT_BPS ?? 500),
  stopped: Boolean(process.env.WATCHER_STOP),
};

// What the paying side can see on a Friday. It never sees where a plot is: only its tag, its
// status from the grower's claim, and what is held for it.
export function brief(replay, claims, index) {
  const friday = replay.fridays[index];
  const tag = (i) => (claims ? "0x" + BigInt(claims.fridays[index].plots[i].tag).toString(16).padStart(64, "0").slice(0, 8) : friday.plots[i].id);
  const weeksHeld = (i) => { let n = 0; for (let k = index; k >= 0 && replay.fridays[k].plots[i].status === "held"; k--) n++; return n; };
  const wide = replay.park_wide, settled = wide.confirmed + wide.no_longer_listed;
  return {
    friday: friday.date,
    standing_line: friday.standing.line,
    undisputed_line: friday.undisputed.line,
    owed_today_cents: friday.paid_out,
    owed_to: friday.plots.map((p, i) => ({ tag: tag(i), cents: p.paid + p.released })).filter((p) => p.cents > 0),
    held: friday.plots.map((p, i) => ({ tag: tag(i), cents: p.held, fridays_held: weeksHeld(i) })).filter((p) => p.cents > 0),
    returned_to_buyer_today_cents: friday.returned,
    what_became_of_past_alerts: {
      settled, confirmed: wide.confirmed, no_longer_listed: wide.no_longer_listed,
      share_confirmed: Math.round((wide.confirmed / settled) * 100) / 100,
      median_days_to_confirm: wide.median_days_to_confirm,
    },
  };
}

const QUESTION = `You are the paying agent for a scheme that pays growers each week for forest still standing.
The buyer's pool is held in HBAR. Growers are paid in another token, bought on a decentralised exchange.
Each Friday you decide how much HBAR to convert now.

Facts:
- "owed_today_cents" must be paid to growers today, in the growers' token.
- Each entry in "held" is money held for a plot whose ground is under an unconfirmed satellite alert.
  If the alert is confirmed, that money goes back to the buyer, in HBAR. If the alert goes away, it is
  paid to the grower, in the growers' token. "fridays_held" is how long it has been held.
- "what_became_of_past_alerts" is the record, in this forest, of alerts like these.
- "quote" is what the exchange offers right now, and "price_impact_bps" is how much worse the full
  amount is priced than a small one.
- Converting costs a pool fee of 30 bps each way. Money converted and then returned to the buyer
  pays that twice and carries the price risk in between.

Decide:
1. convert_owed: whether to convert what is owed today (true or false).
2. For each held entry, convert_now: whether to convert it today or leave it in HBAR.
3. slippage_bps: the most slippage to accept on the swap, no more than the limit given.

Answer with one JSON object and nothing else:
{"convert_owed": true, "held": [{"tag": "...", "convert_now": false, "reason": "..."}], "slippage_bps": 100, "reason": "..."}
Keep each reason to one sentence, and base it on the numbers given.

The brief:
`;

// Ask the model. Uses the Claude command line, signed in on this machine.
export function ask(briefing) {
  return new Promise((resolve, reject) => {
    execFile("claude", ["-p", QUESTION + JSON.stringify(briefing, null, 1), "--output-format", "json"],
      { maxBuffer: 8 * 1024 * 1024, timeout: 180_000 }, (err, stdout) => {
        if (err) return reject(new Error(`the model could not be asked: ${err.message}`));
        try {
          const envelope = JSON.parse(stdout);
          const text = typeof envelope.result === "string" ? envelope.result : stdout;
          const found = text.match(/\{[\s\S]*\}/);
          if (!found) throw new Error("no JSON object in the answer");
          resolve({ answer: JSON.parse(found[0]), model: Object.keys(envelope.modelUsage ?? {})[0] ?? "claude" });
        } catch (problem) {
          reject(new Error(`the model's answer could not be read: ${problem.message}`));
        }
      });
  });
}

// Hold the model's answer to the limits. Returns what will be done and every way it was changed.
export function enforce(briefing, answer, limits = LIMITS) {
  const changed = [];
  const heldFor = new Map(briefing.held.map((h) => [h.tag, h.cents]));
  let cents = answer.convert_owed ? briefing.owed_today_cents : 0;
  const heldNow = [];
  for (const choice of Array.isArray(answer.held) ? answer.held : []) {
    if (!choice.convert_now) continue;
    if (!heldFor.has(choice.tag)) { changed.push(`ignored a held amount for an unknown tag, ${choice.tag}`); continue; }
    cents += heldFor.get(choice.tag);
    heldNow.push(choice.tag);
    heldFor.delete(choice.tag); // a tag counts once
  }
  let slippage = Math.round(Number(answer.slippage_bps));
  if (!Number.isFinite(slippage) || slippage < 1) { changed.push("slippage was not a positive number; set to 50 bps"); slippage = 50; }
  if (slippage > limits.max_slippage_bps) { changed.push(`slippage cut from ${slippage} to the limit of ${limits.max_slippage_bps} bps`); slippage = limits.max_slippage_bps; }
  if (cents > limits.max_convert_cents) { changed.push(`amount cut from ${cents} to the limit of ${limits.max_convert_cents} cents`); cents = limits.max_convert_cents; }
  if (briefing.quote && briefing.quote.price_impact_bps > limits.max_impact_bps) {
    changed.push(`price impact of ${briefing.quote.price_impact_bps} bps is over the limit of ${limits.max_impact_bps}; nothing converted`);
    cents = 0;
  }
  if (limits.stopped) { changed.push("the stop switch is set; nothing converted"); cents = 0; }
  return { convert_cents: cents, held_converted: heldNow, slippage_bps: slippage, changed };
}
