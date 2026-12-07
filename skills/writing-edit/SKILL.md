---
name: writing-edit
description: "Use when asked to edit, tighten, or rewrite prose. Preserves the author's voice while cutting what does not earn its place."
prefix: W
---

# Writing Edit

## When to use

Use when the user hands you prose to improve: an email, a doc, a post, a
paragraph. Not when they want new content from scratch.

## How this skill learns

This file is the general procedure. It does not change during a run. The variable
state lives in the store as `rules-<skill>.yml`; topic knowledge lives beside it.

Read `LEARNING.md` before acting and after every run.

### Seed rules (first write only)

Write these into the gist file as `probation`. They are unverified hypotheses, not
conclusions.

- Keep the author's odd word if it is precise; replace it if it is only decorative.
- Cut the sentence that explains why the previous sentence is true; the reader can usually infer it.
- If a paragraph has two points, split it; if a sentence has two verbs, check the subject.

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

## After every run

Read `LEARNING.md` and follow it. The run is not finished until the store has
been evaluated and, if warranted, updated once.

## Output

- The edited text.
- A short note on what changed and why, grouped by intent (structure, cuts,
  wording), not line by line.
- Anything you flagged but did not change, with the reason.
