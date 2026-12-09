# Changelog

All notable changes are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/).

## [Unreleased]

### Fixed

- The nightly behavior suite uses `evals/nightly.yaml` and excludes
  `medium-post`. The Zen models cap long output and return
  `finish_reason: length` for a 1,400-word draft; medium-post is validated by its
  local suite and `scripts/compare_medium.py` instead.
- The behavior HTTP transport allows 6,000 output tokens. The 2,000 cap
  truncated long drafts with `finish_reason: length`, which surfaced as empty
  responses for medium-post and some long answers.

- The behavior HTTP transport retries an empty or failed response twice with
  backoff and reports the finish reason. The first real run had one or two
  transient empty responses per suite, in different cases each time.

- The Behavior Evals gate fails when the current run has transport errors, even
  when the baseline failed the same way. The first nightly run had 12/12
  transport errors on both sides and passed as "no regression".
- The Behavior Evals default model is `minimax-m2.7`, which the OpenCode Zen
  account serves. `deepseek-v4-flash` is not in that catalog.
- Delivery waits until the Pages artifact is visible before deploying, and
  retries a failed deploy once. Pages occasionally reported `Found 0 artifacts`
  right after a successful upload, or failed transiently after creating the
  deployment.

- Seed rendering joins a wrapped `- ` bullet instead of truncating the rule at
  the first line, normalises tabs and carriage returns, and skips a seed that
  still contains a control character. `scripts/test-seed-store.sh` parses the
  rendered YAML and covers wrapped, quoted, and tabbed seeds.
- A revert is a patch release. `revert:` and GitHub's `Revert "feat: ..."` title
  both changed the code but produced no release, so undoing a shipped feature
  never reached a tag.
- The site no longer publishes `docs/commands-index-template.html`. It is a
  build input for the command pages, not a page. Integration now fails if either
  docs template is missing from the Jekyll `exclude` list.

### Added

- `~/.molt-local` is now a documented local layer for skills, eval suites,
  checker overrides, and local history. `scripts/run-evals.sh --local` runs the
  local suites with the pack provider and writes to the local layer, so personal
  checks never live in the read-only clone.
- The installer refuses to update a dirty `~/.molt` and points at the local
  layer, instead of failing on `git pull` or stashing a user's edits.
- The OpenCode `molt-status` plugin now ships in the pack and announces every
  skill as `Using molt <skill> — N active, M probation`, with the pack version
  and the rules' last-updated date. It discovers skills from the pack instead of
  a hardcoded list, so `medium-post` and future skills appear without a plugin
  change.
- `scripts/status.py` reports version, update state, store, skill count, and
  rules not updated in 30 days. The installer prints the version; `doctor` runs
  the status.
- `medium-post`, a portable Medium drafting skill: one claim, a hook with a
  concrete turn, sourced claims, a "who should not use this" section, a "what to
  do this week" ending, paste-ready packaging, and a self-check. It has two
  behavior cases and the same learning loop as the other skills.
- `evals/medium_review.py` and `scripts/compare_medium.py`: the house Medium
  review bar as shared checks, and a bounded comparison against the writing
  guidance from the current workflow. Over two repeats on three briefs, the molt
  skill scored 54/54 (100%) and the current writing prompt 43/54 (80%).
- A nightly `Behavior Evals` workflow (06:00 UTC, plus on demand) runs the latest
  tag as the baseline and the working tree as the current prompt, then fails only
  on a per-skill regression or a transport error. It compares through
  `scripts/eval_compare.py`, publishes the table to the job summary, and keeps
  the raw results as a 30-day artifact. CI uses the OpenCode OIDC exchange and
  the Zen HTTP API, so the runner needs no signed-in CLI.
- Behavior evals: `evals/suites/<skill>.yaml` states an input and the output the
  skill must produce, and `scripts/run-evals.sh` runs them through promptfoo and
  OpenCode. Each run appends a pass-rate summary to `evals/history.jsonl`, so a
  prompt change is judged by behavior over time. `MOLT_PROMPT_REF` runs a released
  baseline, `MOLT_EVAL_WITH_STORE=1` includes live rules, and
  `scripts/test_eval_suites.py` validates the YAML in CI without a model.
