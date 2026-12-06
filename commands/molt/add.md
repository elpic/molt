---
description: Add one rule or topic to the molt store with evidence
disable-model-invocation: true
---

Add to the molt store: $ARGUMENTS

Interpret the target as `<skill> <rule text>`. If the rule text is missing, ask for it and stop.

Follow `protocol/artifact.md` and step 4 of `protocol/evolve.md`:

1. Read the `STORE:` line and the current `<skill>.md`.
2. If the file is missing, seed it from `<pack>/skills/<skill>/SKILL.md` first.
3. Merge by rule id and never drop an existing evidence line.
4. The new rule enters as Probation with a dated evidence line and a specific reason.
5. Write with `gh gist edit`, read the file back, and confirm the rule is present.
6. Report the rule id, its status, and the read-back result.

If the target starts with `topic `, write `topic-<slug>.md` with sources, dates, confidence, `review_after`, and a fit check. Add `index.md` only if it does not exist yet, with the table header, then add or update the row.
