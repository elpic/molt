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

## Before acting: load the rules

This skill's knowledge lives in the **rule store**, not in this folder. Open the
document keyed `_template` (the default binding is `rules/_template.md` in a private
`molt-state` repo; see `protocol/rule-store.md`).

- **Document exists** — follow **Active**, test **Probation**, ignore **Retired**.
- **Document missing** — create it from the seed rules below, all as
  **Probation**, and tell the user where you stored it.
- **No writable store** — say so and continue without rules. Never write the
  rules into a local file.

### Seed rules (first run only)

Copy these into an empty store document as Probation. They are unverified
hypotheses, not conclusions.

- Replace this seed with a real rule, or leave the store document empty.

## Procedure

1. First step, with a verifiable result.
2. Second step.
3. Third step. Keep the procedure under seven steps; if it needs more, the skill
   is probably two skills.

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

What the skill returns, and what it deliberately omits.