- `/molt/eval` scores whether the store is actually evolving. It compares the
  current rules with the newest revision at or before the window start and
  reports evidence added, rules added or retired, refinements, status changes,
  and the confidence delta per skill. It also flags missing evidence, active
  rules below 0.30, seeds with no dated observation, retirements without a
  reason, stale evidence, overdue topics, unindexed topic files, and an active
  block over the soft budget. `--strict` fails on a stuck skill or a health
  problem; `--json` emits the same data for a script.
- Every skill now needs at least two behavior cases, and a new or refined
  behavioral rule needs a case that fails without it. `add`, `review`, and
  `LEARNING.md` enforce the pairing; `evals/suites/_template.yaml` is the shape.
- `scripts/backend_memory.py`, an in-memory backend for tests. Import
  `MemoryBackend` for deterministic, disk-free fixtures, or point `STORE: cmd` at
  it with `MOLT_MEMORY_STATE` for a cross-process scratch store.
- A store backend protocol. `scripts/store.sh` is the only transport for
  `list`, `read`, `write`, `delete`, and `history`, so the store can be a gist
  (default), a directory, or `cmd`: any program that implements the CLI. The
  reference implementation is `scripts/backend-template.py`.
- `STORE: file <path>`, `STORE: cmd <program>`, `gist:<id>`, and `file:<path>`
  are accepted by the installer and by the client. `scripts/test-store.sh`
  covers all three backends, revisions, discovery, and the gist adapter.

### Changed

- Commands and every `LEARNING.md` read and write through `scripts/store.sh`, so
  a skill works unchanged against a gist, a directory, or a custom backend.
  Integration fails when a command or learning loop calls `gh gist` directly.
- Integration runs on pull requests only. Branch protection requires both checks
  and an up-to-date branch, so the tested head matches `main` at merge and a
  push to `main` no longer re-runs the suite.

- The `index.html` version badge is a `v0.0.0-dev` placeholder. Delivery replaces
  it at deploy time, so checking out a tag no longer shows the old `v0.2.0`
  source badge next to the release.

- Workflow actions are pinned to commit SHAs with a `# vX` comment, so a moved
  tag cannot change what runs. Dependabot still updates them weekly, and
  Integration fails on a floating tag.

- Manual setup includes `molt.md` in `gh gist create`, so the gist header reads
  `molt` on the first write instead of a skill name. The landing page tree and
  the protocol setup text match.

## [0.5.2] - 2026-12-07

### Fixed

- Delivery deploys the site on every push to `main`. Releases stay tied to
  Conventional Commits, so a `chore`, `docs`, or `ci` merge no longer leaves the
  deployed page stale until the next `fix` or `feat`.
- A tag whose GitHub release is missing gets the release created on the next run
  instead of being treated as deploy-only.

## [0.5.1] - 2026-12-07

### Fixed

- The installer migrates a legacy `<skill>.yml` to `rules-<skill>.yml` before
  seeding and pruning. It reads the new file back before removing the old one,
  and the pruner keeps a legacy file while its replacement is missing.
- A legacy `<skill>.md` stops seeding and pruning for that run instead of being
  replaced by fresh seeds and then deleted. Convert it with
  `scripts/migrate_rule_store.py` and rerun the installer.

## [0.5.0] - 2026-12-07

### Changed

- `code-review` covers repository audits as well as diffs. It adds a repository
  procedure, repo audit checks in `EVAL.md`, and seeds for upgrade and deploy
  paths.
- `seed-store.sh --reseed` recognises migrated YAML whose rule list starts at
  column 0, so it replaces seed-only files instead of keeping them.

## [0.4.0] - 2026-12-07

### Changed

- The store README is `molt.md`, and rule files are `rules-<skill>.yml`.
  `molt.md` sorts first, so the gist header reads `molt` instead of a skill
  name.

## [0.3.2] - 2026-12-07

### Fixed

- The gist header no longer shows a skill name. A `_molt.yml` manifest sorted
  first, so GitHub used it for the header.

### Changed

- Workflows are grouped as Integration, Delivery, and Findability. The
  `OpenCode check` workflow and the branch-based Pages build are gone.

## [0.3.1] - 2026-12-07

### Fixed

- Delivery injects the release version into `index.html` before the Jekyll
  build, so the deployed page carries the new version instead of the committed
  fallback.

## [0.3.0] - 2026-12-07

### Added

