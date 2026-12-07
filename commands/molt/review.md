---
description: Review one molt skill and propose confirm, refine, or retire changes
disable-model-invocation: true
---

Review the molt skill named by $ARGUMENTS.

1. Read the `STORE:` line, load `rules-<skill>.yml`, and load the topic files it touches from `topics.yml`.
2. Read `<pack>/skills/<skill>/EVAL.md` and `LEARNING.md` for the success criteria and the learning loop.
3. For each rule decide: confirm, refine, retire, or leave. Require a specific reason for every change.
4. Check `evals/suites/<skill>.yaml`: does a case cover each rule whose behavior matters? A rule without a case is an untested instruction. Propose the missing case in the diff.
5. Flag contradictions, rules with no evidence, rules whose `applies_to` no longer matches, and Active content over the soft budget.
6. Show a compact proposed diff, including the new or changed cases. Wait for approval before writing.
7. On approval, apply the change to the YAML:
   - **confirm**: raise `confidence` by 0.05 and append an evidence item with today's date;
   - **refine**: narrow `rule`, `scope`, or `applies_to`;
   - **retire**: set `status: retired` and add `retired: { date, reason, replaced_by }`;
   - **leave**: no change.
8. Fetch, merge by rule id, write, read back, and report the result, including which cases now cover the changed rules.

Do not change anything before approval. Never delete a rule: retire it with a reason. Keep the YAML valid: two-space indent, one mapping per rule, single-quoted text when it contains `:` or `#`.
