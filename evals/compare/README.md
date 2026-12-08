# Behavior comparison

This directory holds the same briefs and the same checks, run against three
prompts:

- `molt-medium-post` — `skills/medium-post/SKILL.md` in this repo.
- `current-medium-story` — the writing guidance extracted verbatim from
  `~/.config/opencode/skills/medium-story/SKILL.md` and
  `medium-writer/playbooks/medium-hook.md`, with the Dia and publishing steps
  removed. That is the fair writing baseline: the full skill loops without its
  tools, so it is kept as `baseline-medium-story.md` for reference but is not run
  by default. Refresh both snapshots when the current workflow changes, and
  record the new date here.
- `generic-writer` — a plain expert-writer prompt, the common status quo. It is
  not in the default config: a 15-minute timeout on the first run made it too
  expensive. Enable it by adding the provider back to `config.yaml`.

The checks are `evals/medium_review.py`, derived from `medium-writer`'s
`docs/review-criteria.md`. The comparison is about the **draft**, not the
publishing pipeline: the baseline prompt normally runs inside Dia with tooling,
while this run has tools disabled. That is the point — the molt skill is meant to
produce the same bar without the environment.

## Latest result

2026-12-08, `opencode-go/deepseek-v4.1-flash`, 2 repeats on 3 briefs:

| check | molt-medium-post | current-writing |
|---|---:|---:|
| Title 40-70 | 6/6 | 6/6 |
| Subtitle 80-160 | 6/6 | 6/6 |
| Opening | 6/6 | 6/6 |
| Structure | 6/6 | 3/6 |
| Paste-ready | 6/6 | 4/6 |
| Sources | 6/6 | 6/6 |
| Ending | 6/6 | 0/6 |
| Counterpoint | 6/6 | 6/6 |
| Em dashes | 6/6 | 6/6 |
| **draft quality** | **54/54 (100%)** | **43/54 (80%)** |

The gap is structure, paste-readiness, and the ending. The current prompt is the
extracted writing guidance, not the full Dia pipeline; the pipeline can still do
things this skill does not (draft creation, images, publishing). The claim is
about the draft from a brief, not the whole workflow.

## Run it with:

```bash
python3 scripts/compare_medium.py --repeat 2
```

It writes JSON to `evals/compare/results/` (gitignored) and prints a per-check
table plus an overall score.
