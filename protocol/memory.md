# Harness memory

The artifact is the harness's **own persistent memory** — the file it loads at
the start of every session (`CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, or the
equivalent memory tool). Nothing is stored next to the skill. Nothing is pushed
to a second repo.

That is what makes retrieval work: the harness loads the memory automatically, so
the rules are in context before the skill runs. A new session, a new day, a new
machine with the same memory file — the rules come back.

## The block

One managed block per skill:

```markdown
<!-- molt:debugging:start -->
### molt: debugging

updated: 2026-12-05

#### Active

- **D1** · 0.9 · Reproduce the failure before changing anything. — confirmed 2026-12-05
- **D2** · 0.85 · Read the full error before forming a hypothesis. — confirmed 2026-12-04

#### Probation

- **D7** · 0.5 · Log the failing run's seed before bisecting a flaky test. — 2026-12-05

#### Retired

- ~~D3~~ — replaced by D7 (2026-11-20)
<!-- molt:debugging:end -->
```

The markers are the contract. The skill replaces what is between them and touches
nothing else in the file.

Keep entries compact: one line per rule, one short evidence clause. The memory is
loaded on every session, so length is a real cost. Retired rules collapse to one
line.

## Where the memory lives

| Harness | Memory slot | Retrieved by |
|---|---|---|
| Claude Code | `~/.claude/CLAUDE.md` (user) or `./CLAUDE.md` (project) | loaded every session |
| OpenCode | `~/.config/opencode/AGENTS.md` or `./AGENTS.md` | loaded every session |
| Codex | `~/.codex/AGENTS.md` or `./AGENTS.md` | loaded every session |
| Pi | `./AGENTS.md` or `~/.pi/AGENTS.md` | loaded every session |
| Gemini CLI | `~/.gemini/GEMINI.md` or `./GEMINI.md` | loaded; `save_memory` writes it |
| Cursor | `.cursor/rules/molt.mdc` or `./AGENTS.md` | loaded as a project rule |
| Other | whatever file it loads | loaded |

Two scopes, pick one per harness and stay with it:

- **User-level** (`~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md`, `~/.gemini/GEMINI.md`):
  the skill remembers across every project. More context cost.
- **Project-level** (`./AGENTS.md`, `./CLAUDE.md`, `.cursor/rules/`): the skill
  remembers only in that project, and the rules are reviewed with the code.

Divergence between harnesses is **expected and accepted**. Each harness has its
own memory; the same skill will learn different rules in Claude Code and Codex.
That is the cost of using native memory instead of a central store.

## Reading

1. The harness has already loaded its memory. Look for `molt:<skill>` in context.
2. If it is not there, open the memory slot and read the block. If the harness
   has a memory search tool, search for `molt:<skill>` first.
3. If the block is missing, seed it from `SKILL.md` as Probation.
4. If the memory cannot be read or written, say so. Do not invent a local rules
   file.

## Writing

1. Re-read the block (the harness may have refreshed it).
2. Replace only the content between the markers.
3. If the block is absent, append the whole block at the end of the memory file.
4. Keep the marker comments exactly as they are.
5. Read the block back to confirm the change is retrievable.
6. Never rewrite the rest of the memory file.

One change per run, with dated evidence. At most 25 active rules per skill.

## Persistence and retrieval check

A write is not done until a read proves it:

```text
write block → read block back → confirm the rule is there
```

At the next session, the harness loads memory again. If the block is absent, the
write did not persist — report that instead of silently re-seeding.

## Size budget

Memory is context. Keep it small:

- 25 active rules max per skill;
- one line per rule;
- evidence is a short clause, not a paragraph;
- retired rules are one line;
- if a block passes ~40 lines, prune before adding.

## What not to put in memory

- Secrets, tokens, cookies, session data.
- Transcripts, user messages, customer data.
- Opinions about people. Rules describe work.

Memory can sync across devices or be shared by the harness. Treat it as
semi-public.

## Failure modes

| Failure | Response |
|---|---|
| Memory file read-only | report; propose the change in chat |
| No memory tool and no writable file | the skill still works from seeds; say it cannot learn |
| Block missing after a write | report the failed persistence; do not pretend |
| Two harnesses disagree | accepted; they are separate brains |
| Block too large | prune before adding; retire, merge, or drop stale seeds |
