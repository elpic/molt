---
description: Merge unsynced molt fallback blocks into the YAML store. Runs automatically at session start; use this to force it.
disable-model-invocation: true
---

Reconcile the molt fallback queue now, without waiting for the next session start.

1. Find every `molt:<skill>` block in harness memory marked `unsynced: true`. The block holds YAML: `unsynced`, `updated`, and a `rules` list.
2. For each block, read `rules-<skill>.yml` from the gist.
3. Merge by rule id:
   - keep every evidence item;
   - keep the later confirmation date;
   - keep the higher confidence only when the memory block has a dated observation that supports it;
   - add a rule that exists only in the block as `probation`;
   - keep a retirement only when the block records a reason.
4. Write the merged YAML, then read it back.
5. Set `unsynced: false` in the block, or remove the block when it adds nothing.
6. Report what merged, what failed, and anything still queued.

Never drop evidence and never overwrite a newer gist rule. If the gist is unreachable, say so and leave the queue intact. Do not create a local rules file.
