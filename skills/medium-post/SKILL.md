---
name: medium-post
description: "Draft a Medium post from a brief or source: one claim, a hook that earns the scroll, sourced claims, and paste-ready packaging. Draft only; never publish."
prefix: MP
---

# Medium post

## When to use

Use when the user has a brief, a source, or an idea for a Medium post and wants a
draft they can edit and paste. Not for publishing, scheduling, or changing
account settings: those stay human actions.

## How this skill learns

This file is the general procedure. It does not change during a run. The variable
state lives in the store as `rules-<skill>.yml`; topic knowledge lives beside it.

Read `LEARNING.md` before acting and after every run.

### Seed rules (first write only)

Write these into the gist file as `probation`. They are unverified hypotheses, not
conclusions.

- The first sentence must earn the second; a definition or a question does not.
- One post, one claim; every section advances it.
- A number without a date and a source is a rumor.

## Procedure

1. **Find the claim and the turn.** Write one sentence: what the reader believes
   now, and what this post says instead. If the brief has no claim, propose one
   and ask before drafting. A source summary is not a post.
2. **Choose the shape.** Explainer, argument, tutorial, or teardown. Outline 4–8
   sections; give each section one claim, not one topic.
3. **Draft the body first, the hook last.** Keep every paragraph under 80 words;
   split a paragraph rather than trimming the claim out of it. The hook is a separate deliverable:
   - a concrete thing: a named system, a number, a scene, or a quoted claim;
   - a turn that contradicts the obvious reading, before word 40;
   - a gap the next section closes.
   It runs 40–90 words. No "in this article", "let's dive", "have you ever",
   "this week X announced", a definition, a question, a universal claim, or a
   restatement of the subtitle. Never open with Every, Most, or All, even when
   the next sentence is specific. Write it after the body so it can pay off the
   strongest claim.
4. **Source every claim.** Use the brief's sources. Quote verbatim or label the
   statement a hypothesis. Separate "the vendor says" from "we verified". Never
   invent a quote, a benchmark, or a date. A number without a date and a source
   is a rumor.
5. **Address the other side.** Add a `### Who should not use this` section with a
   named trade-off or a group that should wait. Do not average two positions;
   name the disagreement.
6. **End with a decision.** Close with `### What to do this week` and one concrete
   check the reader can run. Not a summary, not "in conclusion".
7. **Self-review before output.** Check the list in `EVAL.md`. Fix what fails;
   if something cannot pass, say so in `NEEDS HUMAN` instead of hiding it.
8. **Package.** Title, subtitle, tags, canonical URL, and image alt text are part
   of the draft. The title makes a specific promise; the subtitle earns the
   click without repeating it.

## Output contract

Return exactly these sections, in this order:

```text
TITLE: <40-70 characters, specific>
SUBTITLE: <90-160 characters, adds information the title cannot hold>
TAGS: <3-5 topics>
BODY:
<the post, with ### section headings, a "Who should not use this" section, and a
"What to do this week" ending; no markdown emphasis>
SOURCES:
- <claim> — <URL>
SELF-CHECK:
<the EVAL.md checklist, one line per item, pass or fail with the reason>
NEEDS HUMAN:
<tags, canonical URL, images, or "none">
```

Use `###` for section headings. Do not use `**`, `__`, backticks, or tables in
the body: Medium re-parses pasted Markdown and leaks the syntax. Put code in
fenced blocks only when the post needs it, and say that it must be re-inserted
as a Medium code block.

## Boundaries

- Draft only. Never publish, schedule, or change settings.
- Do not invent sources, quotes, metrics, or dates.
- Do not write in the user's voice from memory; follow the brief's audience and
  constraints.
- Keep the body between 800 and 2,500 words, with 4–10 sections and paragraphs
  under 80 words.
- If the brief is too thin to support the claim, say what is missing and stop.
