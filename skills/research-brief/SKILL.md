---
name: research-brief
description: "Use when asked for research, a comparison, or a briefing. Produces a short, sourced brief that separates evidence from inference."
---

# Research Brief

## When to use

Use when the user wants to understand a topic, compare options, or make a
decision from sources. Not for a quick fact you already know.

## Before acting: load the rules

The rules live in a shared GitHub gist, not in this folder. Find the `STORE:` line
in this harness's memory/router, then load this skill's file:

```bash
gh gist view <gist-id> --filename research-brief.md --raw
```

- **File present** — follow **Active**, test **Probation**, ignore **Retired**.
- **File missing** — create it from the seed rules below as **Probation**.
- **Gist unreachable** — use the `molt:research-brief` fallback block in harness memory.
  If it is marked `unsynced`, merge it back on the next reachable run. Never
  create a local rules file.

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
2. **Re-read `research-brief.md` from the gist.** Merge by rule id if another run
   changed it.
3. **Change at most one thing.** Confirm, refine, add, or retire one rule with a
   dated evidence line. Not a batch.
4. **Write it back.** Save the document to a temp file, then replace the gist
   file (use `--add` if the file does not exist yet):

   ```bash
   mkdir -p /tmp/molt
   gh gist edit <gist-id> --filename research-brief.md /tmp/molt/research-brief.md
   gh gist view <gist-id> --filename research-brief.md --raw   # read back
   ```

5. **If the gist is unreachable**, write the `molt:research-brief` block into harness
   memory with `unsynced: true` and say so. Do not create a local rules file.
6. **Stay under 25 active rules.** Merge or retire before adding.
7. **Never edit `SKILL.md` or `EVAL.md` during a run.**

## Output

- Question and scope.
- What the sources say, each claim with its link and access date.
- What you infer, labelled as inference.
- Counter-evidence and confidence.
- Sources list.
