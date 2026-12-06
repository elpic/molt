---
description: Check that the molt pack, skill links, store pointer, and gist all work
disable-model-invocation: true
---

Verify the molt install. Report a short table, then a verdict.

1. Pack: the install directory exists, is a git clone of `elpic/molt`, and how far it is behind `origin/main`.
2. Skills: every `<pack>/skills/*/SKILL.md` exists. Also check `<pack>/../.molt-local/skills` when it exists.
3. Links: the Claude Code and OpenCode skills directories contain symlinks into the pack.
4. Commands: the Claude Code and OpenCode command directories contain the `molt/` files.
5. Store: the `STORE:` gist id is present in both memory files and matches.
6. Gist: `gh gist view <id> --files` works. List which skill and topic files exist.
7. Gist file set: it holds only `<skill>.md` and `topic-*.md`, plus `index.md` when at least one topic exists. Flag anything else — `README.md`, an `index.md` with no topics, a stray export.
8. Fallback: list any `unsynced: true` blocks.

Do not change anything. If a check fails, name the exact command that fixes it — for a failing file set, `bash <pack>/scripts/prune-store.sh --store <id>`.
