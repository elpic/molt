# Medium writing baseline

This prompt is extracted verbatim from the current `medium-story` skill and its
hook playbook, with the Dia, image, and publishing steps removed. It is the
writing guidance the current workflow uses, isolated so the comparison measures
the draft rather than the environment.

Return a complete Markdown draft with frontmatter (`title`, `subtitle`), a
`# Title`, body sections, and a Sources section. Draft only.


## Draft shape

3. **Draft in Markdown.** Save to `stories/<slug>/story.md` with
   frontmatter (`type: medium-story`, `status: draft`, `title`, `slug`,
   `created`, `tags`). Structure:
   - Hook (a concrete scene or tension, 2-4 short paragraphs)
   - Context (what existed before)
   - What it is (plain language)
   - How it works (mechanism, with a diagram)
   - Benchmarks and caveats (separate vendor claims from independent data)
   - Hands-on or "what using it feels like"
   - Verdict (who should care, who should wait)
   - Sources

## Story quality bar

- Lead with the reader's problem, not the product's feature list.
- One idea per section; short paragraphs; concrete numbers with caveats.
- Separate "what the vendor says" from "what we verified."
- Include a "who should not use this" paragraph.
- End with a decision or experiment the reader can run this week.
- Cite links inline and in a final Sources section.
- No hype words ("revolutionary", "game-changing") unless quoting.

## Pre-publish review

With the draft open in Dia, run `./bin/medium-review` (or `just medium-review`).
It is read-only and checks the editor DOM. Fix every FAIL before publishing.

- Title 40-70 chars, with the primary keyword present.
- Subtitle 80-160 chars.
- 800-2500 words; 4-12 H3 sections; roughly 120-400 words per heading.
- No paragraph over about 90 words.
- Every figure has a Medium CDN `src`, non-empty alt text, a caption, and loads.
- No `data-external-src` placeholders anywhere.
- Links and keyword counts are informational, not pass/fail.

Then verify **Story settings**, which the editor DOM cannot read:

- 5 topics that match the niche.
- SEO title 40-50 effective characters; keep the final title plus ` | Medium`
  under 60 characters.
- SEO description 140-156 characters with the primary keywords.
- Canonical URL, licensing, and visibility.

Do not publish until the user explicitly confirms.

---
type: playbook
tags: [medium, writing, hook, opening, engagement]
last-updated: 2026-11-28
related: ["Medium", "playbooks/medium-hero.md", "reports/stats"]
---
# The gancho

The first screen of a story is a separate deliverable, not the first paragraph that
happened. It has to survive a feed where the reader has 200 other cards, and then earn
four minutes of attention from someone who already clicked.

Two gates, two jobs:

| Gate | What the reader sees | What it has to do |
|---|---|---|
| Feed / preview | title + subtitle (+ first line in some surfaces) | win the click |
| Story page, first screen | title, subtitle, hero caption, first paragraph | win the scroll |

Most posts lose at gate two: the click already happened, and the opening spends it on
throat-clearing. That is the loss this playbook is about.

## The shape: three beats, 90 words

One paragraph, 40–90 words, before anything else is asked of the reader. It has to
carry, in this order:

1. **A concrete thing.** A named system, a real number, a scene, a quoted claim.
   Something that could only appear in this article and nowhere else.
2. **The turn.** The sentence that contradicts the obvious reading of beat one. This
   is the gancho proper. It must land **before word 40**, because the preview truncates
   and because a reader who has not been contradicted by then has no reason to continue.
3. **The gap.** What is now unexplained. Implicit, never announced. The next section
   exists to close it, and the reader should feel the pull before the heading arrives.

Three sentences is usually enough. If the turn is not in the first two sentences, the
first sentence was a runway.

## The hero caption is part of the opening

The caption sits under the featured image, between the subtitle and the first paragraph,
at 15px. It is read. It gets 8–16 words and it must do one of two things: pay off the
subtitle, or set up the first paragraph. It must not repeat either.

```
Weak:    "The hero image."                          (labels the picture)
Weak:    "Every level of nesting hides a condition." (restates the subtitle)
Works:   "The loop is the top step, not the first one."
```

## Patterns that work

Each of these is a shape, not a sentence to copy. Use the one the material actually
supports.

