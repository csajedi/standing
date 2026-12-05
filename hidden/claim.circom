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

include "circomlib/circuits/poseidon.circom";
include "circomlib/circuits/comparators.circom";

// The n children of a node, given one of them (`cur`), where it sits (`pos`), and the other
// n - 1 in order. Also holds `pos` to 0..n-1, because exactly one position must match it.
template Among(n) {
    signal input cur;
    signal input pos;
    signal input sib[n - 1];
    signal output node[n];

    component here[n];
    signal passed[n + 1];   // 1 from the position after pos onward
    signal own[n];
    signal before[n];
    signal after[n];
    passed[0] <== 0;
    for (var j = 0; j < n; j++) {
        here[j] = IsEqual();
        here[j].in[0] <== pos;
        here[j].in[1] <== j;
        passed[j + 1] <== passed[j] + here[j].out;

        own[j] <== here[j].out * cur;
        // Ahead of pos, child j is sibling j. Past it, child j is sibling j - 1.
        if (j < n - 1) {
            before[j] <== (1 - passed[j + 1]) * sib[j];
        } else {
            before[j] <== 0;
        }
        if (j > 0) {
            after[j] <== passed[j] * sib[j - 1];
        } else {
            after[j] <== 0;
        }
        node[j] <== own[j] + before[j] + after[j];
    }
    passed[n] === 1;
}

// The root of the tree in which the square (base, digits) is a leaf of 1, given its siblings.
template RootOver(D) {
    signal input base;
    signal input digits[D];
    signal input siblings[D][8];
    signal input baseSiblings[5];
    signal output root;

    component children[D];
    component hash[D];
    signal up[D + 1];
    up[D] <== 1;
    for (var level = D - 1; level >= 0; level--) {
        children[level] = Among(9);
        children[level].cur <== up[level + 1];
        children[level].pos <== digits[level];
        for (var k = 0; k < 8; k++) children[level].sib[k] <== siblings[level][k];
        hash[level] = Poseidon(9);
        for (var j = 0; j < 9; j++) hash[level].inputs[j] <== children[level].node[j];
        up[level] <== hash[level].out;
    }

    component top = Among(6);
    top.cur <== up[0];
    top.pos <== base;
    for (var k = 0; k < 5; k++) top.sib[k] <== baseSiblings[k];
    component over = Poseidon(6);
    for (var j = 0; j < 6; j++) over.inputs[j] <== top.node[j];
    root <== over.out;
}

template Claim(D, P) {
    signal input commitment;
    signal input ground;
    signal input account;
    signal input base;
    signal input region[P];
    signal input digits[D];
    signal input salt;
    signal input mine[D][8];
    signal input mineBase[5];
    signal input theirs[D][8];
    signal input theirsBase[5];
    signal output tag;

    // Nothing is claimed about the account. This only keeps it in the proof.
    signal carried;
    carried <== account * account;

    // The square is one of my plots.
    component my = RootOver(D);
    my.base <== base;
    for (var i = 0; i < D; i++) {
        my.digits[i] <== digits[i];
        for (var k = 0; k < 8; k++) my.siblings[i][k] <== mine[i][k];
    }
    for (var k = 0; k < 5; k++) my.baseSiblings[k] <== mineBase[k];
    component sealed = Poseidon(2);
    sealed.inputs[0] <== my.root;
    sealed.inputs[1] <== salt;
    sealed.out === commitment;

    // The same square is on the ground.
    component on = RootOver(D);
    on.base <== base;
    for (var i = 0; i < D; i++) {
        on.digits[i] <== digits[i];
        for (var k = 0; k < 8; k++) on.siblings[i][k] <== theirs[i][k];
    }
    for (var k = 0; k < 5; k++) on.baseSiblings[k] <== theirsBase[k];
    on.root === ground;

    // It lies in the region stated.
    for (var i = 0; i < P; i++) digits[i] === region[i];

    // The tag. Among holds base to 0..5 and each digit to 0..8, so the packing is one to one.
    var packed = base;
    for (var i = 0; i < D; i++) packed = packed * 9 + digits[i];
    component mark = Poseidon(2);
    mark.inputs[0] <== salt;
    mark.inputs[1] <== packed;
    tag <== mark.out;
}

component main {public [commitment, ground, account, base, region]} = Claim(10, 5);
