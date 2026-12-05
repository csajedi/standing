// The hidden claim: what must hold and what must fail. Slow: each claim takes about 25 s.
// Needs build/ from setup.sh.
import assert from "node:assert/strict";
import fs from "node:fs";
import test, { after } from "node:test";
import { DEPTH, FILES, NoClaim, check, claim, done, grower, prove, read } from "../claim.mjs";
import { proofTrees } from "../tree.mjs";

const built = fs.existsSync(new URL(`../${FILES.zkey}`, import.meta.url));
const opts = { skip: !built && "run hidden/setup.sh first" };

const P07 = 36764744538n; // in region O48053
const MINE = [P07, P07 + 1n];
const ON_THE_GROUND = [P07, P07 + 1n, P07 + 5n];
const SALT = 123456789n;
const ACCOUNT = 0x1111111111111111111111111111111111111111n;
const OTHER_ACCOUNT = 0x2222222222222222222222222222222222222222n;

const T = await proofTrees(DEPTH);
const me = grower(T, MINE, SALT);
const ground = T.ground(ON_THE_GROUND.map(T.path));
let first; // the claim for P07, reused by later tests

after(done);

test("a plot on the ground makes a claim that checks", opts, async () => {
  first = await claim(me, P07, ground, ACCOUNT);
  assert.equal(await check(first.publicSignals, first.proof), true);
  const pub = read(first.publicSignals);
  assert.equal(pub.tag, me.tag(P07));
  assert.equal(pub.commitment, me.commitment);
  assert.equal(pub.ground, ground.root);
  assert.equal(pub.account, ACCOUNT);
  assert.deepEqual([pub.base, pub.region], [1, [4, 8, 0, 5, 3]]);
});

test("the same plot claimed again gives the same tag and a different proof", opts, async () => {
  const again = await claim(me, P07, ground, ACCOUNT);
  assert.equal(await check(again.publicSignals, again.proof), true);
  assert.equal(read(again.publicSignals).tag, read(first.publicSignals).tag);
  assert.notDeepEqual(again.proof, first.proof);
});

test("the tag does not depend on the account, and two plots give two tags", opts, async () => {
  const other = await claim(me, P07, ground, OTHER_ACCOUNT);
  assert.equal(read(other.publicSignals).tag, read(first.publicSignals).tag);
  assert.equal(read(other.publicSignals).account, OTHER_ACCOUNT);
  assert.notEqual(me.tag(P07 + 1n), me.tag(P07));
});

test("a plot that is not on the ground cannot claim", opts, async () => {
  const cleared = T.ground([P07 + 1n, P07 + 5n].map(T.path));
  await assert.rejects(claim(me, P07, cleared, ACCOUNT), NoClaim);
  // and the prover itself refuses, not only our check before it
  await assert.rejects(prove(me.input(P07, cleared, ACCOUNT).signals));
});

test("a square that is on the ground but is not mine cannot claim", opts, async () => {
  const notMine = me.input(P07 + 5n, ground, ACCOUNT);
  await assert.rejects(prove(notMine.signals));
});

test("a claim cannot name a region its plot is not in", opts, async () => {
  const lie = me.input(P07, ground, ACCOUNT).signals;
  lie.region = [...lie.region];
  lie.region[4] = String((Number(lie.region[4]) + 1) % 9);
  await assert.rejects(prove(lie));
});

test("a claim shown with any public value changed is rejected", opts, async () => {
  for (const i of [0, 1, 2, 3, 4, 9]) {
    const changed = [...first.publicSignals];
    changed[i] = i >= 4 ? String((Number(changed[i]) + 1) % (i === 4 ? 6 : 9)) : (BigInt(changed[i]) + 1n).toString();
    assert.equal(await check(changed, first.proof), false, `public value ${i}`);
  }
});
