---
name: debugging
description: "Use when something fails and the cause is not obvious. Reproduces the failure, isolates it, tests one hypothesis at a time, and leaves a regression test."
prefix: D
---

# Debugging

## When to use

Use when a build, test, request, or command fails and the cause is not visible
from the error alone. Not for a typo you can already see.

## How this skill learns

This file is the general procedure. It does not change during a run. The variable
state lives in the store as `rules-<skill>.yml`; topic knowledge lives beside it.

Read `LEARNING.md` before acting and after every run.

### Seed rules (first write only)

Write these into the gist file as `probation`. They are unverified hypotheses, not
conclusions.

- If the failure disappears when you observe it, suspect timing or state, not a logic error.
- When the stack trace points into a library, check the caller's contract before the library's code.
- A bug that needs two changes to reproduce is usually in their interaction; isolate the boundary between them.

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

## After every run

Read `LEARNING.md` and follow it. The run is not finished until the store has
been evaluated and, if warranted, updated once.

## Output

- The reproduction command.
- The cause in one sentence, distinguished from the symptom.
- The fix, and why it addresses the cause.
- The regression test, or why one is not possible.
