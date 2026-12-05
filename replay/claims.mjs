// The grower's hidden claims for the replay's fourteen Fridays.
//
//   cd hidden && node ../replay/claims.mjs       (after hidden/setup.sh and replay/run.py)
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

throw new Error("not written yet");
