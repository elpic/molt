---
name: template
description: "Template for a new molt skill. Copy this folder, rename it, and rewrite both files. Do not use it on a task."
prefix: T
---

# Skill Template

> Copy `skills/_template/` to `skills/<name>/`. Keep the file names. Rewrite every
> section below. Delete this block.

## When to use

One or two sentences. Name the trigger, not the topic: "Use when the user asks
you to …". If it would fire on half of all tasks, it is too broad.

## Before acting: load the rules and the topic knowledge

The rules live in the shared gist, not in this folder. Find the `STORE:` line in
this harness's memory/router.

Before loading the rules, reconcile any `molt:<skill>` block marked
`unsynced: true`. Fetch the gist file, merge by rule id, write it, read it back,
and clear the flag. A queued change must not wait for a manual sync.

1. Load this skill's rules:

   ```bash
   gh gist view <gist-id> --filename _template.md --raw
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
- **Gist unreachable** — use the `molt:_template` fallback block in harness memory,
  mark it `unsynced: true`, and defer topic learning. Never create a local rules
  file.

### Seed rules (first write only)

Write these into the gist file as Probation. They are unverified hypotheses, not
conclusions.

- Add up to three hypotheses that are not already steps in the procedure.

## Procedure

1. First step, with a verifiable result.
2. Second step.
3. Third step. Keep the procedure under seven steps; if it needs more, the skill
   is probably two skills.

## After every run (required)

The run is not finished until the shared artifact has been updated.

1. **Score it** with `EVAL.md`: success, partial, or failure — and the moment
   that decided it.
2. **Re-read `_template.md` and every `topic-*.md` you touched.** Merge by rule id
   if another run changed them.
3. **Skill rule:** change at most one rule with a dated evidence line.
4. **Topic knowledge:** if the task taught or corrected something durable, make
   one change to one topic file with a source and access date. If nothing new
   was learned, say "no topic update" and change nothing. Do not invent best
   practices.
5. **Write back.** Save the changed documents to `/tmp/molt/`, then:

   ```bash
   mkdir -p /tmp/molt
   gh gist edit <gist-id> --filename _template.md /tmp/molt/_template.md
   gh gist view <gist-id> --filename _template.md --raw   # read back
   ```

6. **If the gist is unreachable**, write the `molt:_template` block into harness
   memory with `unsynced: true` and say so. Defer topic updates; do not create a
   local rules file.
7. **Keep the Active block within its soft budget** (~2,000 tokens) and each topic file to one screen as a guideline. Prune by evidence, not count.
8. **Never edit `SKILL.md` or `EVAL.md` during a run.**

## Output

What the skill returns, and what it deliberately omits.
