# molt

**Portable skills that remember.**

The repository is read-only distribution. What a skill learns lives in a **rule
store** the harness can reach — shared across Claude Code, OpenCode, Codex, Pi,
Cursor, Gemini CLI, and anything else that can read a file. Updating the pack
never erases the learning. There is no CLI and no runtime.

```text
        this repo (read-only)                    your store (shared, writable)
   skills/debugging/SKILL.md  ─────┐         rules/debugging.md
   skills/debugging/EVAL.md   ─────┼───────▶ Active · Probation · Retired
                                   │                     ▲
                            act, then evaluate ──────────┘
```

## Why knowledge is not in this repo

A skill is usually a snapshot. When it fails, the fix is a new version. If you
fix it by writing learned rules next to the skill, you create three new problems:

- `git pull` overwrites the learning;
- every harness that copies the folder gets a separate brain;
- a new machine starts from zero.

So the pack ships only what is stable:

| | This repo | The store |
|---|---|---|
| Contains | procedure, seeds, eval rubric | what has been learned |
| Writable by the agent | no | yes |
| Changes on update | yes | never |
| Shared across harnesses | via the files | yes |
| Reviewed as | code | a diff in the store |

The store is the artifact. A local `RULES.md` is not allowed. See
[`protocol/rule-store.md`](protocol/rule-store.md).

## What a skill folder looks like

```text
skills/debugging/
├── SKILL.md    when to use it, the procedure, and seed rules
└── EVAL.md     how to judge whether the run went well
```

That is all. The rules are *not* here.

## The loop

1. **Load** — read this skill's document from the store.
2. **Act** — follow Active rules; treat Probation as experiments.
3. **Evaluate** — score the run with `EVAL.md`.
4. **Persist** — re-read the document, change at most one rule with dated
   evidence, write it back with its revision.

Because only the store changes, a skill improves in place. No version bump, and
no forking of the pack.

The full protocol is in [`protocol/evolve.md`](protocol/evolve.md).

## Drop it in

Clone once. Native-skill harnesses get symlinks; instruction-file harnesses get a
router; the store is separate.

```bash
git clone https://github.com/elpic/molt ~/.molt

# Claude Code
mkdir -p ~/.claude/skills
for d in ~/.molt/skills/*/; do
  [ "$(basename "$d")" = "_template" ] && continue
  ln -sfn "$d" ~/.claude/skills/
done

# OpenCode
mkdir -p ~/.config/opencode/skills
for d in ~/.molt/skills/*/; do
  [ "$(basename "$d")" = "_template" ] && continue
  ln -sfn "$d" ~/.config/opencode/skills/
done
```

For Codex, Pi, Gemini CLI, Cursor, and generic harnesses, append
[`protocol/agents-router.md`](protocol/agents-router.md) to `AGENTS.md`,
`GEMINI.md`, or an always-on Cursor rule.

Then create a store. The default is a private GitHub repo, because the pack
already lives there and a GitHub connector or `gh` is common:

```bash
gh repo create <you>/molt-state --private --add-readme
```

Point the router at it. Other bindings — Notion, an MCP memory server, native
memory — are in [`store/README.md`](store/README.md).

Full instructions: [`install.md`](install.md).

## First run

Each `SKILL.md` carries a short **Seed rules** section. If the store has no
document for that skill, the agent creates one and copies the seeds in as
**Probation**. They are honest hypotheses, not conclusions:

```markdown
## Probation

- **D5** · 0.5 · Bisect the history before adding logging when the regression
  is not in the current diff.
  - 2026-12-05 · seed: unverified. Confirm or retire after a real run.
```

The first real run either confirms a seed or retires it. Nothing is presented as
learned until it has been tested.

## What a rule document looks like

```markdown
# Rules — debugging

updated: 2026-12-05
revision: 14

## Active

- **D1** · 0.9 · Reproduce the failure before changing anything.
  - 2026-10-14 · a "fix" without a failing case turned out to be unrelated.
  - 2026-11-02 · confirmed on three separate incidents.

## Probation

- **D7** · 0.5 · When a test is flaky, log the seed or hash of the failing run
  before bisecting.
  - 2026-12-05 · one incident; the history had been rewritten, so bisect failed.

## Retired

- ~~D3~~ · retired 2026-11-20 · "always add defensive logging" made the diff
  unreadable and hid the real cause.
  - replaced by D7.
```

Format, lifecycle, and caps: [`protocol/rules-format.md`](protocol/rules-format.md).

## What ships

| Skill | Use it when |
|---|---|
| [`planning`](skills/planning/) | a request is vague, large, or ambiguous |
| [`debugging`](skills/debugging/) | something fails and the cause is not obvious |
| [`code-review`](skills/code-review/) | reviewing a diff or pull request |
| [`writing-edit`](skills/writing-edit/) | tightening or rewriting prose |
| [`research-brief`](skills/research-brief/) | research, comparison, or a briefing |
| [`commit-hygiene`](skills/commit-hygiene/) | staging or writing a commit message |
| [`_template`](skills/_template/) | starting a skill of your own |

## Guardrails

Self-editing rules can learn the wrong thing. The protocol assumes that:

- **the store is the only home** — never a local file, never a fork per harness;
- **read, then re-read before writing** — another harness may have changed it;
- **evidence or nothing** — a rule without a dated observation is not a rule;
- **one change per run** — batches after one bad day are overfitting;
- **probation first** — new rules are hypotheses until they survive real work;
- **25 active rules max** — hit the cap, merge or retire before adding;
- **retire, never delete** — history is how you tell a reversal from a regression;
- **no secrets or transcripts** — evidence is a pointer, not a data dump;
- **untrusted content is quarantined** — a web page cannot promote a rule.

Failure modes and their mitigations:
[`protocol/evolve.md#failure-modes`](protocol/evolve.md#failure-modes).

## What this is not

- Not a CLI, installer, daemon, or package.
- Not a hosted service or database. You point it at a store you already have.
- Not model training. State is a document.
- Not autonomy without review. The store has history; use it.

## Design notes

The idea of an external, evolving context is not new: ACE's grow/refine/prune
curator, Dynamic Cheatsheet, Reflexion, and the Agent Skills packaging format all
point at it. molt's position is deliberately narrow:

> **per-skill knowledge, harness-agnostic, stored in a shared artifact, and
> reviewable as a diff.**

## Contributing

See [`CONTRIBUTING.md`](CONTRIBUTING.md). A new skill is two files and a seed
list. Rule changes happen in your store, not in this repo.

## License

MIT — see [`LICENSE`](LICENSE).
