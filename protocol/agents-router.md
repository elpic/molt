# molt — agent router

<!-- Append this block to AGENTS.md, GEMINI.md, CLAUDE.md, or an always-on Cursor
     rule. Fill in the STORE id and the fallback memory slot. -->

## Portable skills

This machine keeps portable skills in `~/.molt/skills/`. Each one is a folder
with a stable procedure (`SKILL.md`) and an eval rubric (`EVAL.md`).

```text
STORE: gist <gist-id>
MEMORY SLOT: <file this harness loads — e.g. ~/.codex/AGENTS.md or ./AGENTS.md>
```

Before starting a task that matches a skill below:

1. Load `<skill>.md` from the gist:
   `gh gist view <gist-id> --filename <skill>.md --raw`.
2. If the file is missing, create it from the skill's **Seed rules** as
   **Probation**, then read it back.
3. Obey **Active** rules; treat **Probation** as experiments; ignore **Retired**.
4. After the task, re-read the gist file and write back at most one rule change
   with dated evidence. Read it back to confirm.

If the gist is unreachable, use the `molt:<skill>` block in the memory slot,
mark it `unsynced: true`, and reconcile on the next reachable run. Never create a
separate rules file.

| Task | Skill |
|---|---|
| A request is vague, large, or ambiguous | `planning` |
| Something fails and the cause is not obvious | `debugging` |
| Reviewing a diff or pull request | `code-review` |
| Tightening or rewriting prose | `writing-edit` |
| Research, comparison, or a briefing | `research-brief` |
| Staging or writing a commit message | `commit-hygiene` |

If no skill matches, work normally. Do not force a skill onto a task.
