---
name: research-brief
description: "Use when asked for research, a comparison, or a briefing. Produces a short, sourced brief that separates evidence from inference."
prefix: RB
---

# Research Brief

## When to use

Use when the user wants to understand a topic, compare options, or make a
decision from sources. Not for a quick fact you already know.

## Before acting: load the rules and the topic knowledge

The rules live in the shared gist, not in this folder. Find the `STORE:` line in
this harness's memory/router.

Before loading the rules, reconcile any `molt:<skill>` block marked
`unsynced: true`. Fetch the gist file, merge by rule id, write it, read it back,
and clear the flag. A queued change must not wait for a manual sync.

1. Load this skill's rules:

   ```bash
   gh gist view <gist-id> --filename research-brief.md --raw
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
- **Gist unreachable** — use the `molt:research-brief` fallback block in harness memory,
  mark it `unsynced: true`, and defer topic learning. Never create a local rules
  file.

### Seed rules (first write only)

Write these into the gist file as Probation. They are unverified hypotheses, not
conclusions.

- Every factual claim has a source and an access date.
- Separate what the sources say from what you infer; label inference.
- Prefer primary sources; name the primary behind any secondary.
- State the strongest counter-evidence and a confidence level.
- Do not cite a source you have not opened.
- Cap the brief at 800 words unless the user asks for depth.

## Procedure

1. Frame the question in one sentence, and state what is out of scope.
2. Gather primary sources first. Record the access date as you open each one.
3. Extract claims, not impressions. Keep the link beside the claim.
4. Separate what the sources say from what you infer. Label inference.
5. State the strongest counter-evidence and the confidence you assign.
6. Cut to the requested length without dropping sources.
7. If a claim cannot be sourced, remove it or mark it as unverified.

## After every run (required)

The run is not finished until the shared artifact has been updated.

1. **Score it** with `EVAL.md`: success, partial, or failure — and the moment
   that decided it.
2. **Re-read `research-brief.md` and every `topic-*.md` you touched.** Merge by rule id
   if another run changed them.
3. **Skill rule:** change at most one rule with a dated evidence line.
4. **Topic knowledge:** if the task taught or corrected something durable, make
   one change to one topic file with a source and access date. If nothing new
   was learned, say "no topic update" and change nothing. Do not invent best
   practices.
5. **Write back.** Save the changed documents to `/tmp/molt/`, then:

   ```bash
   mkdir -p /tmp/molt
   gh gist edit <gist-id> --filename research-brief.md /tmp/molt/research-brief.md
   gh gist view <gist-id> --filename research-brief.md --raw   # read back
   ```

6. **If the gist is unreachable**, write the `molt:research-brief` block into harness
   memory with `unsynced: true` and say so. Defer topic updates; do not create a
   local rules file.
7. **Keep the Active block within its soft budget** (~2,000 tokens) and each topic file to one screen as a guideline. Prune by evidence, not count.
8. **Never edit `SKILL.md` or `EVAL.md` during a run.**

## Output

- Question and scope.
- What the sources say, each claim with its link and access date.
- What you infer, labelled as inference.
- Counter-evidence and confidence.
- Sources list.
