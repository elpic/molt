---
description: Show the molt rule store, skills, topics, and unsynced blocks. Add --open to open the gist.
disable-model-invocation: true
---

Inspect the molt store. Scope: $ARGUMENTS (everything when empty).

1. Read the `STORE:` line from the molt block in your memory file. If no store is configured, say so and stop.
2. If the arguments contain `--open`, run `gh gist view <id> --web` to open the gist in the default browser and print the URL. Then remove `--open` from the scope before continuing.
3. List the gist files with `gh gist view <id> --files`.
4. For each `<skill>.md`, report the Active, Probation, and Retired counts, the oldest `last_confirmed`, and any rule with no evidence line.
5. Read the gist files named `topic-*.md` (create `index.md` from the topic table header if a topic exists but the index does not) and list topics with confidence, updated date, and review after. Flag anything past its review date.
6. List any `molt:*` block in harness memory marked `unsynced: true`.
7. If a skill has no file in the gist, mark it unseeded and point at its `SKILL.md` seed rules.

Output one compact table, then one line of flags. Read only. Do not seed, write, or update anything.
