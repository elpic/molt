---
name: template
description: "Template for a new molt skill. Copy this folder, rename it, and rewrite both files. Do not use it on a task."
---

# Skill Template

> Copy `skills/_template/` to `skills/<name>/`. Keep the file names. Rewrite every
> section below. Delete this block.

## When to use

One or two sentences. Name the trigger, not the topic: "Use when the user asks
you to …". If it would fire on half of all tasks, it is too broad.

## Before acting: load the rules

The rules live in a shared GitHub gist, not in this folder. Find the `STORE:` line
in this harness's memory/router, then load this skill's file:

```bash
gh gist view <gist-id> --filename _template.md --raw
```

- **File present** — follow **Active**, test **Probation**, ignore **Retired**.
- **File missing** — create it from the seed rules below as **Probation**.
- **Gist unreachable** — use the `molt:_template` fallback block in harness memory.
  If it is marked `unsynced`, merge it back on the next reachable run. Never
  create a local rules file.

### Seed rules (first write only)

Write these into the gist file as Probation. They are unverified hypotheses, not
conclusions.

- Replace this seed with a real rule, or leave the gist file empty.

## Procedure

1. First step, with a verifiable result.
2. Second step.
3. Third step. Keep the procedure under seven steps; if it needs more, the skill
   is probably two skills.

## After every run (required)

The run is not finished until the shared artifact has been updated.

1. **Score it** with `EVAL.md`: success, partial, or failure — and the moment
   that decided it.
2. **Re-read `_template.md` from the gist.** Merge by rule id if another run
   changed it.
3. **Change at most one thing.** Confirm, refine, add, or retire one rule with a
   dated evidence line. Not a batch.
4. **Write it back.** Save the document to a temp file, then replace the gist
   file (use `--add` if the file does not exist yet):

   ```bash
   mkdir -p /tmp/molt
   gh gist edit <gist-id> --filename _template.md /tmp/molt/_template.md
   gh gist view <gist-id> --filename _template.md --raw   # read back
   ```

5. **If the gist is unreachable**, write the `molt:_template` block into harness
   memory with `unsynced: true` and say so. Do not create a local rules file.
6. **Stay under 25 active rules.** Merge or retire before adding.
7. **Never edit `SKILL.md` or `EVAL.md` during a run.**

## Output

What the skill returns, and what it deliberately omits.
