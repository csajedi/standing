// Making one hidden claim, and checking one.
//
// Owns
//   The grower's commitment, the inputs to a claim, and the calls into the prover.
//
// Public values of a claim, in the order the prover gives them
//   0      tag
//   1      commitment
//   2      ground       the proof root claimed against
//   3      account
//   4      base
//   5..9   region
//
// Invariants
//   - A claim can be made exactly when the plot is in the ground and in the stated region.
//   - The tag depends on the salt and the square only.
//   - Checking needs the public values, the proof and the checking key. Nothing private.
import fs from "node:fs";
import { fileURLToPath } from "node:url";
import * as snarkjs from "snarkjs";

export const DEPTH = 10;
export const REGION = 5;

// Where setup.sh leaves what the prover needs, relative to hidden/.
export const FILES = { wasm: "build/claim_js/claim.wasm", zkey: "build/claim.zkey", vkey: "build/vkey.json" };
const file = (name) => fileURLToPath(new URL(FILES[name], import.meta.url));

// Thrown when a plot is not in the ground it is claimed against.
export class NoClaim extends Error {}

// A grower with these plots and this salt.
//   commitment                       what the grower publishes once
//   tag(square)                      the tag that plot's claims will carry
//   input(square, ground, account)   { member, signals }: whether a claim can be made, and
//                                    what the prover is given
export function grower(trees, squares, salt) {
  salt = BigInt(salt);
  const plots = trees.ground(squares.map(trees.path));
  const commitment = trees.hash([plots.root, salt]);
  const text = (x) => x.toString();

  function tag(square) {
    return trees.hash([salt, trees.packed(...trees.path(square))]);
  }

  function input(square, ground, account) {
    const [b, digits] = trees.path(square);
    const mine = plots.witness(b, digits), theirs = ground.witness(b, digits);
    return {
      member: mine.member && theirs.member,
      signals: {
        commitment: text(commitment), ground: text(ground.root), account: text(BigInt(account)),
        base: text(b), region: digits.slice(0, REGION).map(text),
        digits: digits.map(text), salt: text(salt),
        mine: mine.siblings.map((row) => row.map(text)), mineBase: mine.baseSiblings.map(text),
        theirs: theirs.siblings.map((row) => row.map(text)), theirsBase: theirs.baseSiblings.map(text),
      },
    };
  }

  return { commitment, tag, input };
}

// Prove from raw signals. Rejects if the statement is false. For tests that try to cheat.
export async function prove(signals) {
  // The prover prints the failed line of the circuit itself. Keep that out of our output.
  const { log, error } = console;
  console.log = console.error = () => {};
  try {
    return await snarkjs.plonk.fullProve(signals, file("wasm"), file("zkey"));
  } finally {
    console.log = log;
    console.error = error;
  }
}

// Make a claim: { publicSignals, proof }. Throws NoClaim if the plot is not in the ground.
export async function claim(me, square, ground, account) {
  const { member, signals } = me.input(square, ground, account);
  if (!member) throw new NoClaim("that plot is not on this ground, or is not one of the grower's");
  return prove(signals);
}

// Whether a claim checks.
let key;
export async function check(publicSignals, proof) {
  key ??= JSON.parse(fs.readFileSync(file("vkey"), "utf8"));
  return snarkjs.plonk.verify(key, publicSignals, proof);
}

// The public values by name: { tag, commitment, ground, account, base, region }.
export function read(publicSignals) {
  const [tag, commitment, ground, account, base, ...region] = publicSignals;
  return { tag: BigInt(tag), commitment: BigInt(commitment), ground: BigInt(ground), account: BigInt(account),
    base: Number(base), region: region.slice(0, REGION).map(Number) };
}

// The prover keeps worker threads that would hold the process open. Call this when finished.
export async function done() {
  await globalThis.curve_bn128?.terminate();
}
