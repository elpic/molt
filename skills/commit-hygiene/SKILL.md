---
name: commit-hygiene
description: "Use when staging changes or writing a git commit message. Produces atomic, reviewable commits without rewriting shared history."
prefix: CH
---

# Commit Hygiene

## When to use

Use when the user asks you to commit, stage, split, or write a commit message —
and before any push that could rewrite shared history.

## How this skill learns

This file is the general procedure. It does not change during a run. The variable
state lives in the store as `rules-<skill>.yml`; topic knowledge lives beside it.

Read `LEARNING.md` before acting and after every run.

### Seed rules (first write only)

Write these into the gist file as `probation`. They are unverified hypotheses, not
conclusions.

- If the message needs an "and", the change is probably two commits.
- If the title is hard to write, the change is not atomic yet.
- Reverting the commit should be a single, safe operation; if it is not, split it.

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

## After every run

Read `LEARNING.md` and follow it. The run is not finished until the store has
been evaluated and, if warranted, updated once.

## Output

- The commands you ran, or would run.
- The final message.
- What you intentionally left unstaged, and why.
