---
description: Explain what changed in the YAML store and why
disable-model-invocation: true
---

Explain the history of the molt store: $ARGUMENTS

1. Read the `STORE:` line from harness memory.
2. Run the history command:

```bash
bash <pack>/scripts/store.sh history [skill] [--limit N] [--diff]
```

The client prints one block per revision with the YAML diff for the skill files. It reads gist history from a local clone in `~/.cache/molt`, a directory backend from its git repository, and a custom backend from whatever it reports.

3. Read the diff and summarize the fields that moved:
   - `+ id:` added, `- id:` removed;
   - `status` changed;
   - `confidence` changed;
   - `rule`, `scope`, or `applies_to` refined;
   - `evidence` added, with the reason it gives;
   - topic entries added or changed in `topics.yml`.
4. If a commit message is empty because a store write created it, say so and use the diff and evidence instead of inventing an intent.

Do not write to the gist. The gist keeps every revision; history is read-only.
