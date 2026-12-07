---
name: research-brief
description: "Use when asked for research, a comparison, or a briefing. Produces a short, sourced brief that separates evidence from inference."
prefix: RB
---

# Research Brief

## When to use

Use when the user wants to understand a topic, compare options, or make a
decision from sources. Not for a quick fact you already know.

## How this skill learns

This file is the general procedure. It does not change during a run. The variable
state lives in the store as `rules-<skill>.yml`; topic knowledge lives beside it.

Read `LEARNING.md` before acting and after every run.

### Seed rules (first write only)

Write these into the gist file as `probation`. They are unverified hypotheses, not
conclusions.

- A source that only repeats another source is not a second source.
- If two credible sources disagree, the brief is about the disagreement, not the average.
- A number without a date is a rumor.

## Procedure

1. Frame the question in one sentence, and state what is out of scope.
2. Gather primary sources first. Record the access date as you open each one.
3. Extract claims, not impressions. Keep the link beside the claim.
4. Separate what the sources say from what you infer. Label inference.
5. State the strongest counter-evidence and the confidence you assign.
6. Cut to the requested length without dropping sources.
7. If a claim cannot be sourced, remove it or mark it as unverified.

## After every run

Read `LEARNING.md` and follow it. The run is not finished until the store has
been evaluated and, if warranted, updated once.

## Output

- Question and scope.
- What the sources say, each claim with its link and access date.
- What you infer, labelled as inference.
- Counter-evidence and confidence.
- Sources list.
