---
name: template
description: "Template for a new molt skill. Copy this folder, rename it, and rewrite both files. Do not use it on a task."
---

# Skill Template

> Copy `skills/_template/` to `skills/<name>/`. Keep the file names. Rewrite every
> section below. Delete this block.

## When to use

One or two sentences. Name the trigger, not the topic: "Use when the user asks
you to …". If it would fire on half of all tasks, it is too broad.

## Before acting: recall what this harness learned

Your harness loads its persistent memory at the start of the session. Find the
block named `molt:_template` there — in `CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, or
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

- Replace this seed with a real rule, or leave the block empty.

## Procedure

1. First step, with a verifiable result.
2. Second step.
3. Third step. Keep the procedure under seven steps; if it needs more, the skill
   is probably two skills.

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

What the skill returns, and what it deliberately omits.
