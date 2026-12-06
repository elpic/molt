---
description: Explain what changed in the YAML store and why
disable-model-invocation: true
---

Explain the history of the molt store: $ARGUMENTS

1. Read the `STORE:` line from harness memory.
2. Run the history helper:

```bash
bash <pack>/scripts/gist-history.sh [skill] [--limit N] [--diff]
```

It clones the gist once into `~/.cache/molt/<id>`, pulls it on later runs, and prints one block per revision with the YAML diff for the skill files.

3. Read the diff and summarize the fields that moved:
   - `+ id:` added, `- id:` removed;
   - `status` changed;
   - `confidence` changed;
   - `rule`, `scope`, or `applies_to` refined;
   - `evidence` added, with the reason it gives;
   - topic entries added or changed in `topics.yml`.
4. If a commit message is empty because `gh gist edit` wrote it, say so and use the diff and evidence instead of inventing an intent.

Do not write to the gist. The gist keeps every revision; history is read-only.
