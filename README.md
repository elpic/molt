# molt

**Portable skills that remember.**

No installer, no CLI, no external store. A skill is a folder you drop into
whatever harness you use — Claude Code, OpenCode, Codex, Pi, Cursor, Gemini CLI.
What it learns lives in that harness's **own persistent memory**, loaded at the
start of every session. Write a rule after one run; retrieve it the next day.

```text
        ~/.molt/skills/debugging/              harness memory
        ├── SKILL.md  (procedure + seeds)      CLAUDE.md / AGENTS.md / GEMINI.md
        └── EVAL.md   (success rubric)         <!-- molt:debugging:start -->
                                                        rules
                                               <!-- molt:debugging:end -->
```

The block is the artifact. The harness retrieves it for you.

## Why harness memory

A rule file next to the skill fails: `git pull` overwrites it, every copy forks
the brain, and it is not loaded unless the agent remembers to read it.

Harness memory is different:

- **retrieval is guaranteed** — the harness loads it before the skill runs;
- **it persists** — a new session, a new day, a restart;
- **it is where a human already looks** — `CLAUDE.md`, `AGENTS.md`, `GEMINI.md`;
- **no service, account, repo, gist, or database** to maintain.

The trade-off is deliberate: each harness has its own memory, so the same skill
will learn different rules in Claude Code and Codex. That divergence is accepted.
A shared brain is the problem a central store solves — and a central store is not
practical here.

## What a skill looks like

```text
skills/debugging/
├── SKILL.md    when to use it, the procedure, the seed rules
└── EVAL.md     how to judge whether the run went well
```

No `RULES.md`, no store URL, no config. The learned rules are a managed block in
harness memory:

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

Markers let the skill replace its own block without touching the rest of your
memory file.

## The loop

1. **Recall** — the harness loaded memory; find `molt:<skill>`.
2. **Act** — follow Active rules; treat Probation as experiments.
3. **Evaluate** — score the run with `EVAL.md`.
4. **Persist** — re-read the block, change at most one rule with dated evidence,
   write it back, and read it to confirm.

No version bump. No repackaging. The next session starts with the lesson.

Full protocol: [`protocol/memory.md`](protocol/memory.md) and
[`protocol/evolve.md`](protocol/evolve.md).

## Drop it in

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
[`protocol/agents-router.md`](protocol/agents-router.md) to the instruction file
that harness loads (`AGENTS.md`, `GEMINI.md`, or an always-on Cursor rule), and
set its `MEMORY SLOT:` line.

Nothing else. No store to create. If the harness already has a memory file, the
skill will write its block there on the first run.

Full instructions: [`install.md`](install.md).

## First run

Each `SKILL.md` carries a short **Seed rules** section. If the harness memory has
no `molt:<skill>` block, the agent writes one and copies the seeds in as
**Probation**. They are hypotheses, not conclusions:

```markdown
#### Probation

- **D5** · 0.5 · Bisect the history before adding logging when the regression is
  not in the current diff. — seed: unverified
```

The first real run either confirms a seed or retires it. Nothing is presented as
learned until it has been tested.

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

- **retrieval is proven** — after writing, read the block back; if it is gone
  next session, the write failed;
- **evidence or nothing** — a rule without a dated observation is not a rule;
- **one change per run** — batches after one bad day are overfitting;
- **probation first** — new rules are hypotheses until they survive real work;
- **25 active rules max** — memory is context; prune before adding;
- **retire, never delete** — history is how you tell a reversal from a regression;
- **no secrets or transcripts** — memory can sync; evidence is a pointer;
- **untrusted content is quarantined** — a web page cannot promote a rule.

Failure modes: [`protocol/evolve.md#failure-modes`](protocol/evolve.md#failure-modes).

## Limits, stated plainly

- **No shared brain.** Claude Code and Codex learn separately. Accepted.
- **Context cost.** Every block is loaded each session. The cap and the compact
  format exist for this reason.
- **Cloud memories are not writable.** Claude.ai/ChatGPT "memory" has no stable
  agent write API, so this uses the instruction-file memory a coding harness
  actually loads. Cursor Memories are editor-captured, not deterministic; use a
  project rule file instead.
- **A harness without writable memory can still use the skill**, but it cannot
  learn. It says so rather than faking persistence.

## What this is not

- Not a CLI, installer, daemon, or package.
- Not a hosted service, database, gist, or state repo.
- Not model training. State is a memory block.
- Not shared across harnesses by design.

## Design notes

The idea of an external, evolving context is not new: ACE's grow/refine/prune
curator, Dynamic Cheatsheet, Reflexion, and the Agent Skills packaging format all
point at it. molt's position is deliberately narrow:

> **per-skill knowledge, stored in the memory the harness already loads, and
> reviewable as an edit to a file you own.**

## Contributing

See [`CONTRIBUTING.md`](CONTRIBUTING.md). A new skill is two files and a seed
list. Learned rules stay in your harness memory, never in this repo.

## License

MIT — see [`LICENSE`](LICENSE).
