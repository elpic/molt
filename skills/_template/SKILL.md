---
name: template
description: "Template for a new molt skill. Copy this folder, rename it, and rewrite both files. Do not use it on a task."
prefix: T
---

# Skill Template

> Copy `skills/_template/` to `skills/<name>/`. Keep the file names. Rewrite every
> section below. Delete this block.

## When to use

One or two sentences. Name the trigger, not the topic: "Use when the user asks
you to …". If it would fire on half of all tasks, it is too broad.

## How this skill learns

This file is the general procedure. It does not change during a run. The variable
state lives in the store as `rules-<skill>.yml`; topic knowledge lives beside it.

Read `LEARNING.md` before acting and after every run.

### Seed rules (first write only)

Write these into the gist file as `probation`. They are unverified hypotheses, not
conclusions.

- Add up to three hypotheses that are not already steps in the procedure.

## Procedure

1. First step, with a verifiable result.
2. Second step.
3. Third step. Keep the procedure under seven steps; if it needs more, the skill
   is probably two skills.

## After every run

Read `LEARNING.md` and follow it. The run is not finished until the store has
been evaluated and, if warranted, updated once.

## Output

What the skill returns, and what it deliberately omits.
