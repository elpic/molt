---
description: Score whether the store is evolving and whether its rules and topics are healthy
disable-model-invocation: true
---

Evaluate the molt store: $ARGUMENTS

Run the evaluator from the pack:

```bash
python3 <pack>/scripts/eval_store.py $ARGUMENTS
```

It needs PyYAML. If the import fails, run it with:

```bash
uv run --no-project --with pyyaml python <pack>/scripts/eval_store.py $ARGUMENTS
```

It reads through `store.sh`, so a gist, a directory, and a custom backend all
work. It never writes.

1. Read the table: per skill, rule counts, add/retire/evidence deltas in the
   window, confidence change, and the state (`evolving`, `stagnant`, `decaying`,
   `new`, `unknown`, `unseeded`).
2. Read the topic rows: `ok`, `overdue`, `missing file`, `not indexed`.
3. Read the health lines. They are rule-level facts: missing evidence, an active
   rule below 0.30 confidence, a seed with no dated observation, a retirement
   without a reason, stale evidence, or an active block over the soft budget.
4. State the verdict. If skills are stuck, name them and propose **one** concrete
   evidence-backed update for the first one.
5. `--strict` exits non-zero on a stuck skill or a health failure. Use it in a
   periodic check, not on every session.
6. `--json` returns the same data for a script.

Do not change the store from this command. If the user wants the proposed update
written, point at `/molt/review` or `/molt/add`.
