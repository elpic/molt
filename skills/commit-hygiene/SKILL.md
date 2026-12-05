---
name: commit-hygiene
description: "Use when staging changes or writing a git commit message. Produces atomic, reviewable commits without rewriting shared history."
---

# Commit Hygiene

## When to use

Use when the user asks you to commit, stage, split, or write a commit message —
and before any push that could rewrite shared history.

## Before acting: recall what this harness learned

Your harness loads its persistent memory at the start of the session. Find the
block named `molt:commit-hygiene` there — in `CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, or
the harness's memory tool. That block is this skill's brain; there is no rules
file.

- **Block present** — follow **Active**, test **Probation**, ignore **Retired**.
- **Block absent** — write it from the seed rules below as **Probation**, then
  read it back to confirm the harness will retrieve it next session.
- **Memory not writable** — say so and continue without rules. Do not create a
  separate rules file.

### Seed rules (first memory write only)

Write these into the block as Probation. They are unverified hypotheses, not
conclusions.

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

The run is not finished until harness memory has been updated.

1. **Score it** with `EVAL.md`: success, partial, or failure — and the moment
   that decided it.
2. **Re-read the `molt:{skill}` block.** The harness may have refreshed memory
   since you loaded it.
3. **Change at most one thing.** Confirm, refine, add, or retire one rule with a
   dated evidence line. Not a batch.
4. **Write the block back in place.** Keep the markers and replace only the
   contents. Read it back to confirm the change is retrievable.
5. **Stay under 25 active rules.** At the cap, merge or retire before adding.
6. **Never create a `RULES.md` or a separate rules file.** This harness's memory
   is the artifact. A different harness learning different rules is expected
   and accepted.

If memory cannot be written, report the exact reason and propose the change in
chat; do not pretend it was saved.

## Output

- The commands you ran, or would run.
- The final message.
- What you intentionally left unstaged, and why.
