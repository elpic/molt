---
description: Remove seeded or learned rules from the store, optionally reseeding
disable-model-invocation: true
---

Clear part of the molt store: $ARGUMENTS

Interpret the target as one of:

- `skill <name>` — remove `<name>.md`
- `topic <slug>` — remove `topic-<slug>.md` and its row in `index.md`
- `all` — remove every `<skill>.md` and `topic-*.md`, and reset `index.md`
- `seeds` — remove only files that still contain nothing but seed evidence

If the scope is missing or ambiguous, list what is there and ask. Never guess
before a destructive step.

Before removing anything:

1. Read `STORE:` from harness memory and confirm the id back to the user.
2. List the files that will be removed and the ones that will stay.
3. Require an explicit confirmation in the same turn. If the user already gave
   one and the scope is unambiguous, proceed.

Then, for each file:

```bash
gh gist edit <id> --remove <file>
```

For `topic`, also remove the matching row from `index.md`. For `all`, rewrite
`index.md` to its header:

```markdown
# Topic index

| Topic | File | Confidence | Updated | Review after |
|---|---|---|---|---|
```

Afterwards:

1. Read the file list back and confirm the removals persisted.
2. Say that the gist keeps a revision per write, so nothing is lost: history
   still holds the removed rules, and `git revert` on a clone restores them.
3. If the user asked to reseed, run `bash <pack>/scripts/seed-store.sh` and
   report which files came back as Probation.

Never delete the gist itself, and never remove a file you have not listed first.
