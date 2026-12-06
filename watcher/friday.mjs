// One Friday, for real, on Hedera's test network.
//
//   node watcher/friday.mjs                  the latest Friday in out/replay.json
//   node watcher/friday.mjs 2026-10-02       a given Friday
//   node watcher/friday.mjs --dry            ask and decide, but send nothing to the network
//
// What it does, in order
//   1. Reads the Friday from out/replay.json (and tags from out/claims.json, if made).
//   2. Publishes the watcher's record for that Friday to a Hedera Consensus Service topic.
//   3. Gets a live quote from SaucerSwap, and asks the model how much of the pool to convert.
//   4. Holds the answer to the limits in decide.mjs, and publishes the decision to the topic.
//   5. Swaps that much HBAR for the growers' token on SaucerSwap, and publishes the outcome.
//
// Money here is test money. One dollar of the replay stands for HBAR_PER_DOLLAR HBAR (0.1 unless set).
// The topic is made on the first run and kept in out/watcher.json.
import fs from "node:fs";
import { fileURLToPath } from "node:url";
import { LIMITS, ask, brief, enforce } from "./decide.mjs";
import { NET, TINYBAR, account, associate, createTopic, hbarBalance, link, quote, say, swap } from "./hedera.mjs";

const out = (name) => fileURLToPath(new URL(`../out/${name}`, import.meta.url));
const args = process.argv.slice(2);
const dry = args.includes("--dry");
const wanted = args.find((a) => /^\d{4}-\d{2}-\d{2}$/.test(a));
const HBAR_PER_DOLLAR = Number(process.env.HBAR_PER_DOLLAR ?? 0.1);
const tinybarFor = (cents) => (BigInt(cents) * BigInt(Math.round(HBAR_PER_DOLLAR * 1e6)) * TINYBAR) / 100_000_000n;
const hbar = (tinybar) => (Number(tinybar) / 1e8).toFixed(4) + " HBAR";
const sauce = (units) => (Number(units) / 10 ** NET.sauceDecimals).toFixed(4) + " SAUCE";
const dollars = (cents) => "$" + (cents / 100).toFixed(2);

const replay = JSON.parse(fs.readFileSync(out("replay.json"), "utf8"));
const claims = fs.existsSync(out("claims.json")) ? JSON.parse(fs.readFileSync(out("claims.json"), "utf8")) : null;
const index = wanted ? replay.fridays.findIndex((f) => f.date === wanted) : replay.fridays.length - 1;
if (index < 0) throw new Error(`no Friday dated ${wanted} in out/replay.json`);
const friday = replay.fridays[index];

console.log(`\nFriday ${friday.date}`);
console.log(`  standing    ${friday.standing.squares.toLocaleString("en-US")} squares  ${friday.standing.line}`);
console.log(`  undisputed  ${friday.undisputed.squares.toLocaleString("en-US")} squares  ${friday.undisputed.line}`);
console.log(`  paid ${friday.paid} plots, held ${friday.held}, stopped ${friday.stopped}`);

// 1 and 2: the record
const record = {
  kind: "record", friday: friday.date, read: friday.read,
  standing: { line: friday.standing.line, squares: friday.standing.squares },
  undisputed: { line: friday.undisputed.line, squares: friday.undisputed.squares },
  proof_roots: claims ? claims.fridays[index].proof_roots : null,
  change: friday.change && { left_squares: friday.change.left_squares, left_proof: friday.change.left_proof.sha256, within_proof: friday.change.within_proof.sha256 },
  made_with: `burin-core ${replay.burin}`,
};

const me = dry ? null : await account();
let state = fs.existsSync(out("watcher.json")) ? JSON.parse(fs.readFileSync(out("watcher.json"), "utf8")) : {};
if (!dry) {
  console.log(`\nThe watcher's account: ${me.id}  ${link.account(me.id)}`);
  console.log(`  balance ${hbar(await hbarBalance(me))}`);
  if (!state.topic) {
    state.topic = await createTopic(me, "Standing: the watcher's record, decisions and actions");
    fs.writeFileSync(out("watcher.json"), JSON.stringify(state, null, 1));
  }
  console.log(`  its log: topic ${state.topic}  ${link.topic(state.topic)}`);
  const sent = await say(me, state.topic, record);
  console.log(`\n1. Record published, message ${sent.sequence}  ${link.tx(sent.tx)}`);
} else {
  console.log(`\n1. (dry) The record would be published: ${JSON.stringify(record).length} bytes`);
}

