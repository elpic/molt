# molt — agent router

<!-- Append this block to AGENTS.md, GEMINI.md, CLAUDE.md, or an always-on Cursor
     rule. Fill in the STORE id and the fallback memory slot. -->

## Portable skills

This machine keeps portable skills in `~/.molt/skills/`. Each one is a folder
with a stable procedure (`SKILL.md`), an eval rubric (`EVAL.md`), and the
learning loop (`LEARNING.md`).

```text
STORE: gist <gist-id>
MEMORY SLOT: <file this harness loads — e.g. ~/.codex/AGENTS.md or ./AGENTS.md>
```

Before starting a task that matches a skill below:

1. Load `rules-<skill>.yml` through the store client:
   `bash <pack>/scripts/store.sh read rules-<skill>.yml`. Say so in one line
   before acting: `molt: <skill> — <active> active, <probation> probation`.
2. Read `topics.yml` when it exists and load the `topic-*.md` files the task
   touches. If a central topic is missing or thin, research 1–3 primary sources
   first, write the topic file, and add it to the index (creating `topics.yml`
   with `version: 1` and an empty `topics` list if it is absent).
3. If the skill file is missing, create it from the skill's **Seed rules** as
   **Probation**, then read it back.
4. Obey **Active** rules; treat **Probation** as experiments; ignore **Retired**.
   Apply topic practices only after the topic's **fit check**.
5. After the task, re-read the gist files and write back at most one rule change
   and one topic change, with dated evidence and sources. Read them back.

If the gist is unreachable, use the `molt:<skill>` block in the memory slot,
mark it `unsynced: true`, and reconcile at the start of the next reachable run. Defer topic
learning. Never create a separate rules file.

| Task | Skill |
|---|---|
| A request is vague, large, or ambiguous | `planning` |
| Something fails and the cause is not obvious | `debugging` |
| Reviewing a diff or pull request | `code-review` |
| Tightening or rewriting prose | `writing-edit` |
| Research, comparison, or a briefing | `research-brief` |
| Staging or writing a commit message | `commit-hygiene` |

If no skill matches, work normally. Do not force a skill onto a task.
