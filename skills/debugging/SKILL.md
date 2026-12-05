---
name: debugging
description: "Use when something fails and the cause is not obvious. Reproduces the failure, isolates it, tests one hypothesis at a time, and leaves a regression test."
---

# Debugging

## When to use

Use when a build, test, request, or command fails and the cause is not visible
from the error alone. Not for a typo you can already see.

## Before acting: load the rules

The rules live in a shared GitHub gist, not in this folder. Find the `STORE:` line
in this harness's memory/router, then load this skill's file:

```bash
gh gist view <gist-id> --filename debugging.md --raw
```

- **File present** — follow **Active**, test **Probation**, ignore **Retired**.
- **File missing** — create it from the seed rules below as **Probation**.
- **Gist unreachable** — use the `molt:debugging` fallback block in harness memory.
  If it is marked `unsynced`, merge it back on the next reachable run. Never
  create a local rules file.

### Seed rules (first write only)

Write these into the gist file as Probation. They are unverified hypotheses, not
conclusions.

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

The run is not finished until the shared artifact has been updated.

1. **Score it** with `EVAL.md`: success, partial, or failure — and the moment
   that decided it.
2. **Re-read `debugging.md` from the gist.** Merge by rule id if another run
   changed it.
3. **Change at most one thing.** Confirm, refine, add, or retire one rule with a
   dated evidence line. Not a batch.
4. **Write it back.** Save the document to a temp file, then replace the gist
   file (use `--add` if the file does not exist yet):

   ```bash
   mkdir -p /tmp/molt
   gh gist edit <gist-id> --filename debugging.md /tmp/molt/debugging.md
   gh gist view <gist-id> --filename debugging.md --raw   # read back
   ```

5. **If the gist is unreachable**, write the `molt:debugging` block into harness
   memory with `unsynced: true` and say so. Do not create a local rules file.
6. **Stay under 25 active rules.** Merge or retire before adding.
7. **Never edit `SKILL.md` or `EVAL.md` during a run.**

## Output

- The reproduction command.
- The cause in one sentence, distinguished from the symptom.
- The fix, and why it addresses the cause.
- The regression test, or why one is not possible.
