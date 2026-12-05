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

export const DEPTH = 10;
export const REGION = 5;

// Where setup.sh leaves what the prover needs, relative to hidden/.
export const FILES = { wasm: "build/claim_js/claim.wasm", zkey: "build/claim.zkey", vkey: "build/vkey.json" };

// Thrown when a plot is not in the ground it is claimed against.
export class NoClaim extends Error {}

// A grower with these plots and this salt.
//   commitment                       what the grower publishes once
//   tag(square)                      the tag that plot's claims will carry
//   input(square, ground, account)   { member, signals }: whether a claim can be made, and
//                                    what the prover is given
export function grower(trees, squares, salt) {
  throw new Error("not written yet");
}

// Prove from raw signals. Rejects if the statement is false. For tests that try to cheat.
export async function prove(signals) {
  throw new Error("not written yet");
}

// Make a claim: { publicSignals, proof }. Throws NoClaim if the plot is not in the ground.
export async function claim(me, square, ground, account) {
  throw new Error("not written yet");
}

// Whether a claim checks.
export async function check(publicSignals, proof) {
  throw new Error("not written yet");
}

// The public values by name: { tag, commitment, ground, account, base, region }.
export function read(publicSignals) {
  throw new Error("not written yet");
}
