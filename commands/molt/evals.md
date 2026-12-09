---
description: Run the YAML behavior evals through promptfoo and compare pass rates
disable-model-invocation: true
---

Run the molt behavior evals: $ARGUMENTS

```bash
bash <pack>/scripts/run-evals.sh $ARGUMENTS
```

The cases live in `evals/suites/<skill>.yaml`. Each case provides an input and
the expected output as assertions:

```yaml
- description: 'reproduces before proposing a fix'
  vars:
    skill: debugging
    input: |
      The checkout test fails once in twenty runs...
  assert:
    - type: icontains
      value: reproduc
```

1. Run the suite. It needs Node (`npx`) and a signed-in OpenCode model.
2. For local cases and checker overrides, run
   `bash <pack>/scripts/run-evals.sh --local`. They live in `~/.molt-local/evals`
   and keep their own history.
3. Read the result table and the history line it appends to
   `evals/history.jsonl`. The history is how evolution becomes visible: the same
   cases run against different prompts produce comparable pass rates.
4. To compare against a released prompt, set the ref:
   `MOLT_PROMPT_REF=v0.7.0 bash <pack>/scripts/run-evals.sh`.
5. To run against the live store rules, set `MOLT_EVAL_WITH_STORE=1`.
6. A failing case is a finding, not a reason to loosen the assertion. Name the
   prompt or rule that should change; do not edit the case to make it pass
   unless the expectation itself was wrong.

`python3 <pack>/scripts/test_eval_suites.py` validates the YAML without calling
a model. Every skill needs at least two cases; start from `_template.yaml`.

When a run adds or refines a behavioral rule, add a case that fails without it.
The nightly Behavior Evals workflow runs the latest tag as a baseline and the
working tree as the current prompt, then fails only on a regression. It needs
the `OPENCODE_CLIENT_ID` secret; the model comes from `MOLT_EVAL_MODEL`.

Adding a case is one YAML entry; no script change.
