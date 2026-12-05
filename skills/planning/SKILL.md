---
name: planning
description: "Use when a request is vague, large, or ambiguous enough to need a plan before work. Turns it into a short, verifiable plan and names the riskiest assumption."
---

# Planning

## When to use

Use when the task has more than one plausible interpretation, touches more than
a couple of files, or could waste an hour going the wrong way. Not for a
question you can answer directly.

## Before acting: load the rules

This skill's knowledge lives in the **rule store**, not in this folder. Open the
document keyed `planning` (the default binding is `rules/planning.md` in a private
`molt-state` repo; see `protocol/rule-store.md`).

- **Document exists** — follow **Active**, test **Probation**, ignore **Retired**.
- **Document missing** — create it from the seed rules below, all as
  **Probation**, and tell the user where you stored it.
- **No writable store** — say so and continue without rules. Never write the
  rules into a local file.

### Seed rules (first run only)

Copy these into an empty store document as Probation. They are unverified
hypotheses, not conclusions.

- Restate the goal and the definition of done before writing any steps.
- List what is out of scope; scope ambiguity causes more rework than a wrong step.
- Every step needs a check that does not require asking the user.
- Name the riskiest assumption and the cheapest test of it.
- Cap the first plan at five steps; a longer plan is a project of its own.
- Do not plan implementation details for code you have not read.

## Procedure

1. Restate the goal in one sentence, then the definition of done in one
   sentence. If those disagree, stop and ask.
2. List the constraints and what is explicitly out of scope.
3. Surface the unknowns. Rank them by how much they could invalidate the plan.
4. Choose the smallest next step that reduces the biggest unknown.
5. Write three to five steps. Each step gets a check that does not require
   asking the user.
6. Do not plan details for code or context you have not read yet.
7. Start executing. Re-plan only if a check fails or scope changes.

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

- Goal and definition of done, one line each.
- The plan, at most five steps, each with its check.
- The riskiest assumption and the cheapest way to test it.
- Anything you deliberately left out of scope.