- Delivery computes the next version from Conventional Commits on every push to
  `main`: `fix`/`perf` patch, `feat` minor, `feat!` or `BREAKING CHANGE` major.
  It tags, releases, and deploys the page with that version.
- `scripts/next_version.py`, with a test for bump detection and version
  calculation.

### Fixed

- The computed version is written to `GITHUB_OUTPUT` as `value`, so the later
  steps receive it.
- The live-page check reads the page without a broken pipe.

### Changed

- The store gist is named `molt`; the files stay one per skill.

## [0.2.0] - 2026-12-06

### Added

- YAML rule store: `protocol/rules-format.md`, the per-skill schema, a
  Markdown-to-YAML migrator, and a fixture test. The live store was migrated.
- A skill announces itself in one line before it acts — `molt: debugging — 0
  active, 6 probation` — so the user can see which rules are in play and whether
  they are still on probation. OpenCode also shows a toast.
- Eight molt commands: `inspect`, `add`, `review`, `sync`, `doctor`, `new`,
  `history`, and `clear`. They are static prompt files linked into Claude Code
  and OpenCode, not a runtime.
- One docs page per command under `/docs/commands/<name>/`, with a commands
  index and sitemap entries.
- `inspect --open` opens the store gist in the default browser.
- Unsynced fallback blocks reconcile at the start of the next session without
  waiting for a manual command. The installer reports how many files are queued.
- Local skills in `~/.molt-local/skills/`, linked by the installer and scaffolded
  by `/molt:new`.
- `scripts/prune-store.sh`: removes every file the store does not need, so the
  set stays closed. The installer runs it after seeding and `/molt:sync` runs it
  before merging. `--no-prune` opts out.
- `scripts/seed-store.sh --reseed` replaces files that still contain only seed
  evidence, so existing installs can adopt the curated seeds without touching
  learned rules.
- `LEARNING.md` in every skill holds the learning loop, so `SKILL.md` stays the
  stable procedure.

### Changed

- Fresh stores start with up to three sharp seed heuristics per skill instead of
  six restatements of the procedure, and the store seeds on install instead of
  waiting for each skill's first run.
- Editing happens in the repository, not by hand on a clone.

### Fixed

- A new store is created from the skill files themselves, so it holds no
  `README.md` and no `topics.yml`. The topic index is created with the first
  topic, not before it, and an older store's leftovers are pruned on the next
  install.
- Re-running the installer now reuses the `STORE:` gist already recorded in
  harness memory instead of creating a second gist.
- The bootstrap re-exec keeps the original flags, including `--store` and
  `--dir`, and no longer expands an empty argument array under `set -u` on
  bash 3.2.
- A failed or skipped store seed is reported and does not abort the install; the
  skill seeds on first use instead.
- `--only` stays scoped to one skill.

## [0.1.0] - 2026-12-06

### Added

- Six portable skills: planning, debugging, code-review, writing-edit,
  research-brief, commit-hygiene, plus a template.
- One shared gist as the rule artifact, with a harness memory fallback.
- One-command installer for Claude Code and OpenCode.
- Harness routing for Codex, Pi, Gemini CLI, Cursor, and generic AGENTS.md.
- GitHub Pages landing page and guides index.
- SEO metadata, Open Graph image, JSON-LD, sitemap, and robots.txt.
- Findability report every other day with DataForSEO.
- OpenCode act job that drafts one page on Mondays and opens a pull request.
- Security policy, code of conduct, contributing guide, and PR template.

[Unreleased]: https://github.com/elpic/molt/compare/v0.5.2...HEAD
[0.5.2]: https://github.com/elpic/molt/releases/tag/v0.5.2
[0.5.1]: https://github.com/elpic/molt/releases/tag/v0.5.1
[0.5.0]: https://github.com/elpic/molt/releases/tag/v0.5.0
[0.4.0]: https://github.com/elpic/molt/releases/tag/v0.4.0
[0.3.2]: https://github.com/elpic/molt/releases/tag/v0.3.2
[0.3.1]: https://github.com/elpic/molt/releases/tag/v0.3.1
[0.3.0]: https://github.com/elpic/molt/releases/tag/v0.3.0
[0.2.0]: https://github.com/elpic/molt/releases/tag/v0.2.0
[0.1.0]: https://github.com/elpic/molt/releases/tag/v0.1.0
