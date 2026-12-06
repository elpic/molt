---
description: Review one molt skill and propose confirm, refine, or retire changes
disable-model-invocation: true
---

Review the molt skill named by $ARGUMENTS.

1. Read the `STORE:` line, load `<skill>.md`, and load the topic files it touches.
2. Read `<pack>/skills/<skill>/EVAL.md` for the success criteria.
3. For each rule decide: confirm, refine, retire, or leave. Require a specific reason for every change.
4. Flag contradictions, rules with no evidence, rules that never applied, and Active content over the soft budget.
5. Show a compact proposed diff. Wait for approval before writing.
6. On approval: fetch, merge by rule id, write, read back, and report the result.

Do not change anything before approval. Never delete a rule: retire it with a reason.
