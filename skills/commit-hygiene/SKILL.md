---
name: commit-hygiene
description: "Use when staging changes or writing a git commit message. Produces atomic, reviewable commits without rewriting shared history."
---

# Commit Hygiene

## When to use

Use when the user asks you to commit, stage, split, or write a commit message —
and before any push that could rewrite shared history.

## Before acting: load the rules

The rules live in a shared GitHub gist, not in this folder. Find the `STORE:` line
in this harness's memory/router, then load this skill's file:

```bash
gh gist view <gist-id> --filename commit-hygiene.md --raw
```

- **File present** — follow **Active**, test **Probation**, ignore **Retired**.
- **File missing** — create it from the seed rules below as **Probation**.
- **Gist unreachable** — use the `molt:commit-hygiene` fallback block in harness memory.
  If it is marked `unsynced`, merge it back on the next reachable run. Never
  create a local rules file.

### Seed rules (first write only)

Write these into the gist file as Probation. They are unverified hypotheses, not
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

The run is not finished until the shared artifact has been updated.

1. **Score it** with `EVAL.md`: success, partial, or failure — and the moment
   that decided it.
2. **Re-read `commit-hygiene.md` from the gist.** Merge by rule id if another run
   changed it.
3. **Change at most one thing.** Confirm, refine, add, or retire one rule with a
   dated evidence line. Not a batch.
4. **Write it back.** Save the document to a temp file, then replace the gist
   file (use `--add` if the file does not exist yet):

   ```bash
   mkdir -p /tmp/molt
   gh gist edit <gist-id> --filename commit-hygiene.md /tmp/molt/commit-hygiene.md
   gh gist view <gist-id> --filename commit-hygiene.md --raw   # read back
   ```

5. **If the gist is unreachable**, write the `molt:commit-hygiene` block into harness
   memory with `unsynced: true` and say so. Do not create a local rules file.
6. **Stay under 25 active rules.** Merge or retire before adding.
7. **Never edit `SKILL.md` or `EVAL.md` during a run.**

## Output

- The commands you ran, or would run.
- The final message.
- What you intentionally left unstaged, and why.
