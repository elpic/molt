# Harnesses

The skill format is deliberately boring: a folder with `SKILL.md` and `EVAL.md`.
Anything that can read a file can use it. What the skill has learned lives in the
harness's **own memory**, which is loaded automatically at session start.

```text
        ~/.molt/skills/<name>/            harness memory
        ├── SKILL.md                      CLAUDE.md / AGENTS.md / GEMINI.md
        └── EVAL.md                       └── <!-- molt:<name> --> block
                 ▲                                 ▲
                 │                                 │
        ┌────────┴─────────┐              ┌────────┴────────┐
   Claude Code         OpenCode       loaded every session, per harness
```

## Skill discovery

| Harness | Mechanism | Where the skills go |
|---|---|---|
| Claude Code | native skill folders | `~/.claude/skills/` or `.claude/skills/` |
| OpenCode | native skill folders | `~/.config/opencode/skills/` or `.opencode/skills/` |
| Cursor | `AGENTS.md`, or `.cursor/rules/*.mdc` | project root / `.cursor/rules/` |
| Codex | `AGENTS.md` | `~/.codex/AGENTS.md`, project root |
| Pi | `AGENTS.md` | `~/.pi/AGENTS.md`, project root |
| Gemini CLI | `GEMINI.md` | `~/.gemini/GEMINI.md`, project root |
| Other | any instruction file | wherever it reads |

Paths move between versions. If a harness changes its directory, the fix is a
path in the router or a symlink — not a code change.

## Memory slots

| Harness | Slot | Write | Retrieval |
|---|---|---|---|
| Claude Code | `~/.claude/CLAUDE.md` or `./CLAUDE.md` | edit file | auto-loaded |
| OpenCode | `~/.config/opencode/AGENTS.md` or `./AGENTS.md` | edit file | auto-loaded |
| Codex | `~/.codex/AGENTS.md` or `./AGENTS.md` | edit file | auto-loaded |
| Pi | `./AGENTS.md` or `~/.pi/AGENTS.md` | edit file | auto-loaded |
| Gemini CLI | `~/.gemini/GEMINI.md` or `./GEMINI.md` | `save_memory` or edit | auto-loaded |
| Cursor | `.cursor/rules/molt.mdc` or `./AGENTS.md` | edit file | loaded as a rule |
| Other | its instruction file | edit file | auto-loaded |

The block format and write procedure are in [`memory.md`](memory.md).

## Native skill folders

Claude Code and OpenCode read the frontmatter in `SKILL.md` to decide when a
skill is relevant, then let the agent open the file. `EVAL.md` is opened the same
way. The memory block is already in context.

Symlink the folder so updates are a `git pull`:

```bash
for d in ~/.molt/skills/*/; do
  [ "$(basename "$d")" = "_template" ] && continue
  ln -sfn "$d" ~/.claude/skills/
done
```

If a build does not follow symlinked directories, copy the folder.

## Instruction-file harnesses

These have no skill loader. They read one instruction file. Add the router:

```markdown
Before a task that matches a skill below, find its `molt:<skill>` block in this
harness's memory, follow the procedure, and update the block afterwards.
```

The full block is [`agents-router.md`](agents-router.md). Keep it short: it is an
index, not a copy of the skills.

## Divergence

Each harness has its own memory. The same skill will learn different rules in
Claude Code, Codex, and Gemini CLI. This is accepted: the alternative is a
central store, and that was rejected as impractical.

What you get in exchange:

- no external service, account, or repo;
- retrieval is guaranteed by the harness itself;
- the rules persist across sessions and restarts;
- each harness's memory is exactly where a human already looks.

What you give up:

- no shared brain across harnesses;
- every harness pays its own context cost;
- switching harness means the skill starts from seeds there.

## Multiple machines

The memory file travels with whatever syncs your harness config (dotfiles,
vendor sync, manual copy). The pack itself is a clone:

```bash
git clone https://github.com/elpic/molt ~/.molt
```

## Adding a harness

1. Find how it discovers instructions and where its persistent memory lives.
2. Point the skill mechanism at `~/.molt/skills/`.
3. Confirm the memory file is auto-loaded or retrievable.
4. Test with the prompt in [`install.md`](../install.md#verifying-it-loaded).
5. Send a PR to this page with the mechanism and the path you verified.

No code is required, which is the point.
