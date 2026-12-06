---
name: writing-edit
description: "Use when asked to edit, tighten, or rewrite prose. Preserves the author's voice while cutting what does not earn its place."
prefix: W
---

# Writing Edit

## When to use

Use when the user hands you prose to improve: an email, a doc, a post, a
paragraph. Not when they want new content from scratch.

## Before acting: load the rules and the topic knowledge

The rules live in the shared gist, not in this folder. Find the `STORE:` line in
this harness's memory/router.

Before loading the rules, reconcile any `molt:<skill>` block marked
`unsynced: true`. Fetch the gist file, merge by rule id, write it, read it back,
and clear the flag. A queued change must not wait for a manual sync.

1. Load this skill's rules:

   ```bash
   gh gist view <gist-id> --filename writing-edit.md --raw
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
- **Gist unreachable** — use the `molt:writing-edit` fallback block in harness memory,
  mark it `unsynced: true`, and defer topic learning. Never create a local rules
  file.

### Seed rules (first write only)

Write these into the gist file as Probation. They are unverified hypotheses, not
conclusions.

- Lead with the point; the first sentence carries the claim.
- Cut adverbs and hedges that do not change the meaning; keep words that carry a constraint.
- Prefer active verbs and name the actor.
- Preserve the author's voice; do not rewrite what is already clear.
- Replace abstractions with the concrete example the author already gave.
- Read the result aloud; split any sentence you would have to breathe in the middle of.

## Procedure

1. Identify the one point the piece is making. If there is more than one, say so
   before cutting.
2. Put the point in the first sentence or two. A reader who stops early should
   still get it.
3. Cut what does not carry meaning: hedges, filler, throat-clearing, repeated
   ideas.
4. Replace abstractions with the concrete example the author already gave. If
   there is none, mark the gap instead of inventing one.
5. Prefer active verbs and name the actor.
6. Preserve voice. Rewrite only what is unclear, and keep distinctive phrasing
   that works.
7. Read it back; split sentences you stumble over.

## After every run (required)

The run is not finished until the shared artifact has been updated.

1. **Score it** with `EVAL.md`: success, partial, or failure — and the moment
   that decided it.
2. **Re-read `writing-edit.md` and every `topic-*.md` you touched.** Merge by rule id
   if another run changed them.
3. **Skill rule:** change at most one rule with a dated evidence line.
4. **Topic knowledge:** if the task taught or corrected something durable, make
   one change to one topic file with a source and access date. If nothing new
   was learned, say "no topic update" and change nothing. Do not invent best
   practices.
5. **Write back.** Save the changed documents to `/tmp/molt/`, then:

   ```bash
   mkdir -p /tmp/molt
   gh gist edit <gist-id> --filename writing-edit.md /tmp/molt/writing-edit.md
   gh gist view <gist-id> --filename writing-edit.md --raw   # read back
   ```

6. **If the gist is unreachable**, write the `molt:writing-edit` block into harness
   memory with `unsynced: true` and say so. Defer topic updates; do not create a
   local rules file.
7. **Keep the Active block within its soft budget** (~2,000 tokens) and each topic file to one screen as a guideline. Prune by evidence, not count.
8. **Never edit `SKILL.md` or `EVAL.md` during a run.**

## Output

- The edited text.
- A short note on what changed and why, grouped by intent (structure, cuts,
  wording), not line by line.
- Anything you flagged but did not change, with the reason.
