---
description: Scaffold a new local molt skill
disable-model-invocation: true
---

Create a new local skill named $ARGUMENTS.

1. Validate the name: lowercase letters, digits, and hyphens only.
2. Read the pack path from the molt block in memory, then copy `<pack>/skills/_template` to `<pack>/../.molt-local/skills/<name>`.
3. Rewrite `SKILL.md` and `EVAL.md` for the new skill: trigger, procedure, seed rules marked unverified, and how to judge a run.
4. Link it into every installed harness: run `<pack>/install.sh` again (it reuses the store already in memory), or create the symlinks by hand.
5. Do not add it to the pack. Tell the user it is local to this machine until it is contributed upstream.
6. Its `<name>.md` rule file is seeded in the gist on first use, per `protocol/artifact.md`.
