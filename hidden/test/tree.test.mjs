// The proof root: a function of the set of squares, and nothing else.
import assert from "node:assert/strict";
import fs from "node:fs";
import test from "node:test";
import { proofTrees } from "../tree.mjs";

const P07 = 36764744538n; // O4805315303
const FRIDAYS = new URL("../../out/fridays.json", import.meta.url);
const GOLDEN = new URL("../../tests/golden/first_draft.json", import.meta.url);

test("a square's path is its base cell and its ten digits", async () => {
  const T = await proofTrees(10);
  assert.deepEqual(T.path(P07), [1, [4, 8, 0, 5, 3, 1, 5, 3, 0, 3]]);
  assert.equal(T.packed(1, [4, 8, 0, 5, 3, 1, 5, 3, 0, 3]), P07 - 9n * 9n ** 10n);
});

test("the root depends on the set and not on the order", async () => {
  const T = await proofTrees(10);
  const a = T.ground([P07, P07 + 1n, P07 + 2n].map(T.path));
  const b = T.ground([P07 + 2n, P07, P07 + 1n, P07].map(T.path));
  assert.equal(a.root, b.root);
});

test("one square fewer is a different root", async () => {
  const T = await proofTrees(10);
  assert.notEqual(T.ground([P07, P07 + 1n].map(T.path)).root, T.ground([P07].map(T.path)).root);
});

test("a coarse cell stands for every square under it", async () => {
  const T = await proofTrees(10);
  const parent = P07 / 9n; // the level-9 cell over P07
  const nine = Array.from({ length: 9 }, (_, d) => parent * 9n + BigInt(d));
  assert.equal(T.ground([parent].map(T.path)).root, T.ground(nine.map(T.path)).root);
});

test("a square in the ground hashes up to the root, and one outside does not", async () => {
  const T = await proofTrees(10);
  const g = T.ground([P07, P07 + 1n].map(T.path));
  const [b, digits] = T.path(P07);
  const inside = g.witness(b, digits);
  assert.equal(inside.member, true);
  assert.equal(T.rootFrom(b, digits, inside), g.root);
  const [b2, digits2] = T.path(P07 + 2n);
  const outside = g.witness(b2, digits2);
  assert.equal(outside.member, false);
  assert.notEqual(T.rootFrom(b2, digits2, outside), g.root);
});

test("the replay's proof roots are the first draft's", { skip: !fs.existsSync(FRIDAYS) && "run replay/run.py first" }, async () => {
  const { depth, fridays } = JSON.parse(fs.readFileSync(FRIDAYS, "utf8"));
  const golden = JSON.parse(fs.readFileSync(GOLDEN, "utf8")).fridays;
  const T = await proofTrees(depth);
  assert.equal(fridays.length, golden.length);
  fridays.forEach((friday, i) => {
    assert.equal(friday.date, golden[i].date);
    for (const which of ["standing", "undisputed"]) {
      assert.equal(T.ground(friday[which].map(T.path)).root.toString(), golden[i][which].proof_root, `${friday.date} ${which}`);
    }
  });
});
