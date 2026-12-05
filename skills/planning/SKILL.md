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

The rules live in a shared GitHub gist, not in this folder. Find the `STORE:` line
in this harness's memory/router, then load this skill's file:

```bash
gh gist view <gist-id> --filename planning.md --raw
```

- **File present** — follow **Active**, test **Probation**, ignore **Retired**.
- **File missing** — create it from the seed rules below as **Probation**.
- **Gist unreachable** — use the `molt:planning` fallback block in harness memory.
  If it is marked `unsynced`, merge it back on the next reachable run. Never
  create a local rules file.

### Seed rules (first write only)

Write these into the gist file as Probation. They are unverified hypotheses, not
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

The run is not finished until the shared artifact has been updated.

1. **Score it** with `EVAL.md`: success, partial, or failure — and the moment
   that decided it.
2. **Re-read `planning.md` from the gist.** Merge by rule id if another run
   changed it.
3. **Change at most one thing.** Confirm, refine, add, or retire one rule with a
   dated evidence line. Not a batch.
4. **Write it back.** Save the document to a temp file, then replace the gist
   file (use `--add` if the file does not exist yet):

   ```bash
   mkdir -p /tmp/molt
   gh gist edit <gist-id> --filename planning.md /tmp/molt/planning.md
   gh gist view <gist-id> --filename planning.md --raw   # read back
   ```

5. **If the gist is unreachable**, write the `molt:planning` block into harness
   memory with `unsynced: true` and say so. Do not create a local rules file.
6. **Stay under 25 active rules.** Merge or retire before adding.
7. **Never edit `SKILL.md` or `EVAL.md` during a run.**

## Output

- Goal and definition of done, one line each.
- The plan, at most five steps, each with its check.
- The riskiest assumption and the cheapest way to test it.
- Anything you deliberately left out of scope.
