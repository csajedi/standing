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
import { buildPoseidon } from "circomlibjs";

// Everything for trees of one depth.
//   hash(xs)                   Poseidon of up to nine field elements
//   path(square)               [b, digits]
//   packed(b, digits)          one number
//   ground(paths)              { root, witness(b, digits) -> { siblings, baseSiblings, member } }
//   rootFrom(b, digits, w)     the root that this path and these siblings hash up to
export async function proofTrees(depth) {
  const poseidon = await buildPoseidon();
  const hash = (xs) => poseidon.F.toObject(poseidon(xs));

  // The hash of a node h levels above the leaves when none of its squares are in, and when all are.
  const NONE = [0n], ALL = [1n];
  for (let h = 1; h <= depth; h++) {
    NONE[h] = hash(Array(9).fill(NONE[h - 1]));
    ALL[h] = hash(Array(9).fill(ALL[h - 1]));
  }

  function path(square) {
    let n = BigInt(square);
    const digits = [];
    while (n >= 81n) {
      digits.unshift(Number(n % 9n));
      n /= 9n;
    }
    return [Number(n - 9n), digits];
  }

  function packed(b, digits) {
    return digits.reduce((n, d) => n * 9n + BigInt(d), BigInt(b));
  }

  function ground(paths) {
    // A cell is named by its base cell and digits, joined. `whole` cells are in the ground
    // entirely; `part` cells have something in the ground beneath them.
    const whole = new Set(), part = new Set();
    for (const [b, digits] of paths) {
      whole.add([b, ...digits].join());
      for (let i = 0; i < digits.length; i++) part.add([b, ...digits.slice(0, i)].join());
    }
    const seen = new Map();
    function node(cell) {
      const name = cell.join(), height = depth - (cell.length - 1);
      if (whole.has(name)) return ALL[height];
      if (!part.has(name)) return NONE[height];
      if (!seen.has(name)) seen.set(name, hash(Array.from({ length: 9 }, (_, d) => node([...cell, d]))));
      return seen.get(name);
    }
    const bases = Array.from({ length: 6 }, (_, b) => node([b]));

    // The eight siblings at each level of a square's path, coarsest first, and whether the
    // square is in the ground.
    function witness(b, digits) {
      const siblings = [];
      let cell = [b], covered = whole.has(String(b));
      for (let i = 0; i < depth; i++) {
        const height = depth - i - 1;
        const children = Array.from({ length: 9 }, (_, d) => (covered ? ALL[height] : node([...cell, d])));
        siblings.push(children.filter((_, d) => d !== digits[i]));
        cell = [...cell, digits[i]];
        covered ||= whole.has(cell.join());
      }
      return { siblings, baseSiblings: bases.filter((_, k) => k !== b), member: covered };
    }

    return { root: hash(bases), witness };
  }

  // Hash up from a leaf of 1, as the circuit does.
  function rootFrom(b, digits, w) {
    let up = 1n;
    for (let i = depth - 1; i >= 0; i--) up = hash(w.siblings[i].toSpliced(digits[i], 0, up));
    return hash(w.baseSiblings.toSpliced(b, 0, up));
  }

  return { hash, path, packed, ground, rootFrom };
}
