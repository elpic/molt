---
description: Reconcile the molt store — prune files it does not need, then merge unsynced fallback blocks into the gist. Runs automatically at session start; use this to force it.
disable-model-invocation: true
---

Reconcile the molt store now, without waiting for the next session start.

1. Read `STORE:` from harness memory. If there is no store, say so and stop.
2. Prune files the store does not need: `bash <pack>/scripts/prune-store.sh --store <id>`.
   The expected set is closed — `<skill>.md` for every skill in the pack,
   `topic-*.md`, and `index.md` only while topics exist. A `README.md`, an empty
   `index.md`, or a stray export is removed. The gist keeps a revision per
   write, so a prune is reversible.
3. Find every `molt:<skill>` block in harness memory marked `unsynced: true`.
4. For each block, read the gist file and merge by rule id, keeping every evidence line.
5. Write the merged file, then read it back.
6. Mark the block `unsynced: false` or remove it.
7. List the gist files once more and confirm the set is still closed.
8. Report what pruned, what merged, what failed, and anything still queued.

Never drop evidence and never overwrite a newer gist rule. If the gist is unreachable, say so, leave the queue intact, and prune nothing.
