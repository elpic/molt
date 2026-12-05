---
name: writing-edit
description: "Use when asked to edit, tighten, or rewrite prose. Preserves the author's voice while cutting what does not earn its place."
---

# Writing Edit

## When to use

Use when the user hands you prose to improve: an email, a doc, a post, a
paragraph. Not when they want new content from scratch.

## Before acting: load the rules

This skill's knowledge lives in the **rule store**, not in this folder. Open the
document keyed `writing-edit` (the default binding is `rules/writing-edit.md` in a private
`molt-state` repo; see `protocol/rule-store.md`).

- **Document exists** — follow **Active**, test **Probation**, ignore **Retired**.
- **Document missing** — create it from the seed rules below, all as
  **Probation**, and tell the user where you stored it.
- **No writable store** — say so and continue without rules. Never write the
  rules into a local file.

### Seed rules (first run only)

Copy these into an empty store document as Probation. They are unverified
hypotheses, not conclusions.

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

- The edited text.
- A short note on what changed and why, grouped by intent (structure, cuts,
  wording), not line by line.
- Anything you flagged but did not change, with the reason.
