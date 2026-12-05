# molt — agent router

<!-- Append this block to AGENTS.md, GEMINI.md, or an always-on Cursor rule. -->

## Portable skills

This machine keeps portable skills in `~/.molt/skills/`. Each one is a folder
with a stable procedure (`SKILL.md`) and an eval rubric (`EVAL.md`).

**The rules are not in the folder.** They live in the rule store at:

```text
STORE: <fill in — e.g. GitHub repo you/molt-state, path rules/<skill>.md>
```

Before starting a task that matches a skill below:

1. Open `~/.molt/skills/<name>/SKILL.md` and `EVAL.md`.
2. Load the rule document keyed `<name>` from the store. If it is missing, seed
   it from the **Seed rules** section as Probation and tell the user where it
   went. If the store is unreachable, say so — never write a local copy.
3. Follow the procedure. Obey **Active** rules; treat **Probation** as
   experiments; ignore **Retired**.
4. Score the run with `EVAL.md`.
5. Re-read the store document, then write back at most one rule change with
   dated evidence. Retire rules; never delete history.

| Task | Skill |
|---|---|
| A request is vague, large, or ambiguous | `planning` |
| Something fails and the cause is not obvious | `debugging` |
| Reviewing a diff or pull request | `code-review` |
| Tightening or rewriting prose | `writing-edit` |
| Research, comparison, or a briefing | `research-brief` |
| Staging or writing a commit message | `commit-hygiene` |

If no skill matches, work normally. Do not force a skill onto a task.
