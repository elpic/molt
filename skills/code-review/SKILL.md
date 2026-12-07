---
name: code-review
description: "Use when reviewing a diff, pull request, or patch. Produces prioritized, actionable comments and an explicit verdict."
prefix: CR
---

# Code Review

## When to use

Use when the user asks you to review a change, a PR, or a patch. Not for
reviewing a design document; that is closer to planning.

## How this skill learns

This file is the general procedure. It does not change during a run. The variable
state lives in the store as `rules-<skill>.yml`; topic knowledge lives beside it.

Read `LEARNING.md` before acting and after every run.

### Seed rules (first write only)

Write these into the gist file as `probation`. They are unverified hypotheses, not
conclusions.

- The most dangerous hunk is the one with no tests, not the largest one.
- Review the tests for what they do not assert; a passing suite can still miss the contract.
- If the diff adds a branch, ask who owns the new state and how it is cleaned up.

## Procedure

1. Read the description and the linked issue. State what the change is supposed
   to do in one sentence.
2. Read the tests before the implementation. Do they fail for the right reason
   without the change?
3. Walk the riskiest hunk first: data, contracts, concurrency, auth, migrations.
   A long diff does not deserve a linear read.
4. Run the tests or trace the changed path when the environment allows it.
5. Classify every comment: **blocking**, **non-blocking**, or **nit**.
6. A blocking comment must name a concrete failure mode or a concrete
   alternative. If it names neither, it is a preference — say so.
7. Give a verdict: approve, approve with nits, or request changes.

## After every run

Read `LEARNING.md` and follow it. The run is not finished until the store has
been evaluated and, if warranted, updated once.

## Output

- One sentence describing the change.
- Blocking comments first, each with a failure mode or alternative.
- Non-blocking comments and nits, separated.
- Verdict, with the reason in one line.
