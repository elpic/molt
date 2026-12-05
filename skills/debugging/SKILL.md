---
name: debugging
description: "Use when something fails and the cause is not obvious. Reproduces the failure, isolates it, tests one hypothesis at a time, and leaves a regression test."
---

# Debugging

## When to use

Use when a build, test, request, or command fails and the cause is not visible
from the error alone. Not for a typo you can already see.

## Before acting: load the rules

This skill's knowledge lives in the **rule store**, not in this folder. Open the
document keyed `debugging` (the default binding is `rules/debugging.md` in a private
`molt-state` repo; see `protocol/rule-store.md`).

- **Document exists** — follow **Active**, test **Probation**, ignore **Retired**.
- **Document missing** — create it from the seed rules below, all as
  **Probation**, and tell the user where you stored it.
- **No writable store** — say so and continue without rules. Never write the
  rules into a local file.

### Seed rules (first run only)

Copy these into an empty store document as Probation. They are unverified
hypotheses, not conclusions.

- Reproduce the failure before changing anything.
- Read the full error and stack trace before forming a hypothesis.
- Change one variable per experiment; state the prediction before running it.
- Add a regression test that fails without the fix.
- Bisect the history before adding logging when the regression is not in the current diff.
- Delete suspected code before guarding it; fewer paths are easier to trust.

## Procedure

1. Reproduce with the smallest command and the exact input. A failure you cannot
   trigger is not yet a bug you can fix.
2. Read the whole error and stack trace before forming a hypothesis.
3. Find the boundary: last known good, first known bad. Use history, input, or a
   bisect.
4. State the hypothesis and the prediction, then change **one** variable. Record
   the result, even when it disproves you.
5. Remove the cause, not the symptom. Prefer deleting a path over guarding it.
6. Add a regression test that fails without the fix and passes with it.
7. Re-run the original reproduction and the surrounding suite.

## After every run (required)

The run is not finished until the rule store has been considered.

1. **Score it** with `EVAL.md`: success, partial, or failure — and the moment
   that decided it.
2. **Re-read the document.** Another harness may have changed it since you
   loaded it.
3. **Change at most one thing.** Confirm, refine, add, or retire one rule with a
   dated evidence line. Not a batch.
4. **Write it back to the store** and update `updated:` (plus a revision note if
   the store keeps history).
5. **Stay under 25 active rules.** At the cap, merge or retire before adding.
6. **Never edit `SKILL.md` or `EVAL.md` during a run, and never copy the rules
   into a local file.** The store is the only home for knowledge.

If the store is unreachable, report the exact reason and propose the change in
chat; do not pretend it was saved.

## Output

- The reproduction command.
- The cause in one sentence, distinguished from the symptom.
- The fix, and why it addresses the cause.
- The regression test, or why one is not possible.
