---
name: commit-hygiene
description: "Use when staging changes or writing a git commit message. Produces atomic, reviewable commits without rewriting shared history."
prefix: CH
---

# Commit Hygiene

## When to use

Use when the user asks you to commit, stage, split, or write a commit message —
and before any push that could rewrite shared history.

## Before acting: load the rules and the topic knowledge

The rules live in the shared gist, not in this folder. Find the `STORE:` line in
this harness's memory/router.

Before loading the rules, reconcile any `molt:<skill>` block marked
`unsynced: true`. Fetch the gist file, merge by rule id, write it, read it back,
and clear the flag. A queued change must not wait for a manual sync.

1. Load this skill's rules:

   ```bash
   gh gist view <gist-id> --filename commit-hygiene.md --raw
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
- **Gist unreachable** — use the `molt:commit-hygiene` fallback block in harness memory,
  mark it `unsynced: true`, and defer topic learning. Never create a local rules
  file.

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
2. **Re-read `commit-hygiene.md` and every `topic-*.md` you touched.** Merge by rule id
   if another run changed them.
3. **Skill rule:** change at most one rule with a dated evidence line.
4. **Topic knowledge:** if the task taught or corrected something durable, make
   one change to one topic file with a source and access date. If nothing new
   was learned, say "no topic update" and change nothing. Do not invent best
   practices.
5. **Write back.** Save the changed documents to `/tmp/molt/`, then:

   ```bash
   mkdir -p /tmp/molt
   gh gist edit <gist-id> --filename commit-hygiene.md /tmp/molt/commit-hygiene.md
   gh gist view <gist-id> --filename commit-hygiene.md --raw   # read back
   ```

6. **If the gist is unreachable**, write the `molt:commit-hygiene` block into harness
   memory with `unsynced: true` and say so. Defer topic updates; do not create a
   local rules file.
7. **Keep the Active block within its soft budget** (~2,000 tokens) and each topic file to one screen as a guideline. Prune by evidence, not count.
8. **Never edit `SKILL.md` or `EVAL.md` during a run.**

## Output

- The commands you ran, or would run.
- The final message.
- What you intentionally left unstaged, and why.
