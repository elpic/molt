# Harnesses

The skill format is deliberately boring: a folder with `SKILL.md` and `EVAL.md`.
Anything that can read a file can use it. The learned rules live in a shared
[gist](artifact.md); topic knowledge lives beside them (`topic-<slug>.md`,
indexed by `index.md`); harness memory is the offline fallback.

```text
        ~/.molt/skills/<name>/              shared gist
        ├── SKILL.md                        <skill>.md
        └── EVAL.md                         (one file per skill)
                 ▲                                 ▲
                 │                                 │
        ┌────────┴─────────┐              ┌────────┴────────┐
   Claude Code         OpenCode       gh / Gist API    fallback: memory block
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

## Reaching the gist

| Harness | How it reaches the gist | Fallback memory slot |
|---|---|---|
| Claude Code | shell + `gh`, or GitHub MCP | `~/.claude/CLAUDE.md` |
| OpenCode | shell + `gh`, or GitHub MCP | `~/.config/opencode/AGENTS.md` |
| Codex | shell + `gh`, or GitHub MCP | `~/.codex/AGENTS.md` |
| Pi | shell + `gh` | `./AGENTS.md` or `~/.pi/AGENTS.md` |
| Gemini CLI | shell + `gh` | `~/.gemini/GEMINI.md` |
| Cursor | shell + `gh`, or GitHub connector | `.cursor/rules/molt.mdc` or `./AGENTS.md` |
| Claude.ai | GitHub connector, if enabled | an artifact in that chat/project |
| Anything else | `gh`/HTTP | its instruction file |

A harness that can load skills but cannot reach GitHub still works: it uses the
memory fallback and marks the block `unsynced`. The next gist-capable harness
reconciles it.

## Claude.ai, specifically

Claude.ai is the one place where "memory" means something different:

- an **artifact** lives in a conversation and can be updated in later turns of
  that conversation;
- **project knowledge** is readable by the model but not writable;
- **account memory** has no public write API.

So an artifact can be a Claude.ai-only rules document, but it cannot be the shared
artifact that Claude Code and Codex read. If Claude.ai has a GitHub connector,
point it at the same gist. Otherwise treat its artifact as a local fallback and
accept that it diverges.

## Native skill folders

Claude Code and OpenCode read the frontmatter in `SKILL.md` to decide when a
skill is relevant, then let the agent open the file. `EVAL.md` is opened the same
way. The rules are in the gist.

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
Before a task that matches a skill below, load its file from the gist named in
the STORE line, follow the procedure, and write the change back afterwards.
```

The full block is [`agents-router.md`](agents-router.md). Keep it short: it is an
index, not a copy of the skills.

## Commands

`commands/molt/` holds static prompt files. The installer links them into the
harness command directory, so `/molt/inspect` and friends exist without a
runtime. The body names the protocol file to follow; it does not execute code.

| Harness | Directory | Invocation |
|---|---|---|
| Claude Code | `~/.claude/commands/molt/` | `/molt:inspect` |
| OpenCode | `~/.config/opencode/commands/molt/` | `/molt/inspect` |

Claude Code namespaces subdirectories with `:`; OpenCode uses `/`. The files are
otherwise identical, with `description` as the only shared metadata.
`disable-model-invocation: true` keeps Claude from running a command on its own;
OpenCode ignores it.

Do not add shell injection blocks to a command. They run outside the tool
permission flow and are not portable across harnesses. If a command needs data,
tell the agent to read it with its own tools.

## Divergence and reconciliation

The gist is shared, so the happy path does not diverge. Divergence appears only
in the fallback: a harness without GitHub access writes an `unsynced` block.
Reconcile it on the next reachable run — see
[`memory.md#reconciling`](memory.md#reconciling).

## Multiple machines

The gist is remote, so a new machine needs only the pack and `gh` auth:

```bash
git clone https://github.com/elpic/molt ~/.molt
```

The rules are already there. No copy step.

## Adding a harness

1. Find how it discovers instructions and whether it can run `gh` or reach the
   Gist API.
2. Point the skill mechanism at `~/.molt/skills/`.
3. Set its fallback memory slot in the router.
4. Test with the prompt in [`install.md`](../install.md#verifying-it-loaded).
5. Send a PR to this page with the mechanism and the path you verified.

No code is required, which is the point.
