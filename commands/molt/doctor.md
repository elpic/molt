---
description: Check that the molt pack, skill and command links, store pointer, and backend all work
disable-model-invocation: true
---

Verify the molt install. Report a short table, then a verdict.

1. Pack: run `python3 <pack>/scripts/status.py` and report its version, update, store, skills, and stale lines. Also confirm the install directory is a git clone of `elpic/molt`.
2. Skills: every `<pack>/skills/*/SKILL.md`, `EVAL.md`, and `LEARNING.md` exists. Also check `<pack>/../.molt-local/skills` when it exists.
3. Links: the Claude Code and OpenCode skills directories contain symlinks into the pack.
4. Commands: the Claude Code and OpenCode command directories contain the `molt/` files.
5. Store: the `STORE:` line is present in both memory files, matches, and names a known backend.
6. Backend: `bash <pack>/scripts/store.sh backend` resolves, and `bash <pack>/scripts/store.sh list` works.
7. File set: it holds only `molt.md`, `rules-<skill>.yml`, `topic-*.md`, and `topics.yml` when at least one topic exists. Flag anything else: `<skill>.md` rule files, `index.md`, `README.md`, a stray export.
8. YAML: every `rules-<skill>.yml` has `version: 1`, `skill`, `prefix`, `updated`, and a `rules` list. Every `topics.yml` has a `topics` list.
9. Fallback: list any `unsynced: true` blocks.

Do not change anything. If a check fails, name the exact command that fixes it.
