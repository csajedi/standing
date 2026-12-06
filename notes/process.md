# How this repository was made

- **There was a first draft.** From 3 to 5 December we built this as a run of prototypes in a
  folder that was never under version control. On the evening of 5 December we set it down and
  started again here.
- **This is the second draft.** It is written fresh, in four passes: theory, architecture, a
  skeleton with failing tests, then code. The first draft is read while writing and nothing of
  ours is copied from it. Two things do come across: the public data it fetched, and its
  results, which are the fixed values this draft has to reproduce.
- **What the first draft taught us** is in [notes/first-draft.md](notes/first-draft.md).
- **How AI was used.** Cameron Sajedi set the idea (paying growers for forest still standing, on
  real Alto Mayo data), chose and cut the scope, turned down two earlier directions, and wrote
  burin, the library underneath. The documents and code here were written with Claude Code,
  Anthropic's coding agent, under that direction. The commit history shows the work at the
  times it was done.

The design is in [THEORY.md](../THEORY.md) and [ARCHITECTURE.md](../ARCHITECTURE.md). What the rewrite changed, and that it matches the first draft bit for bit, is in [second-draft.md](second-draft.md).