// 3: the brief, with a live quote
const briefing = brief(replay, claims, index);
const most = briefing.owed_today_cents + briefing.held.reduce((sum, h) => sum + h.cents, 0);
if (most > 0) {
  const full = tinybarFor(most), small = full / 10n;
  const [forFull, forSmall] = await Promise.all([quote(full), quote(small)]);
  briefing.quote = {
    for_cents: most, hbar_in: hbar(full), growers_token_out: sauce(forFull),
    price_impact_bps: Math.max(0, Math.round((1 - Number(forFull) / (Number(forSmall) * 10)) * 10_000)),
  };
}
briefing.limits = { max_slippage_bps: LIMITS.max_slippage_bps, max_impact_bps: LIMITS.max_impact_bps, max_convert_cents: LIMITS.max_convert_cents };
console.log(`\n2. Owed today ${dollars(briefing.owed_today_cents)} to ${briefing.owed_to.length} plots; held ${dollars(most - briefing.owed_today_cents)} for ${briefing.held.length}.`);
if (briefing.quote) console.log(`   Live quote: ${briefing.quote.hbar_in} buys ${briefing.quote.growers_token_out}, price impact ${briefing.quote.price_impact_bps} bps.`);

// 4: ask, enforce, publish
console.log("\n3. Asking the model...");
const { answer, model } = await ask(briefing);
console.log(`   ${model} says: convert what is owed: ${answer.convert_owed}; slippage ${answer.slippage_bps} bps.`);
console.log(`   "${answer.reason}"`);
for (const h of answer.held ?? []) console.log(`   held ${h.tag}: ${h.convert_now ? "convert now" : "leave in HBAR"}. "${h.reason}"`);
const doing = enforce(briefing, answer);
console.log(`   After the limits: convert ${dollars(doing.convert_cents)} at up to ${doing.slippage_bps} bps.${doing.changed.length ? " Changed: " + doing.changed.join("; ") + "." : " Nothing had to be changed."}`);
const decision = { kind: "decision", friday: friday.date, decided_by: model, brief: briefing, answer, after_limits: doing };
if (!dry) {
  const sent = await say(me, state.topic, decision);
  console.log(`   Decision published, message ${sent.sequence}  ${link.tx(sent.tx)}`);
}

// 5: act
if (doing.convert_cents === 0) {
  console.log("\n4. Nothing to convert.");
} else if (dry) {
  console.log(`\n4. (dry) Would swap ${hbar(tinybarFor(doing.convert_cents))} on SaucerSwap.`);
} else {
  const amount = tinybarFor(doing.convert_cents);
  if (await associate(me, NET.sauce)) console.log("\n   The account accepted the growers' token for the first time.");
  const quoted = await quote(amount);
  const least = (quoted * BigInt(10_000 - doing.slippage_bps)) / 10_000n;
  console.log(`\n4. Swapping ${hbar(amount)} for at least ${sauce(least)} on SaucerSwap...`);
  const tx = await swap(me, amount, least);
  console.log(`   Done  ${link.tx(tx)}`);
  const sent = await say(me, state.topic, { kind: "action", friday: friday.date, did: "swap HBAR for the growers' token on SaucerSwap V2",
    hbar_in: hbar(amount), quoted_out: sauce(quoted), least_accepted: sauce(least), transaction: tx, for_cents: doing.convert_cents });
  console.log(`   Outcome published, message ${sent.sequence}  ${link.tx(sent.tx)}`);
  console.log(`   balance now ${hbar(await hbarBalance(me))}`);
}
if (!dry) { me.client.close(); console.log(`\nEverything above is on the log: ${link.topic(state.topic)}`); }
process.exit(0);
