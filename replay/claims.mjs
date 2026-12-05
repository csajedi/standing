// The grower's hidden claims for the replay's fourteen Fridays.
//
//   node replay/claims.mjs       (after hidden/setup.sh and replay/run.py)
//
// Reads out/fridays.json. The grower commits once to its ten plots. Each Friday, for each plot,
// it claims against undisputed ground, and failing that against standing ground:
//   a claim against undisputed ground   paid
//   against standing ground only        held
//   no claim                            nothing to show
// A claim stays good while the root it was made against is unchanged, so one is made again only
// when the watcher publishes a new root.
//
// Writes out/claims.json: the commitment, and for each Friday both proof roots and, for each
// plot, the tag, which ground the claim is against, whether it was reused, and its size and time.
// Checks as it goes that each claim agrees with the status the replay gave that plot.
//
// Claims are made in JOBS processes at once (3 unless set), each taking every JOBS-th plot. The
// grower's salt is kept in out/grower_secret.json, so the processes and later runs share one
// commitment and the same tags. out/ is not committed.
import { spawn } from "node:child_process";
import crypto from "node:crypto";
import fs from "node:fs";
import { fileURLToPath } from "node:url";
import { DEPTH, NoClaim, check, claim, done, grower, read } from "../hidden/claim.mjs";
import { proofTrees } from "../hidden/tree.mjs";

const out = (name) => fileURLToPath(new URL(`../out/${name}`, import.meta.url));
// Who the claims are made for. A made-up account: the word "grower" as bytes.
const ACCOUNT = BigInt(process.env.ACCOUNT ?? "0x000000000000000000000000000067726f776572");
const AGAINST = { paid: "undisputed", held: "standing", stopped: null };

const raw = fs.readFileSync(out("fridays.json"));
const inputs = crypto.createHash("sha256").update(raw).digest("hex");
const { depth, plots, fridays } = JSON.parse(raw);
if (depth !== DEPTH) throw new Error(`out/fridays.json is at depth ${depth}; the circuit is built for ${DEPTH}`);

const [part, parts] = process.argv.slice(2).map(Number);
if (Number.isInteger(part)) await work(part, parts);
else await lead(Number(process.env.JOBS ?? 3));
await done();

// Start the workers, wait for them, and put their parts together.
async function lead(jobs) {
  if (!fs.existsSync(out("grower_secret.json"))) {
    const salt = "0x" + crypto.randomBytes(31).toString("hex");
    fs.writeFileSync(out("grower_secret.json"), JSON.stringify({ salt }), { mode: 0o600 });
  }
  const started = performance.now();
  const me = fileURLToPath(import.meta.url);
  const codes = await Promise.all(Array.from({ length: jobs }, (_, k) => new Promise((resolve) => {
    spawn(process.execPath, [me, String(k), String(jobs)], { stdio: "inherit" }).on("exit", resolve);
  })));
  if (codes.some((code) => code !== 0)) throw new Error(`a worker failed (exit codes ${codes.join(", ")})`);

  const pieces = Array.from({ length: jobs }, (_, k) => JSON.parse(fs.readFileSync(out(`claims.part${k}.json`), "utf8")));
  if (pieces.some((piece) => piece.inputs !== inputs || piece.commitment !== pieces[0].commitment)) {
    throw new Error("the workers' parts are from different runs");
  }
  const whole = {
    inputs, depth, account: pieces[0].account, commitment: pieces[0].commitment,
    made: pieces.reduce((n, piece) => n + piece.made, 0),
    reused: pieces.reduce((n, piece) => n + piece.reused, 0),
    seconds: Math.round((performance.now() - started) / 100) / 10,
    fridays: fridays.map((friday, w) => ({
      date: friday.date,
      proof_roots: pieces[0].fridays[w].proof_roots,
      // Plot i went to worker i mod jobs, as that worker's (i div jobs)-th plot.
      plots: plots.map((_, i) => pieces[i % jobs].fridays[w].plots[Math.floor(i / jobs)]),
    })),
  };
  fs.writeFileSync(out("claims.json"), JSON.stringify(whole));
  for (let k = 0; k < jobs; k++) fs.unlinkSync(out(`claims.part${k}.json`));
  console.log(`${whole.made} claims made and checked, ${whole.reused} reused, in ${whole.seconds} s over ${jobs} processes`);
}

// One worker: every `jobs`-th plot, through all the Fridays.
async function work(k, jobs) {
  const salt = BigInt(JSON.parse(fs.readFileSync(out("grower_secret.json"), "utf8")).salt);
  const trees = await proofTrees(depth);
  const me = grower(trees, plots.map((plot) => plot.square), salt);
  const mine = plots.filter((_, i) => i % jobs === k);
  const kept = new Map(); // plot, ground and root -> what was measured when that claim was made
  const report = { inputs, depth, account: "0x" + ACCOUNT.toString(16).padStart(40, "0"), commitment: me.commitment.toString(),
    made: 0, reused: 0, fridays: [] };
  const started = performance.now();

  for (const friday of fridays) {
    const grounds = {
      undisputed: trees.ground(friday.undisputed.map(trees.path)),
      standing: trees.ground(friday.standing.map(trees.path)),
    };
    const row = { date: friday.date, plots: [],
      proof_roots: { standing: grounds.standing.root.toString(), undisputed: grounds.undisputed.root.toString() } };

    for (const plot of mine) {
      const entry = { id: plot.id, tag: me.tag(plot.square).toString(), against: null, reused: false };
      for (const name of ["undisputed", "standing"]) {
        const ground = grounds[name];
        const key = `${plot.id} ${name} ${ground.root}`;
        if (kept.has(key)) {
          Object.assign(entry, kept.get(key), { against: name, reused: true });
          report.reused++;
          break;
        }
        const before = performance.now();
        let made;
        try {
          made = await claim(me, plot.square, ground, ACCOUNT);
        } catch (err) {
          if (err instanceof NoClaim) continue; // not on this ground; try the next
          throw err;
        }
        const seconds = (performance.now() - before) / 1000;
        const checking = performance.now();
        const shown = read(made.publicSignals);
        const good = await check(made.publicSignals, made.proof);
        if (!good || shown.tag.toString() !== entry.tag || shown.ground !== ground.root) {
          throw new Error(`${friday.date} ${plot.id}: the claim against ${name} ground did not check`);
        }
        const measured = { bytes: JSON.stringify(made.proof).length, seconds: Math.round(seconds * 100) / 100,
          check_ms: Math.round(performance.now() - checking) };
        kept.set(key, measured);
        Object.assign(entry, measured, { against: name });
        report.made++;
        break;
      }
      const status = friday.statuses[plot.id];
      if (entry.against !== AGAINST[status]) {
        throw new Error(`${friday.date} ${plot.id}: claimed against ${entry.against} ground, but the replay says ${status}`);
      }
      row.plots.push(entry);
    }
    report.fridays.push(row);
    const marks = row.plots.map((p) => `${p.id}:${p.against ? p.against[0] + (p.reused ? "." : "*") : "--"}`).join(" ");
    console.log(`[${k}] ${friday.date}  ${marks}   ${report.made} made, ${Math.round((performance.now() - started) / 1000)} s`);
  }
  fs.writeFileSync(out(`claims.part${k}.json`), JSON.stringify(report));
}
