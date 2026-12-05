---
name: commit-hygiene
description: "Use when staging changes or writing a git commit message. Produces atomic, reviewable commits without rewriting shared history."
---

# Commit Hygiene

## When to use

Use when the user asks you to commit, stage, split, or write a commit message —
and before any push that could rewrite shared history.

## Before acting: load the rules

This skill's knowledge lives in the **rule store**, not in this folder. Open the
document keyed `commit-hygiene` (the default binding is `rules/commit-hygiene.md` in a private
`molt-state` repo; see `protocol/rule-store.md`).

- **Document exists** — follow **Active**, test **Probation**, ignore **Retired**.
- **Document missing** — create it from the seed rules below, all as
  **Probation**, and tell the user where you stored it.
- **No writable store** — say so and continue without rules. Never write the
  rules into a local file.

### Seed rules (first run only)

Copy these into an empty store document as Probation. They are unverified
hypotheses, not conclusions.

- Read `git diff --staged` and `git diff` before writing the message.
- One logical change per commit; split with `git add -p`.
- Use `type(scope): imperative summary`, under 72 characters.
- Never use `git commit --no-verify`.
- Never amend or force-push history already on a shared branch.
- Put the why in the body; keep the title scannable.

## Procedure

1. Inspect: `git status --short`, `git diff`, `git diff --staged`. Read before
   writing a word about the changes.
2. Choose the atomic unit. One logical change per commit. If the staged diff
   spans unrelated concerns, unstage and split it.
3. Stage deliberately with `git add -p` or explicit paths. Never `git add .` on a
   tree with unrelated edits.
4. Write `type(scope): imperative summary` on line one, then a body that explains
   why the change exists.
5. Verify with `git show --stat HEAD` and reread the message out of context.
6. Never rewrite history that is already on a shared branch; add a commit.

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

- The commands you ran, or would run.
- The final message.
- What you intentionally left unstaged, and why.
