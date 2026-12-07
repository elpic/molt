---
description: Remove seeded or learned rules from the store, optionally reseeding
disable-model-invocation: true
---

Clear part of the molt store: $ARGUMENTS

Interpret the target as one of:

- `skill <name>` — remove `rules-<name>.yml`
- `topic <slug>` — remove `topic-<slug>.md`, its entry in `topics.yml`, and `topics.yml` itself when it was the last topic
- `all` — remove every `rules-<skill>.yml` and `topic-*.md`, and `topics.yml` when it exists. Keep `molt.md`.
- `seeds` — remove only files whose rules are all `probation` and whose evidence notes all start with `seed:`

If the scope is missing or ambiguous, list what is there and ask. Never guess before a destructive step.

Before removing anything:

1. Read `STORE:` from harness memory and confirm the backend back to the user.
2. List the files that will be removed and the ones that will stay.
3. Require an explicit confirmation in the same turn. If the user already gave one and the scope is unambiguous, proceed.

Then, for each file:

```bash
bash <pack>/scripts/store.sh delete <file>
```

Afterwards:

1. Read the file list back and confirm the removals persisted.
2. Say that a versioned backend keeps a revision per write, so nothing is lost: history still holds the removed rules, and `git revert` on a clone restores them. A plain directory backend has no history; say so explicitly.
3. If the user asked to reseed, run `bash <pack>/scripts/seed-store.sh` and report which files came back as `probation`.

Never delete the store itself, and never remove a file you have not listed first.
