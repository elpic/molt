---
description: Scaffold a new local molt skill with a first-class learning loop
disable-model-invocation: true
---

Create a new local skill named $ARGUMENTS.

1. Validate the name: lowercase letters, digits, and hyphens only.
2. Read the pack path from the molt block in memory, then copy `<pack>/skills/_template` to `<pack>/../.molt-local/skills/<name>`.
3. Rewrite `SKILL.md`, `EVAL.md`, and `LEARNING.md` for the new skill. `SKILL.md` holds the general procedure and the seed rules; `LEARNING.md` holds the learning loop. Keep the loop text the same as the other skills.
4. Link it into every installed harness: run `<pack>/install.sh` again (it reuses the store already in memory), or create the symlinks by hand.
5. Do not add it to the pack. Tell the user it is local to this machine until it is contributed upstream.
6. Its `rules-<name>.yml` rule file is seeded in the store on first use, per `protocol/artifact.md`.
