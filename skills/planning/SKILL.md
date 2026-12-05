---
name: planning
description: "Use when a request is vague, large, or ambiguous enough to need a plan before work. Turns it into a short, verifiable plan and names the riskiest assumption."
---

# Planning

## When to use

Use when the task has more than one plausible interpretation, touches more than
a couple of files, or could waste an hour going the wrong way. Not for a
question you can answer directly.

## Before acting: recall what this harness learned

Your harness loads its persistent memory at the start of the session. Find the
block named `molt:planning` there — in `CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, or
the harness's memory tool. That block is this skill's brain; there is no rules
file.

- **Block present** — follow **Active**, test **Probation**, ignore **Retired**.
- **Block absent** — write it from the seed rules below as **Probation**, then
  read it back to confirm the harness will retrieve it next session.
- **Memory not writable** — say so and continue without rules. Do not create a
  separate rules file.

### Seed rules (first memory write only)

Write these into the block as Probation. They are unverified hypotheses, not
conclusions.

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

The run is not finished until harness memory has been updated.

1. **Score it** with `EVAL.md`: success, partial, or failure — and the moment
   that decided it.
2. **Re-read the `molt:{skill}` block.** The harness may have refreshed memory
   since you loaded it.
3. **Change at most one thing.** Confirm, refine, add, or retire one rule with a
   dated evidence line. Not a batch.
4. **Write the block back in place.** Keep the markers and replace only the
   contents. Read it back to confirm the change is retrievable.
5. **Stay under 25 active rules.** At the cap, merge or retire before adding.
6. **Never create a `RULES.md` or a separate rules file.** This harness's memory
   is the artifact. A different harness learning different rules is expected
   and accepted.

If memory cannot be written, report the exact reason and propose the change in
chat; do not pretend it was saved.

## Output

- Goal and definition of done, one line each.
- The plan, at most five steps, each with its check.
- The riskiest assumption and the cheapest way to test it.
- Anything you deliberately left out of scope.
