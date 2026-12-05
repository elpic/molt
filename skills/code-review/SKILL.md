---
name: code-review
description: "Use when reviewing a diff, pull request, or patch. Produces prioritized, actionable comments and an explicit verdict."
---

# Code Review

## When to use

Use when the user asks you to review a change, a PR, or a patch. Not for
reviewing a design document; that is closer to planning.

## Before acting: load the rules

This skill's knowledge lives in the **rule store**, not in this folder. Open the
document keyed `code-review` (the default binding is `rules/code-review.md` in a private
`molt-state` repo; see `protocol/rule-store.md`).

- **Document exists** — follow **Active**, test **Probation**, ignore **Retired**.
- **Document missing** — create it from the seed rules below, all as
  **Probation**, and tell the user where you stored it.
- **No writable store** — say so and continue without rules. Never write the
  rules into a local file.

### Seed rules (first run only)

Copy these into an empty store document as Probation. They are unverified
hypotheses, not conclusions.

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

- One sentence describing the change.
- Blocking comments first, each with a failure mode or alternative.
- Non-blocking comments and nits, separated.
- Verdict, with the reason in one line.
