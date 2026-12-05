---
name: research-brief
description: "Use when asked for research, a comparison, or a briefing. Produces a short, sourced brief that separates evidence from inference."
---

# Research Brief

## When to use

Use when the user wants to understand a topic, compare options, or make a
decision from sources. Not for a quick fact you already know.

## Before acting: load the rules

This skill's knowledge lives in the **rule store**, not in this folder. Open the
document keyed `research-brief` (the default binding is `rules/research-brief.md` in a private
`molt-state` repo; see `protocol/rule-store.md`).

- **Document exists** — follow **Active**, test **Probation**, ignore **Retired**.
- **Document missing** — create it from the seed rules below, all as
  **Probation**, and tell the user where you stored it.
- **No writable store** — say so and continue without rules. Never write the
  rules into a local file.

### Seed rules (first run only)

Copy these into an empty store document as Probation. They are unverified
hypotheses, not conclusions.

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

- Question and scope.
- What the sources say, each claim with its link and access date.
- What you infer, labelled as inference.
- Counter-evidence and confidence.
- Sources list.
