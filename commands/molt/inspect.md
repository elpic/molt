---
description: Show the molt rule store, skills, topics, and unsynced blocks. Add --open to open the gist.
disable-model-invocation: true
---

Inspect the molt store. Scope: $ARGUMENTS (everything when empty).

1. Read the `STORE:` line from the molt block in your memory file. If no store is configured, say so and stop.
2. If the arguments contain `--open`, run `gh gist view <id> --web` to open the gist in the default browser and print the URL. Then remove `--open` from the scope before continuing.
3. List the gist files with `gh gist view <id> --files`.
4. For each `rules-<skill>.yml`, read the YAML and report the counts for `active`, `probation`, and `retired`, the oldest evidence date, and any rule with no evidence. Flag any `<skill>.md` file as a legacy rule file that should be migrated.
5. Read `topics.yml` when it exists. List each topic with its confidence, updated date, and review after. Flag anything past its review date and any topic file missing from the index.
6. List any `molt:*` block in harness memory marked `unsynced: true`.
7. If a skill has no `rules-<skill>.yml` in the gist, mark it unseeded and point at its `SKILL.md` seed rules.

Output one compact table, then one line of flags. Read only. Do not seed, write, or update anything.
