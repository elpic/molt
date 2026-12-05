# molt — agent router

<!-- Append this block to AGENTS.md, GEMINI.md, CLAUDE.md, or an always-on Cursor
     rule. Set the memory slot below to the file the harness actually loads. -->

## Portable skills

This machine keeps portable skills in `~/.molt/skills/`. Each one is a folder
with a stable procedure (`SKILL.md`) and an eval rubric (`EVAL.md`).

MEMORY SLOT: `<path this harness loads — e.g. ~/.codex/AGENTS.md or ./AGENTS.md>`

Before starting a task that matches a skill below:

1. Find the block `molt:<skill>` in this harness's memory. It is loaded
   automatically; if it is not in context, open the memory slot above or use the
   memory search tool.
2. If the block is missing, write it from the skill's **Seed rules** as
   **Probation**, then read it back to confirm retrieval.
3. Obey **Active** rules; treat **Probation** as experiments; ignore **Retired**.
4. After the task, re-read the block and write back at most one rule change with
   dated evidence. Keep the `<!-- molt:<skill>:start -->` / `:end` markers.

Never create a separate rules file. This harness's memory is the artifact.
Another harness learning different rules is expected.

| Task | Skill |
|---|---|
| A request is vague, large, or ambiguous | `planning` |
| Something fails and the cause is not obvious | `debugging` |
| Reviewing a diff or pull request | `code-review` |
| Tightening or rewriting prose | `writing-edit` |
| Research, comparison, or a briefing | `research-brief` |
| Staging or writing a commit message | `commit-hygiene` |

If no skill matches, work normally. Do not force a skill onto a task.
