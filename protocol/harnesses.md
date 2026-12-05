# Harnesses

The skill format is deliberately boring: a folder with `SKILL.md` and `EVAL.md`.
Anything that can read a file can use it. The rules live elsewhere, in a store
the harness can read and write.

```text
        ~/.molt/skills/<name>/            your rule store
        ├── SKILL.md                      rules/<name>.md
        └── EVAL.md                       (or a Notion page, or memory)
                 ▲                                 ▲
                 │                                 │
        ┌────────┴─────────┐              ┌────────┴────────┐
   Claude Code         OpenCode      GitHub MCP        Notion / memory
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

## Store access

The store is separate from skill discovery. Use the first binding the harness
can both read and write:

| Harness | Typical store path |
|---|---|
| Claude Code | GitHub MCP, Notion connector, any MCP memory server |
| OpenCode | MCP server (GitHub, Notion, memory) |
| Codex | GitHub MCP, `gh` CLI, shell |
| Cursor | GitHub / Notion connector, MCP |
| Gemini CLI | MCP server, shell |
| Pi | MCP server, shell |
| Anything with shell | `gh api`, `git`, or a database client |

If a harness can load skills but cannot reach a writable store, it can still
*use* the skill; it just cannot learn. Say so instead of writing a local file.

Full contract: [`rule-store.md`](rule-store.md). Recipes:
[`../store/README.md`](../store/README.md).

## Native skill folders

Claude Code and OpenCode read the frontmatter in `SKILL.md` to decide when a
skill is relevant, then let the agent open the file. `EVAL.md` is opened the same
way. The rule document is fetched from the store.

Symlink the folder so updates are a `git pull`:

```bash
for d in ~/.molt/skills/*/; do
  [ "$(basename "$d")" = "_template" ] && continue
  ln -sfn "$d" ~/.claude/skills/
done
```

If a build does not follow symlinked directories, copy the folder.

## Instruction-file harnesses

These have no skill loader. They read one instruction file per project or per
user. Add the router:

```markdown
Before a task that matches a skill below, open
`~/.molt/skills/<name>/SKILL.md`, load the rule document from the store, follow
the procedure, and run the after-action step.
```

The full block is [`agents-router.md`](agents-router.md). Keep it short: it is an
index, not a copy of the skills.

## Concurrency

Two harnesses can write at once. The store must reject a stale write:

- GitHub: pass the file `sha`;
- Notion: keep a `Revision` number;
- memory/database: use the store's version or timestamp.

On rejection: re-read, merge by rule id, keep every evidence line, write again.
When in doubt, merge additively.

## Multiple machines

The store is remote, so a new machine only needs the pack and the store
credentials:

```bash
git clone https://github.com/elpic/molt ~/.molt
```

Nothing to copy by hand. The store is the same brain everywhere. Avoid two
writers on the same skill at the same time; if it happens, merge by hand.

## Adding a harness

1. Find how it discovers instructions (folder, single file, per-project rule).
2. Point that mechanism at `~/.molt/skills/` — symlink for folders, router for
   files.
3. Confirm how it reaches the store; if it cannot write, note the limitation.
4. Test with the prompt in [`install.md`](../install.md#verifying-it-loaded).
5. Send a PR to this page with the mechanism and the path you verified.

No code is required, which is the point.
