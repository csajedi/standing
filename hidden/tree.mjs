// The proof root of some ground, and a square's path in it.
//
// Owns
//   The Poseidon tree over squares. It has the same shape as burin's own tree over the same
//   squares, with a hash that is cheap to check inside a proof.
//
// Encodings
//   square     burin's number, (9 + b) * 9^depth + d. Ground may also list coarser cells,
//              which stand for every square under them (burin's compact form).
//   path       [b, digits]: the base cell 0..5 and one digit 0..8 per level, coarsest first
//   packed     b * 9^depth + d, as one number. This is what goes into a tag.
//   leaf       1 if the square is in the ground, 0 if not
//   node       Poseidon of its nine children
//   root       Poseidon of the six base cells
//
// Invariants
//   - The root depends on the set of squares and nothing else.
//   - A node whose squares are all in the ground, or all out, has a hash that depends only on
//     its height, so most of a real tree is never visited.
//   - For a square in the ground, hashing up its path from a leaf of 1 gives the root.
//
// The root is not burin's line. The two are tied only by being built from the same squares
// (THEORY.md, section 5).

// Everything for trees of one depth.
//   hash(xs)                   Poseidon of up to nine field elements
//   path(square)               [b, digits]
//   packed(b, digits)          one number
//   ground(squares)            { root, witness(b, digits) -> { siblings, baseSiblings, member } }
//   rootFrom(b, digits, w)     the root that this path and these siblings hash up to
export async function proofTrees(depth) {
  throw new Error("not written yet");
}
