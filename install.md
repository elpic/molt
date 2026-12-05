# Install

There is no installer and no external store. Clone once, point your harness at
the skills, and let it use its own memory.

```bash
git clone https://github.com/elpic/molt ~/.molt
```

## 1. Load the skills

### Claude Code

```bash
mkdir -p ~/.claude/skills
for d in ~/.molt/skills/*/; do
  [ "$(basename "$d")" = "_template" ] && continue
  ln -sfn "$d" ~/.claude/skills/
done
```

Project-scoped instead of global: use `.claude/skills/` in the repo.

If your build does not follow directory symlinks, copy instead:

```bash
cp -R ~/.molt/skills/* ~/.claude/skills/
```

### OpenCode

```bash
mkdir -p ~/.config/opencode/skills
for d in ~/.molt/skills/*/; do
  [ "$(basename "$d")" = "_template" ] && continue
  ln -sfn "$d" ~/.config/opencode/skills/
done
```

Project-scoped: `.opencode/skills/`.

### Codex, Pi, Gemini CLI, Cursor, and other AGENTS.md harnesses

Append the router to the instruction file your harness reads:

```bash
# Codex
cat ~/.molt/protocol/agents-router.md >> ~/.codex/AGENTS.md

# Pi
cat ~/.molt/protocol/agents-router.md >> ~/.pi/AGENTS.md

# Gemini CLI
cat ~/.molt/protocol/agents-router.md >> ~/.gemini/GEMINI.md

# Generic / project-scoped
cat ~/.molt/protocol/agents-router.md >> AGENTS.md
```

For Cursor, either append the router to `AGENTS.md` or save it as
`.cursor/rules/molt.mdc` with `alwaysApply: true` prefixed.

Open the router after appending and set the `MEMORY SLOT:` line to the file your
harness actually loads.

## 2. Confirm the memory slot

The skill writes its learned rules into the same file the router lives in. Use a
slot you know the harness loads:

| Harness | Slot |
|---|---|
| Claude Code | `~/.claude/CLAUDE.md` (all projects) or `./CLAUDE.md` |
| OpenCode | `~/.config/opencode/AGENTS.md` or `./AGENTS.md` |
| Codex | `~/.codex/AGENTS.md` or `./AGENTS.md` |
| Pi | `./AGENTS.md` or `~/.pi/AGENTS.md` |
| Gemini CLI | `~/.gemini/GEMINI.md` or `./GEMINI.md` |
| Cursor | `.cursor/rules/molt.mdc` or `./AGENTS.md` |

Claude Code and OpenCode already have user-level memory files on this machine, so
there is nothing to create. For Codex, Pi, or Gemini, create the file if it does
not exist:

```bash
touch ~/.codex/AGENTS.md   # or ~/.pi/AGENTS.md, ~/.gemini/GEMINI.md
```

User-level means the skill remembers across every project. Project-level means it
remembers only in that repo and the rules travel with the code. Pick one per
harness and stay with it.

Details and the block format: [`protocol/memory.md`](protocol/memory.md).

## Verifying it loaded

Start a **new session** and ask:

> What does `molt:debugging` remember? Read it from memory and quote the first
> rule.

A working install finds the block and quotes a rule. If the block is missing, it
should offer to seed it from `SKILL.md`. Write a test rule, close the session,
open a new one, and ask again — that is the persistence check.

## Updating the pack

```bash
cd ~/.molt && git pull
```

Learning is untouched because it lives in harness memory, not in this folder.

## Moving to another machine

```bash
git clone https://github.com/elpic/molt ~/.molt
```

Re-add the symlinks or router, and bring your harness memory with you (dotfiles,
vendor sync, or a copy). The rules are only as portable as the harness's memory.

## Uninstall

```bash
rm -rf ~/.molt
find ~/.claude/skills ~/.config/opencode/skills -maxdepth 1 -type l -delete
```

Then remove the `molt:<skill>` blocks and the router block from the memory file.
Deleting the blocks deletes the learning, which is the point: it lives there.
