---
description: Show the store's revision history and explain what changed and why
disable-model-invocation: true
---

Show the history of the molt store: $ARGUMENTS

The store is a gist, and a gist is a git repository, so every write is a revision. Read it, do not change it.

1. Find the `STORE:` line in harness memory. If there is none, say so and stop.
2. Run the history helper, with the scope you were given:

   ```bash
   bash <pack>/scripts/gist-history.sh [skill] [--limit N] [--diff]
   ```

3. Report, per revision, oldest last:
   - the revision and when it was written;
   - which `<skill>.md` changed;
   - which rule ids were added, refined, confirmed, or retired, with the
     confidence before and after;
   - the **evidence line** that justified it. That line is the answer to "why did
     this change".
4. If a revision has an empty message, say the message was not recorded and rely
   on the diff and the evidence lines. Do not invent an intent.

Do not edit the gist, and do not summarize a revision you did not read.

If the clone fails, report the error and stop. Do not guess at history.
