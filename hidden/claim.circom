pragma circom 2.2.3;

// The hidden claim: one of my plots is on this ground.
//
// Public    commitment   Poseidon(root of my plots, salt), published once
//           ground       the proof root of the ground claimed against, from the watcher's record
//           account      who the claim was made for
//           base         the base cell of the region, 0..5
//           region[5]    the region's five digits, each 0..8
// Output    tag          Poseidon(salt, base * 9^10 + digits)
// Private   digits[10]   the plot's square
//           salt
//           the plot's siblings in my tree and in the ground's tree
//
// Statement
//   There is a square x under (base, region) such that x is in the set behind `commitment`
//   and x is in the set behind `ground`.
//
// What the tag does
//   The same plot under the same commitment always gives the same tag, whatever ground or
//   account the claim is made for. Two plots give two tags. So a second claim for one plot in
//   one week shows, and nothing links a tag to a square.
//
// What is not claimed
//   Nothing about `account`. It is carried so that a claim made for one account cannot be
//   shown as another's by whoever checks the account.
//
// Trees are as in tree.mjs: leaf 0 or 1, node = Poseidon of nine, root = Poseidon of six.

// Not written yet.
