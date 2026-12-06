---
description: Merge unsynced molt fallback blocks into the gist. Runs automatically at session start; use this to force it.
disable-model-invocation: true
---

Reconcile the molt fallback queue now, without waiting for the next session start.

1. Find every `molt:<skill>` block in harness memory marked `unsynced: true`.
2. For each block, read the gist file and merge by rule id, keeping every evidence line.
3. Write the merged file, then read it back.
4. Mark the block `unsynced: false` or remove it.
5. Report what merged, what failed, and anything still queued.

Never drop evidence and never overwrite a newer gist rule. If the gist is unreachable, say so and leave the queue intact.
