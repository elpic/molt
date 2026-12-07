# Eval — code-review

Score the run before updating rules. A run succeeds when:

For every review:

- [ ] The author can act on every blocking comment without asking a follow-up.
- [ ] The verdict is explicit: approve, approve with nits, or request changes.

For a diff or PR:

- [ ] You tested or traced at least one path the change touches, or said why you
      could not.

For a repository audit:

- [ ] You ran the documented tests, linters, and generators, and reported what
      passed or drifted.
- [ ] You checked the upgrade path for every persisted name or format change.
- [ ] You checked the deploy path, including what is skipped on a non-release
      merge.
- [ ] You checked the docs and generated files against the code for stale names,
      counts, and versions.

If any box is unchecked, say which one and why in the evidence line.
