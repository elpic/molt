# Install

## One command

For Claude Code and OpenCode:

```bash
curl -fsSL https://elpic.github.io/molt/install.sh | bash
```

It clones into `~/.molt`, symlinks the skills, commands, and the OpenCode status
plugin into both harnesses, creates a
secret gist if `gh` is authenticated, seeds every skill file from its `SKILL.md`
seed rules as Probation, and writes the `STORE:` pointer into
`~/.claude/CLAUDE.md` and `~/.config/opencode/AGENTS.md`. The status plugin
shows `Using molt <skill> — N active, M probation` when a skill loads.

```bash
# reuse an existing gist (id or URL)
curl -fsSL .../install.sh | bash -s -- --store <gist-id>
# or keep the store in a local directory
curl -fsSL .../install.sh | bash -s -- --store file:~/molt-store
# or use any program that implements protocol/backend.md
curl -fsSL .../install.sh | bash -s -- --store "cmd python3 ~/molt-backend.py"
# skills only, configure the store later
curl -fsSL .../install.sh | bash -s -- --no-store
# start from empty skill files; the first run of each skill seeds them
curl -fsSL .../install.sh | bash -s -- --no-seed
# keep extra files in the gist instead of pruning them
curl -fsSL .../install.sh | bash -s -- --no-prune
# preview
curl -fsSL .../install.sh | bash -s -- --dry-run
# one harness only
curl -fsSL .../install.sh | bash -s -- --no-opencode
```

The script is idempotent: re-running pulls the pack and updates the config block
in place. Before seeding, it renames a legacy `<skill>.yml` to
`rules-<skill>.yml` and reads the new file back before removing the old one, so
learned rules survive the upgrade. It then prunes the gist to the expected set,
removing a stray `README.md`, an empty `index.md`, and files that no skill owns.
Seeding is additive: a `rules-<skill>.yml` that already exists is never
overwritten. It never writes a rules file.

A legacy `<skill>.md` cannot be renamed automatically, because the Markdown has to
be converted to YAML first. When one is present the installer reports it and
skips seeding and pruning for that run, so nothing is replaced by fresh seeds and
nothing is deleted. Convert it with `scripts/migrate_rule_store.py`, then run the
installer again.

## Manual setup

There is no installer beyond the bootstrap; the skills are files. Each folder has
`SKILL.md` (general procedure and seed rules), `EVAL.md` (success rubric), and
`LEARNING.md` (the first-class learning loop). Clone once and point your harness
at them.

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

### Commands

The installer links every prompt file in `~/.molt/commands/molt/`:

<!-- molt:commands:start -->
| Command | Claude Code | OpenCode | Purpose |
|---|---|---|---|
| inspect | `/molt:inspect [scope] [--open]` | `/molt/inspect [scope] [--open]` | List skills, rule counts, topics, confidence, and flags. Add `--open` to open the store in the browser. |
| add | `/molt:add <skill> <rule>` | `/molt/add <skill> <rule>` | Write one rule with dated evidence, then read it back and prove it persisted. |
| review | `/molt:review <skill>` | `/molt/review <skill>` | Score one skill and propose confirm, refine, or retire changes before writing. |
| sync | `/molt:sync` | `/molt/sync` | Merge unsynced fallback blocks at session start or on demand. |
| doctor | `/molt:doctor` | `/molt/doctor` | Check the pack, links, store pointer, and backend reachability. |
| new | `/molt:new <name>` | `/molt/new <name>` | Scaffold a local skill without touching the shared pack. |
| history | `/molt:history [skill] [--limit N] [--diff]` | `/molt/history [skill] [--limit N] [--diff]` | Read the store's revisions and the evidence item behind each rule change. |
| clear | `/molt:clear <skill\|topic\|seeds\|all>` | `/molt/clear <skill\|topic\|seeds\|all>` | Remove a skill, a topic, the seed-only files, or everything. A versioned backend keeps every revision. |
| eval | `/molt:eval [--since N] [--strict] [--json]` | `/molt/eval [--since N] [--strict] [--json]` | Score whether the store is evolving: evidence, additions, retirements, confidence, stale rules, and topics past review. `--strict` fails when a skill stalls. |
| evals | `/molt:evals [skill] [--filter-pattern <regex>]` | `/molt/evals [skill] [--filter-pattern <regex>]` | Run the YAML behavior cases: input plus expected output, through promptfoo and OpenCode, with a pass-rate history that shows whether prompts improved. |
<!-- molt:commands:end -->

