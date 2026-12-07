---
name: planning
description: "Use when a request is vague, large, or ambiguous enough to need a plan before work. Turns it into a short, verifiable plan and names the riskiest assumption."
prefix: P
---

# Planning

## When to use

Use when the task has more than one plausible interpretation, touches more than
a couple of files, or could waste an hour going the wrong way. Not for a
question you can answer directly.

## How this skill learns

This file is the general procedure. It does not change during a run. The variable
state lives in the store as `rules-<skill>.yml`; topic knowledge lives beside it.

Read `LEARNING.md` before acting and after every run.

### Seed rules (first write only)

Write these into the gist file as `probation`. They are unverified hypotheses, not
conclusions.

- When two plans are close, choose the one whose failure is cheaper to detect.
- A plan that cannot be paused after the first step is a bet, not a plan.
- Estimate in checks, not hours; a check is the only unit you can verify.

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

## After every run

Read `LEARNING.md` and follow it. The run is not finished until the store has
been evaluated and, if warranted, updated once.

## Output

- Goal and definition of done, one line each.
- The plan, at most five steps, each with its check.
- The riskiest assumption and the cheapest way to test it.
- Anything you deliberately left out of scope.
