---
name: code-review
description: "Use when reviewing a diff, pull request, or patch. Produces prioritized, actionable comments and an explicit verdict."
prefix: CR
---

# Code Review

## When to use

Use when the user asks you to review a change, a PR, or a patch. Not for
reviewing a design document; that is closer to planning.

## Before acting: load the rules and the topic knowledge

The rules live in the shared gist, not in this folder. Find the `STORE:` line in
this harness's memory/router.

Before loading the rules, reconcile any `molt:<skill>` block marked
`unsynced: true`. Fetch the gist file, merge by rule id, write it, read it back,
and clear the flag. A queued change must not wait for a manual sync.

1. Load this skill's rules:

   ```bash
   gh gist view <gist-id> --filename code-review.md --raw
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
- **Gist unreachable** — use the `molt:code-review` fallback block in harness memory,
  mark it `unsynced: true`, and defer topic learning. Never create a local rules
  file.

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
2. **Re-read `code-review.md` and every `topic-*.md` you touched.** Merge by rule id
   if another run changed them.
3. **Skill rule:** change at most one rule with a dated evidence line.
4. **Topic knowledge:** if the task taught or corrected something durable, make
   one change to one topic file with a source and access date. If nothing new
   was learned, say "no topic update" and change nothing. Do not invent best
   practices.
5. **Write back.** Save the changed documents to `/tmp/molt/`, then:

   ```bash
   mkdir -p /tmp/molt
   gh gist edit <gist-id> --filename code-review.md /tmp/molt/code-review.md
   gh gist view <gist-id> --filename code-review.md --raw   # read back
   ```

6. **If the gist is unreachable**, write the `molt:code-review` block into harness
   memory with `unsynced: true` and say so. Defer topic updates; do not create a
   local rules file.
7. **Keep the Active block within its soft budget** (~2,000 tokens) and each topic file to one screen as a guideline. Prune by evidence, not count.
8. **Never edit `SKILL.md` or `EVAL.md` during a run.**

## Output

- One sentence describing the change.
- Blocking comments first, each with a failure mode or alternative.
- Non-blocking comments and nits, separated.
- Verdict, with the reason in one line.