Commands are prompts, not a runtime. They use the tools the agent already has.
Skip them with `--no-commands`. Each command has a page at
[`elpic.github.io/molt/docs/commands`](https://elpic.github.io/molt/docs/commands/).

Manual link:

```bash
mkdir -p ~/.claude/commands/molt ~/.config/opencode/commands/molt
for f in ~/.molt/commands/molt/*.md; do
  ln -sfn "$f" ~/.claude/commands/molt/
  ln -sfn "$f" ~/.config/opencode/commands/molt/
done
```

Local changes live in `~/.molt-local/`: `skills/` for local skills,
`evals/suites/` and `evals/checks.py` for local behavior cases and checker
overrides, and `evals/history.jsonl` for their pass rates. The installer links
the skills, so they survive `git pull`. `/molt:new <name>` scaffolds one there.
Local evals run with `scripts/run-evals.sh --local`.

`~/.molt` is a read-only clone. The installer refuses to update if it has local
changes and points at the local layer instead.

## 2. Create the shared artifact

One secret gist holds one file per skill and one file per topic, plus the
`molt.md` store README. Nothing else: no other `README.md`, and `topics.yml` only
once a topic exists. `molt.md` sorts before the rule files, and GitHub names the
gist after its first file, so the header reads `molt`.

```bash
mkdir -p /tmp/molt
bash ~/.molt/scripts/seed-store.sh --dir /tmp/molt   # molt.md + rules-<skill>.yml
gh gist create --desc "molt" /tmp/molt/molt.md /tmp/molt/rules-*.yml
```

Copy the id from the printed URL (the last path segment) into the router's
`STORE:` line:

```text
STORE: gist 0123456789abcdef0123456789abcdef
```

`gh gist create` makes a **secret** gist by default. Secret means unlisted, not
private: anyone with the URL can read it. Do not put client names, credentials,
or internal incidents in it.

The first run of each skill adds `rules-<skill>.yml` to the gist from its seed rules.
Topic files are added when a task needs knowledge that is not there yet.

### Other backends

A gist is the default, not a requirement. `--store file:<path>` keeps the same
file set in a local directory, which suits a private store on one machine.
`--store "cmd <program>"` uses any program that implements the CLI in
[`protocol/backend.md`](protocol/backend.md): SQLite, S3, a private API, or a
Python file. The rule format and the file set do not change.

Every skill and command calls `scripts/store.sh`, never `gh` directly, so
switching the backend needs no change above it. `scripts/backend-template.py`
is the reference implementation to copy.

## 2b. Topic knowledge

There is nothing to configure. Before acting, the skill lists the gist files,
reads `topics.yml` if it exists, and loads the topics the task touches. If a
central topic is missing, it researches 1–3 primary sources, writes
`topic-<slug>.md`, and adds an entry to `topics.yml` — creating it with
`version: 1` and an empty `topics` list with that first topic.

The first software task that needs architectural guidance will create
`topic-hexagonal-architecture.md` (or whatever the task actually needs). The
point is that the system learns the subject, not only the procedure. Format and
guardrails: [`protocol/topics.md`](protocol/topics.md).

## 3. Set the fallback slot

If GitHub is unreachable, the skill writes a block to the harness's own memory.
Put that file in `MEMORY SLOT:`:

| Harness | Fallback slot |
|---|---|
| Claude Code | `~/.claude/CLAUDE.md` or `./CLAUDE.md` |
| OpenCode | `~/.config/opencode/AGENTS.md` or `./AGENTS.md` |
| Codex | `~/.codex/AGENTS.md` or `./AGENTS.md` |
| Pi | `./AGENTS.md` or `~/.pi/AGENTS.md` |
| Gemini CLI | `~/.gemini/GEMINI.md` or `./GEMINI.md` |
| Cursor | `.cursor/rules/molt.mdc` or `./AGENTS.md` |

Claude.ai is different: an artifact is conversation-scoped and not writable
through a public API. If Claude.ai has a GitHub connector, use the gist;
otherwise treat its artifact as a Claude-only fallback.

## Verifying it loaded

Start a **new session** and ask:

> Read `rules-debugging.yml` from the molt gist and quote the first `active` rule.

A working install reads the gist (or the fallback block) and quotes a rule. If
the file is missing, it should offer to seed it.

Then test persistence:

1. add one rule with evidence;
2. write it back;
3. close the session;
4. open a new one and ask for the same rule.

If it is there, the gist is the brain. If the gist was unreachable, the block
should say `unsynced: true`, and the next reachable run should merge it.

Test topic learning:

> Use the debugging skill on this task, and name the topics you loaded.

A working system names at least one topic from the store, applies it after the
fit check, and updates at most one topic file afterwards. On a fresh gist it
should offer to create the topic file with sources.

## Updating the pack

```bash
cd ~/.molt && git pull
```

The rules are in the gist, so updating the pack never touches them.

If a run that pulls a newer installer stops with
`BOOTSTRAP_ARGS[@]: unbound variable`, the old copy was already running when it
updated the pack. Run the same command again; the fixed copy is on disk by then.

To replace seed-only skill files from an older install with the curated seeds,
run `~/.molt/scripts/seed-store.sh --reseed` once. Files with real evidence are
left alone. On the next install, a legacy `<skill>.yml` is renamed to
`rules-<skill>.yml` before seeding, so its rules are kept. A legacy `<skill>.md`
stops seeding and pruning until it is converted with
`scripts/migrate_rule_store.py`. A stray `README.md` and an empty `index.md` are
pruned; `--no-prune` keeps them.

## Moving to another machine

```bash
git clone https://github.com/elpic/molt ~/.molt
```

Authenticate `gh`, re-add the symlinks or router, and use the same gist id. The
rules are already there.

## Uninstall

```bash
rm -rf ~/.molt ~/.molt-local
find ~/.claude/skills ~/.config/opencode/skills -maxdepth 1 -type l -delete
find ~/.claude/commands/molt ~/.config/opencode/commands/molt -maxdepth 1 -type l -delete 2>/dev/null
```

Remove the router block from the memory file. Delete the gist separately if you
want the learning gone.
