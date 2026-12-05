# Eval — commit-hygiene

Score the run before updating rules. A run succeeds when:

- [ ] The message describes only changes that are actually in the diff.
- [ ] The commit is one logical change.
- [ ] Nothing already pushed to a shared branch was rewritten.

If any box is unchecked, say which one and why in the evidence line.
