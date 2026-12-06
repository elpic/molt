---
name: planning
description: "Use when a request is vague, large, or ambiguous enough to need a plan before work. Turns it into a short, verifiable plan and names the riskiest assumption."
prefix: P
---

# Planning

## When to use

Use when the task has more than one plausible interpretation, touches more than
a couple of files, or could waste an hour going the wrong way. Not for a
question you can answer directly.

## Before acting: load the rules and the topic knowledge

The rules live in the shared gist, not in this folder. Find the `STORE:` line in
this harness's memory/router.

Before loading the rules, reconcile any `molt:<skill>` block marked
`unsynced: true`. Fetch the gist file, merge by rule id, write it, read it back,
and clear the flag. A queued change must not wait for a manual sync.

1. Load this skill's rules:

   ```bash
   gh gist view <gist-id> --filename planning.md --raw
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
- **Gist unreachable** — use the `molt:planning` fallback block in harness memory,
  mark it `unsynced: true`, and defer topic learning. Never create a local rules
  file.

### Seed rules (first write only)

Write these into the gist file as Probation. They are unverified hypotheses, not
conclusions.

- Restate the goal and the definition of done before writing any steps.
- List what is out of scope; scope ambiguity causes more rework than a wrong step.
- Every step needs a check that does not require asking the user.
- Name the riskiest assumption and the cheapest test of it.
- Cap the first plan at five steps; a longer plan is a project of its own.
- Do not plan implementation details for code you have not read.

## Procedure

1. Restate the goal in one sentence, then the definition of done in one
   sentence. If those disagree, stop and ask.
2. List the constraints and what is explicitly out of scope.
3. Surface the unknowns. Rank them by how much they could invalidate the plan.
4. Choose the smallest next step that reduces the biggest unknown.
5. Write three to five steps. Each step gets a check that does not require
   asking the user.
6. Do not plan details for code or context you have not read yet.
7. Start executing. Re-plan only if a check fails or scope changes.

## After every run (required)

The run is not finished until the shared artifact has been updated.

1. **Score it** with `EVAL.md`: success, partial, or failure — and the moment
   that decided it.
2. **Re-read `planning.md` and every `topic-*.md` you touched.** Merge by rule id
   if another run changed them.
3. **Skill rule:** change at most one rule with a dated evidence line.
4. **Topic knowledge:** if the task taught or corrected something durable, make
   one change to one topic file with a source and access date. If nothing new
   was learned, say "no topic update" and change nothing. Do not invent best
   practices.
5. **Write back.** Save the changed documents to `/tmp/molt/`, then:

   ```bash
   mkdir -p /tmp/molt
   gh gist edit <gist-id> --filename planning.md /tmp/molt/planning.md
   gh gist view <gist-id> --filename planning.md --raw   # read back
   ```

6. **If the gist is unreachable**, write the `molt:planning` block into harness
   memory with `unsynced: true` and say so. Defer topic updates; do not create a
   local rules file.
7. **Keep the Active block within its soft budget** (~2,000 tokens) and each topic file to one screen as a guideline. Prune by evidence, not count.
8. **Never edit `SKILL.md` or `EVAL.md` during a run.**

## Output

- Goal and definition of done, one line each.
- The plan, at most five steps, each with its check.
- The riskiest assumption and the cheapest way to test it.
- Anything you deliberately left out of scope.
