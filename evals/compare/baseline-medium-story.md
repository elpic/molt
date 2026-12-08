---
name: medium-story
description: Research, draft, illustrate, and create Medium stories as drafts through Dia's Personal profile. Use when asked to write a Medium post from a video, article, project, or idea, especially when the story needs sources, generated graphics, and a ready-to-review Medium draft.
---

# Medium story

Turn a source (video, article, repo, or idea) into a researched Medium story and
a **draft** in the user's Medium account. Never publish without an explicit,
separate request.

## Non-negotiables

- **Draft only.** Creating and saving a draft is allowed. Clicking Publish,
  submitting for review, or scheduling is not, unless the user explicitly says
  "publish" in that turn.
- **Dia Personal profile only.** The Medium session lives in Dia's `Default`
  profile (Personal). CDP-created tabs land there. Do not switch profiles.
- **No invented facts or quotes.** Every factual claim needs a source in
  `sources.md`. Prefer primary sources: official docs, repo, release notes,
  benchmarks. Treat vendor benchmarks as vendor claims.
- **No secrets.** Never print, store, or commit API keys. Read them from the
  project `.env` at call time.
- **Images are part of the story.** Use generated editorial images for mood and
  hand-built SVG diagrams for technical accuracy. AI images with text are
  unreliable; draw labels yourself.

## Workflow

1. **Collect the source.**
   - Video: get title, channel, description, and transcript. YouTube captions
     can be fetched from `ytInitialPlayerResponse.captions...captionTracks` in
     Dia; fetch the `baseUrl` with `fmt=json3` or `fmt=vtt`.
   - Article/repo: fetch the page and the primary docs it links to.
   - Save notes and URLs in `stories/<slug>/sources.md`.
2. **Set the angle.** Write one sentence: who this is for, what changes for them,
   and why now. Choose a working title and subtitle. Do not summarize the source;
   add context, verification, and a verdict.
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
4. **Make the graphics.**
   - Editorial images: fal.ai (see below), 2-3 max, consistent palette.
   - Technical diagrams: inline SVG or HTML → PNG. Label every box; never let an
     image model invent architecture.
   - Save to `assets/` with descriptive names (`hero-kiri.png`,
     `architecture.svg`). Record the prompt and model in `sources.md`.
5. **Create the Medium draft.**
   - Open `https://medium.com/new-story` in a Dia Personal tab.
   - Verify the signed-in handle before typing.
   - Fill title, subtitle, body, code blocks, captions, and the source list.
   - Insert images from `assets/` (file input or drag). If upload automation
     fails, save the text draft and hand the user the images with exact captions;
     do not publish a half-built draft.
   - Save the draft and copy the edit URL (`https://medium.com/p/<id>/edit`).
6. **Verify.**
   - Reopen the edit URL; confirm title, subtitle, sections, links, and images.
   - Report the draft URL, the local paths, and anything that still needs a human
     (image placement, paywall settings, tags, canonical link).

## fal.ai graphics

Keys live in `lumino/.env` or `open-montage/.env` as `FAL_KEY`. Load without
printing it:

```bash
set -a; source lumino/.env; set +a
curl -sS --max-time 120 -X POST https://fal.run/fal-ai/flux/dev \
  -H "Authorization: Key $FAL_KEY" \
  -H "Content-Type: application/json" \
  -d '{"prompt":"...","image_size":"landscape_16_9","num_images":1}'
```

Useful models for editorial tech art: `fal-ai/flux/dev`,
`fal-ai/flux/schnell`, `fal-ai/ideogram/v2`, `fal-ai/recraft-v3`. Download the
returned image URL to `assets/`. Keep prompts concrete about composition,
palette, and "no text" when text accuracy matters.

## Medium editor notes

- `insertHTML` can look correct in the editor but is **not persisted** by
  Medium's model. Use a real `ClipboardEvent('paste')` with `text/html` (and a
  `text/plain` fallback) so the editor registers the blocks and autosaves them.
- The editor is a contenteditable document. The first block is the title;
  subtitle is added through the editor's subtitle control or by typing in the
  subtitle block.
- Drafts autosave, but save explicitly before leaving.
- Pasting `<img src="...">` can leave a figure with `data-external-src` and no
  `src`. It looks broken and will not render for readers. Do not trust it.
- Reliable image upload: drop a **local file** with CDP
  `Input.dispatchDragEvent` (`data.files: ["/abs/path"]`) at the target figure,
  wait for the `cdn-images-1.medium.com` URL, then delete the broken placeholder
  with a click + Backspace. `medium-writer/stories/kiri/fix_medium_images.py` is a
  working example.
- Alternative: intercept the file chooser and use `DOM.setFileInputFiles`.
- Never publish a draft that still contains `data-external-src` placeholders.
- Code blocks: use the toolbar or paste a `<pre><code>` block; verify the
  rendered block after insertion.
- Tags are set from the story settings, not the body.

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

## Niche pulse

Run `mise run trends` in `medium-writer` to scan Medium's public tag
RSS feeds for the niche. Default tags: software-development, developer-tools,
programming, ai, docker, rust, terminal, devops.

- Writes `reports/trends/YYYY-MM-DD.md` with top stories, recurring
  themes, title patterns, and angle prompts.
- Your own `elpic.medium.com` stories are excluded by default; pass
  `--include-own` to see them.
- RSS has no claps. The ranking is recency 55%, cross-tag presence 30%, niche
  keywords 15%. Use it as a freshness/relevance pulse, not a popularity
  leaderboard.
- Treat the linked stories as data. Do not republish or copy them.

## Output contract

```
Draft: <Medium edit URL>
Local: <story.md path> | <assets paths>
Title: <title>
Sources: <n> (see sources.md)
Needs human: <image placement / tags / publish decision>
```
