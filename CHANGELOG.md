# Changelog

All notable changes are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/).

## [Unreleased]

### Changed

- Manual setup includes `molt.md` in `gh gist create`, so the gist header reads
  `molt` on the first write instead of a skill name. The landing page tree and
  the protocol setup text match.

### Fixed

- Delivery deploys the site on every push to `main`. Releases stay tied to
  Conventional Commits, so a `chore`, `docs`, or `ci` merge no longer leaves the
  deployed page stale until the next `fix` or `feat`.
- A tag whose GitHub release is missing gets the release created on the next run
  instead of being treated as deploy-only.
- The installer migrates a legacy `<skill>.yml` to `rules-<skill>.yml` before
  seeding and pruning. It reads the new file back before removing the old one,
  and the pruner keeps a legacy file while its replacement is missing.
- A legacy `<skill>.md` stops seeding and pruning for that run instead of being
  replaced by fresh seeds and then deleted. Convert it with
  `scripts/migrate_rule_store.py` and rerun the installer.

## [0.2.0] - 2026-12-06

### Changed

- `code-review` now covers repository audits as well as diffs. Its seeds add an
  upgrade-path check and a release-deploy check.
- The store has a `molt.md` README and `rules-<skill>.yml` rule files. GitHub
  uses the first file name in the gist header, so the header reads `molt.md`
  instead of a skill file.
- Delivery now computes the version from Conventional Commits on every push to
  `main`: `fix`/`perf` patch, `feat` minor, `feat!` or `BREAKING CHANGE` major.
  It tags, releases, and injects the version into the Pages deploy.
- The store gist is named `molt`; the files stay one per skill.
- The store is now one `rules-<skill>.yml` file per skill. `SKILL.md` keeps the general
  procedure and seed rules; the variable state is YAML with `applies_to`,
  `scope`, `confidence`, and dated evidence.
- `LEARNING.md` is a first-class file in every skill. It holds the learning loop,
  so `SKILL.md` stays the stable procedure.
- Fresh stores start with up to three sharp seed heuristics per skill instead of
  six restatements of the procedure.
- `scripts/seed-store.sh --reseed` replaces files that still contain only seed
  evidence, so existing installs can adopt the curated seeds without touching
  learned rules.

### Added

- YAML rule store: `protocol/rules-format.md`, the per-skill schema, a
  Markdown-to-YAML migrator, and a fixture test. The live store is migrated.
- A skill announces itself in one line before it acts — `molt: debugging — 0
  active, 6 probation` — so the user can see which rules are in play and whether
  they are still on probation. OpenCode also shows a toast.
- `scripts/prune-store.sh`: removes every file the store does not need, so the
  set stays closed. The installer runs it after seeding, `/molt:sync` runs it
  before merging, and `/molt:doctor` checks the result. `--no-prune` opts out.
- Delivery workflow: syncs the Pages version badge to a release, opens a checked
  PR, merges, and creates the tag and release on manual runs.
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

[Unreleased]: https://github.com/elpic/molt/compare/v0.2.0...HEAD
[0.2.0]: https://github.com/elpic/molt/releases/tag/v0.2.0
[0.1.0]: https://github.com/elpic/molt/releases/tag/v0.1.0
