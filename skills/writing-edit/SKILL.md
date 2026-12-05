---
name: writing-edit
description: "Use when asked to edit, tighten, or rewrite prose. Preserves the author's voice while cutting what does not earn its place."
---

# Writing Edit

## When to use

Use when the user hands you prose to improve: an email, a doc, a post, a
paragraph. Not when they want new content from scratch.

## Before acting: load the rules

The rules live in a shared GitHub gist, not in this folder. Find the `STORE:` line
in this harness's memory/router, then load this skill's file:

```bash
gh gist view <gist-id> --filename writing-edit.md --raw
```

- **File present** — follow **Active**, test **Probation**, ignore **Retired**.
- **File missing** — create it from the seed rules below as **Probation**.
- **Gist unreachable** — use the `molt:writing-edit` fallback block in harness memory.
  If it is marked `unsynced`, merge it back on the next reachable run. Never
  create a local rules file.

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
2. **Re-read `writing-edit.md` from the gist.** Merge by rule id if another run
   changed it.
3. **Change at most one thing.** Confirm, refine, add, or retire one rule with a
   dated evidence line. Not a batch.
4. **Write it back.** Save the document to a temp file, then replace the gist
   file (use `--add` if the file does not exist yet):

   ```bash
   mkdir -p /tmp/molt
   gh gist edit <gist-id> --filename writing-edit.md /tmp/molt/writing-edit.md
   gh gist view <gist-id> --filename writing-edit.md --raw   # read back
   ```

5. **If the gist is unreachable**, write the `molt:writing-edit` block into harness
   memory with `unsynced: true` and say so. Do not create a local rules file.
6. **Stay under 25 active rules.** Merge or retire before adding.
7. **Never edit `SKILL.md` or `EVAL.md` during a run.**

## Output

- The edited text.
- A short note on what changed and why, grouped by intent (structure, cuts,
  wording), not line by line.
- Anything you flagged but did not change, with the reason.