**1. The wrong-looking sample.** A concrete artifact that passes inspection, then the
defect. Strongest for code and review pieces.

> Two arguments arrive at the same function. Both are strings. One is the account being
> debited; the other is the customer who owns it.

**2. The number that inverts.** A statistic whose obvious reading is wrong. Give the
number, then refuse the obvious conclusion.

> The failure rate fell from 4% to 0.0001%. Nobody rewrote the failing code.

**3. The ritual.** The scene everyone recognises, in two sentences, then named as a
design failure.

> Three terminals are open, the setup notes say `localhost:3000`, and the database is on
> `localhost:5000`.

**4. The headline, corrected.** Quote the claim everyone saw, then the quieter, truer
version. The correction must be a claim, not a complaint about hype.

> A headline made the rounds: Anthropic's engineers stopped building agents. The quieter
> claim underneath is more useful and less dramatic.

**5. The bill.** What the default costs, in a unit the reader pays in: hours, incidents,
review time, a percentage.

**6. The contradiction in the artifact.** Two facts from the same document that cannot
both be true, laid side by side with no commentary.

## Banned openers

These cost a FAIL in `bin/medium-review` when they appear as the opener's phrasing; a
first sentence that is merely a question warns. Each one is banned because it works
against the reader, not because it is unfashionable.

| Opening | Why it fails |
|---|---|
| "In this article", "Let's dive in", "we'll look at" | announces the piece instead of starting it |
| A definition: "<X> is a <category>." | the reader has no reason to care yet |
| A rhetorical question ("Have you ever…?") | answerable in one word, so it is not a hook |
| "This week, X announced…" | the announcement is not the story; the consequence is |
| "Every team does X." as a whole paragraph | unfalsifiable, unvisualisable, and usually false |
| Restating the subtitle in different words | the reader learns nothing new and leaves |
| "I've been thinking about…", "A conversation made me realize…" | the reader did not come for the diary |
| A hedged thesis ("Arguably", "It could be said") | a thesis with an escape hatch is not a thesis |

A universal claim is allowed **only** when a specific instance lands in the same
sentence or the next one.

## Tests before the hero goes in

Run all five. They take a minute and they catch what taste argues about.

1. **Twelve words.** Read only the first twelve words. Is there a noun you could point
   at in a photograph? If not, the sentence is scaffolding.
2. **Subtitle swap.** Cover the subtitle: the opening must still work. Cover the
   opening: the subtitle must still work. If one substitutes for the other, cut one.
3. **Delete the first sentence.** If nothing is lost, it was throat-clearing. Delete it
   and re-read.
4. **Read aloud.** If you are out of breath before the turn, cut words until you are not.
5. **The "and then?" test.** After 90 words the reader should have a question they want
   answered. If they have a summary instead, the piece has already ended.

## How it scores

Rate 0–2 on each. Ship at 8 or above, and never below 1 on the turn.

| Criterion | 0 | 2 |
|---|---|---|
| Concrete | abstractions only | a named thing, number, or scene |
| Turn | no contradiction | inverts the obvious reading by word 40 |
| Gap | thesis fully stated | question left open |
| Compression | repeats the subtitle | adds information the subtitle cannot hold |
| Voice | boilerplate | a sentence only this writer would write |

## Write it last, place it first

Draft the body to find the strongest claim, then write the opening against that claim.
An opening written first is a promise; an opening written last is a receipt.

Two failure modes we have shipped and corrected:

- **Thesis in the first sentence, scene nowhere.** "Nesting is not a formatting
  preference" tells the reader the conclusion before showing the cost. Show the file
  eleven indents deep, then say it.
- **Opening that does the subtitle's job.** If the first paragraph is the subtitle with
  commas, the reader has now read the same idea twice and has no new reason to continue.

## Enforcement

`bin/medium-review` checks the first two paragraphs directly: banned phrases, a
definitional first sentence, a universal-island opener, subtitle overlap of six
consecutive words, and whether the opening block contains a digit, a proper noun, or a
quoted phrase. Banned openers and subtitle overlap fail the build; the rest warn.

The check runs against the **rendered draft**, so it also catches an opening that was
rewritten in the editor and never written back to `story.md`. Fix `story.md` first, then
rebuild, so the source and the draft do not drift.
