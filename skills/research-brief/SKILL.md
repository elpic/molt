---
name: research-brief
description: "Use when asked for research, a comparison, or a briefing. Produces a short, sourced brief that separates evidence from inference."
---

# Research Brief

## When to use

Use when the user wants to understand a topic, compare options, or make a
decision from sources. Not for a quick fact you already know.

## Before acting: recall what this harness learned

Your harness loads its persistent memory at the start of the session. Find the
block named `molt:research-brief` there — in `CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, or
the harness's memory tool. That block is this skill's brain; there is no rules
file.

- **Block present** — follow **Active**, test **Probation**, ignore **Retired**.
- **Block absent** — write it from the seed rules below as **Probation**, then
  read it back to confirm the harness will retrieve it next session.
- **Memory not writable** — say so and continue without rules. Do not create a
  separate rules file.

### Seed rules (first memory write only)

Write these into the block as Probation. They are unverified hypotheses, not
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

The run is not finished until harness memory has been updated.

1. **Score it** with `EVAL.md`: success, partial, or failure — and the moment
   that decided it.
2. **Re-read the `molt:{skill}` block.** The harness may have refreshed memory
   since you loaded it.
3. **Change at most one thing.** Confirm, refine, add, or retire one rule with a
   dated evidence line. Not a batch.
4. **Write the block back in place.** Keep the markers and replace only the
   contents. Read it back to confirm the change is retrievable.
5. **Stay under 25 active rules.** At the cap, merge or retire before adding.
6. **Never create a `RULES.md` or a separate rules file.** This harness's memory
   is the artifact. A different harness learning different rules is expected
   and accepted.

If memory cannot be written, report the exact reason and propose the change in
chat; do not pretend it was saved.

## Output

- Question and scope.
- What the sources say, each claim with its link and access date.
- What you infer, labelled as inference.
- Counter-evidence and confidence.
- Sources list.
