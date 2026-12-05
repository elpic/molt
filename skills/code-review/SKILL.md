---
name: code-review
description: "Use when reviewing a diff, pull request, or patch. Produces prioritized, actionable comments and an explicit verdict."
---

# Code Review

## When to use

Use when the user asks you to review a change, a PR, or a patch. Not for
reviewing a design document; that is closer to planning.

## Before acting: load the rules

The rules live in a shared GitHub gist, not in this folder. Find the `STORE:` line
in this harness's memory/router, then load this skill's file:

```bash
gh gist view <gist-id> --filename code-review.md --raw
```

- **File present** — follow **Active**, test **Probation**, ignore **Retired**.
- **File missing** — create it from the seed rules below as **Probation**.
- **Gist unreachable** — use the `molt:code-review` fallback block in harness memory.
  If it is marked `unsynced`, merge it back on the next reachable run. Never
  create a local rules file.

### Seed rules (first write only)

Write these into the gist file as Probation. They are unverified hypotheses, not
conclusions.

- Read the description, then the tests, then the diff.
- Every blocking comment names a concrete failure mode or a concrete alternative.
- Separate blocking issues from nits and label them.
- If you cannot state what the change does in one sentence, ask before reviewing line by line.
- Run the tests or trace at least one changed path when the environment allows it.
- Review the riskiest hunk first; a long diff does not deserve a linear read.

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

## After every run (required)

The run is not finished until the shared artifact has been updated.

1. **Score it** with `EVAL.md`: success, partial, or failure — and the moment
   that decided it.
2. **Re-read `code-review.md` from the gist.** Merge by rule id if another run
   changed it.
3. **Change at most one thing.** Confirm, refine, add, or retire one rule with a
   dated evidence line. Not a batch.
4. **Write it back.** Save the document to a temp file, then replace the gist
   file (use `--add` if the file does not exist yet):

   ```bash
   mkdir -p /tmp/molt
   gh gist edit <gist-id> --filename code-review.md /tmp/molt/code-review.md
   gh gist view <gist-id> --filename code-review.md --raw   # read back
   ```

5. **If the gist is unreachable**, write the `molt:code-review` block into harness
   memory with `unsynced: true` and say so. Do not create a local rules file.
6. **Stay under 25 active rules.** Merge or retire before adding.
7. **Never edit `SKILL.md` or `EVAL.md` during a run.**

## Output

- One sentence describing the change.
- Blocking comments first, each with a failure mode or alternative.
- Non-blocking comments and nits, separated.
- Verdict, with the reason in one line.
