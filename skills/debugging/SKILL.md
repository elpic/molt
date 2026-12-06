---
name: debugging
description: "Use when something fails and the cause is not obvious. Reproduces the failure, isolates it, tests one hypothesis at a time, and leaves a regression test."
prefix: D
---

# Debugging

## When to use

Use when a build, test, request, or command fails and the cause is not visible
from the error alone. Not for a typo you can already see.

## Before acting: load the rules and the topic knowledge

The rules live in the shared gist, not in this folder. Find the `STORE:` line in
this harness's memory/router.

Before loading the rules, reconcile any `molt:<skill>` block marked
`unsynced: true`. Fetch the gist file, merge by rule id, write it, read it back,
and clear the flag. A queued change must not wait for a manual sync.

1. Load this skill's rules:

   ```bash
   gh gist view <gist-id> --filename debugging.md --raw
   ```

2. Read the topic index and load the `topic-*.md` files the task touches:

   ```bash
   gh gist view <gist-id> --filename index.md --raw
   ```

3. If a central topic is missing or thin, research it before acting: 1–3 primary
   sources, then write `topic-<slug>.md` with sources, dates, confidence, and
   `review_after`. Add it to `index.md`. Mark unverified claims as hypotheses.
4. Apply the rules and the practices, and run the topic's **fit check**. If a
   pattern does not fit the codebase or scale, say why instead of forcing it.

- **Skill file present** — follow **Active**, test **Probation**, ignore
  **Retired**.
- **Skill file missing** — create it from the seed rules below as **Probation**.
- **Gist unreachable** — use the `molt:debugging` fallback block in harness memory,
  mark it `unsynced: true`, and defer topic learning. Never create a local rules
  file.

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
2. **Re-read `debugging.md` and every `topic-*.md` you touched.** Merge by rule id
   if another run changed them.
3. **Skill rule:** change at most one rule with a dated evidence line.
4. **Topic knowledge:** if the task taught or corrected something durable, make
   one change to one topic file with a source and access date. If nothing new
   was learned, say "no topic update" and change nothing. Do not invent best
   practices.
5. **Write back.** Save the changed documents to `/tmp/molt/`, then:

   ```bash
   mkdir -p /tmp/molt
   gh gist edit <gist-id> --filename debugging.md /tmp/molt/debugging.md
   gh gist view <gist-id> --filename debugging.md --raw   # read back
   ```

6. **If the gist is unreachable**, write the `molt:debugging` block into harness
   memory with `unsynced: true` and say so. Defer topic updates; do not create a
   local rules file.
7. **Keep the Active block within its soft budget** (~2,000 tokens) and each topic file to one screen as a guideline. Prune by evidence, not count.
8. **Never edit `SKILL.md` or `EVAL.md` during a run.**

## Output

- The reproduction command.
- The cause in one sentence, distinguished from the symptom.
- The fix, and why it addresses the cause.
- The regression test, or why one is not possible.
