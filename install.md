# Install

There is no installer. Clone once, point your harness at the skills, and give it
a store to write to.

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

Copying is safe now: the rules are not in the folder, so a copy and the original
still share one store.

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

Paths for Codex, Pi, and Gemini are their config directories. If your build reads
a project-level `AGENTS.md`/`GEMINI.md` instead, use that.

## 2. Give it a store

The agent needs somewhere remote and writable to keep what it learns. Pick one:

**GitHub private repo (default).** Zero new services, full history:

```bash
gh repo create <you>/molt-state --private --add-readme
```

Then edit the `STORE:` line in the router block you appended to say:

```text
STORE: GitHub repo <you>/molt-state, path rules/<skill>.md
```

The GitHub MCP server or `gh` reads and writes it. Pass the file `sha` when
updating.

**Notion.** Create a `molt rules` database with one page per skill; point the
router at it.

**MCP memory server.** Use one entry per skill, keyed `molt/<skill>`.

Recipes and trade-offs: [`store/README.md`](store/README.md). Do not use a local
file; the pack is read-only by design.

## Verifying it loaded

Ask the agent:

> Which molt skill would you use to debug a failing test? Load its rules from the
> store and tell me what `D1` says and where the document lives.

A working install names `debugging`, quotes a rule, and gives you a store
location. On a fresh store it should offer to create the document from the seed
rules.

## Updating the pack

```bash
cd ~/.molt && git pull
```

Learning is untouched because it lives in the store. This is the main reason the
rules are not stored next to the skills.

## Moving to another machine

```bash
git clone https://github.com/elpic/molt ~/.molt
```

Re-add the symlinks or router and keep the same store credentials. The brain is
already there.

## Uninstall

```bash
rm -rf ~/.molt
find ~/.claude/skills ~/.config/opencode/skills -maxdepth 1 -type l -delete
```

Then delete the router block from whichever `AGENTS.md` or `GEMINI.md` you edited.
Your store is untouched — delete it separately if you want the learning gone.
