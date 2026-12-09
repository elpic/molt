# molt

**Self-evolving agent skills with one shared artifact.**

No runtime, no CLI, no state repo. A skill is a folder you drop into whatever
harness you use. What it learns lives in **one secret GitHub gist**, with one
YAML file per skill. Claude Code, OpenCode, Codex, Pi, Gemini CLI, and
Cursor read and write the same brain on any machine. If GitHub is unreachable,
the skill falls back to harness memory and reconciles later.

Live: [elpic.github.io/molt](https://elpic.github.io/molt/) · Guides:
[elpic.github.io/molt/docs](https://elpic.github.io/molt/docs/)

```text
        ~/.molt/skills/debugging/              one secret gist
        ├── SKILL.md  (procedure + seeds)      rules-debugging.yml
        ├── EVAL.md   (success rubric)         rules-planning.yml
        └── LEARNING.md (learning loop)        rules-code-review.yml
                                               ...
```

```bash
bash ~/.molt/scripts/store.sh read rules-debugging.yml
mkdir -p /tmp/molt
bash ~/.molt/scripts/store.sh write rules-debugging.yml /tmp/molt/rules-debugging.yml
```

The client resolves the backend from `STORE:`. Skills and commands never call
`gh` or the filesystem directly.

## Why a gist

| | Gist | Repo file | Local file | Harness memory |
|---|---|---|---|---|
| One-step setup | **yes** | no | yes | yes |
| Shared across harnesses | **yes** | yes | no | no |
| Shared across machines | **yes** | yes | no | vendor-dependent |
| Versioned | **yes** | yes | no | no |
| No repo layout to manage | **yes** | no | yes | yes |
| Survives `git pull` | **yes** | yes | no | — |

A gist is a single object with revisions. It is also a git repo if you ever want
to clone it, but the skill does not need to: the store client reads and writes a
gist, a directory, or a custom backend with the same commands.

## Privacy, stated plainly

`gh gist create` makes **secret** gists by default. Secret means **unlisted, not
private**: anyone with the URL can read it.

- fine for generic working rules;
- wrong for client names, internal incidents, credentials, or anything you would
  not paste into a public issue.

If the rules need real privacy, use a private repository or database. The skill
format does not change; only the transport does.

## What a skill looks like

```text
skills/debugging/
├── SKILL.md     when to use it, the general procedure, the seed rules
├── EVAL.md      how to judge whether the run went well
└── LEARNING.md  the first-class learning loop
```

No `RULES.md`, no config, no local state. The learned rules are a file in the
gist:

```yaml
version: 1
skill: debugging
prefix: D
updated: 2026-12-05
rules:
  - id: D1
    status: active
    confidence: 0.9
    rule: Reproduce the failure before changing anything.
    applies_to: [debugging]
    scope: all
    evidence:
      - date: 2026-12-05
        note: confirmed on a flaky integration test
  - id: D7
    status: probation
    confidence: 0.5
    rule: Log the failing run's seed before bisecting a flaky test.
    applies_to: [debugging, flaky-test]
    scope: all
    evidence:
      - date: 2026-12-05
        note: the bisect was inconclusive without the seed
  - id: D3
    status: retired
    confidence: 0.0
    applies_to: [debugging]
    scope: all
    evidence: []
    retired:
      date: 2026-11-20
      reason: replaced by D7
      replaced_by: D7
```

## The loop

1. **Recall** — read `rules-<skill>.yml` from the gist.
2. **Act** — follow Active rules; treat Probation as experiments.
3. **Evaluate** — score the run with `EVAL.md`.
4. **Persist** — re-read, merge by rule id, change at most one rule with dated
   evidence, write it back, and read it to confirm.

No version bump. No repackaging. The next run, in any harness, starts with the
lesson.

Full protocol: [`protocol/artifact.md`](protocol/artifact.md) and
[`protocol/evolve.md`](protocol/evolve.md).

## Drop it in

One command for Claude Code and OpenCode:

```bash
curl -fsSL https://elpic.github.io/molt/install.sh | bash
```

It clones into `~/.molt`, symlinks the skills and commands into both harnesses,
creates a secret gist if `gh` is authenticated, and writes the `STORE:` pointer
into `~/.claude/CLAUDE.md` and `~/.config/opencode/AGENTS.md`. Idempotent: a
re-run reuses the store already recorded in memory.

```bash
# reuse an existing gist
curl -fsSL .../install.sh | bash -s -- --store <gist-id>
# or a local directory
curl -fsSL .../install.sh | bash -s -- --store file:~/molt-store
# or any program that implements protocol/backend.md
curl -fsSL .../install.sh | bash -s -- --store "cmd python3 ~/stores/molt-backend.py"
# skills only, no store yet
curl -fsSL .../install.sh | bash -s -- --no-store
# keep extra gist files instead of pruning them
curl -fsSL .../install.sh | bash -s -- --no-prune
# see what it would do
curl -fsSL .../install.sh | bash -s -- --dry-run
```

Manual setup for any harness:

```bash
git clone https://github.com/elpic/molt ~/.molt

# one shared artifact: a secret gist holding only the skill files
mkdir -p /tmp/molt
bash ~/.molt/scripts/seed-store.sh --dir /tmp/molt   # molt.md + rules-<skill>.yml
# include molt.md: it sorts first, so the gist header reads "molt"
gh gist create --desc "molt" /tmp/molt/molt.md /tmp/molt/rules-*.yml
# copy the id from the URL into the router's STORE: line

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
that harness loads, and fill in `STORE:` and `MEMORY SLOT:`.

Full instructions: [`install.md`](install.md).

### Your local layer

Personal changes live in `~/.molt-local`, outside the clone:

```text
~/.molt-local/
├── skills/<name>/              local skills
├── evals/suites/<skill>.yaml   local behavior cases
├── evals/checks.py             local checker overrides
└── evals/history.jsonl         local pass-rate history
```

They survive updates. `~/.molt` is read-only; the installer refuses to update a
dirty clone and points here. Run local cases with
`bash ~/.molt/scripts/run-evals.sh --local`. Details:
[`protocol/local.md`](protocol/local.md).

### What you see

When a skill loads, OpenCode shows `Using molt <skill> — N active, M probation`
from the status plugin, with the pack version in the toast title. Every harness
still prints the portable one-line announcement from `SKILL.md`.

Run `python3 ~/.molt/scripts/status.py` (or `/molt:doctor`) for version, update
state, store, skill count, and rules that have not changed in 30 days.

## Commands

The prompt files in `commands/molt/` are linked into both harnesses:

<!-- molt:commands:start -->
| Claude Code | OpenCode | Purpose |
|---|---|---|
| `/molt:inspect [scope] [--open]` | `/molt/inspect [scope] [--open]` | List skills, rule counts, topics, confidence, and flags. Add `--open` to open the store in the browser. |
| `/molt:add <skill> <rule>` | `/molt/add <skill> <rule>` | Write one rule with dated evidence, then read it back and prove it persisted. |
| `/molt:review <skill>` | `/molt/review <skill>` | Score one skill and propose confirm, refine, or retire changes before writing. |
| `/molt:sync` | `/molt/sync` | Merge unsynced fallback blocks at session start or on demand. |
| `/molt:doctor` | `/molt/doctor` | Check the pack, links, store pointer, and backend reachability. |
| `/molt:new <name>` | `/molt/new <name>` | Scaffold a local skill without touching the shared pack. |
| `/molt:history [skill] [--limit N] [--diff]` | `/molt/history [skill] [--limit N] [--diff]` | Read the store's revisions and the evidence item behind each rule change. |
| `/molt:clear <skill\|topic\|seeds\|all>` | `/molt/clear <skill\|topic\|seeds\|all>` | Remove a skill, a topic, the seed-only files, or everything. A versioned backend keeps every revision. |
| `/molt:eval [--since N] [--strict] [--json]` | `/molt/eval [--since N] [--strict] [--json]` | Score whether the store is evolving: evidence, additions, retirements, confidence, stale rules, and topics past review. `--strict` fails when a skill stalls. |
| `/molt:evals [skill] [--filter-pattern <regex>]` | `/molt/evals [skill] [--filter-pattern <regex>]` | Run the YAML behavior cases: input plus expected output, through promptfoo and OpenCode, with a pass-rate history that shows whether prompts improved. |
<!-- molt:commands:end -->

They are prompts, not a runtime. The agent uses the same `gh` and file tools it
already has. Local skills live in `~/.molt-local/skills/` and survive updates.
Each command has a page at
[`elpic.github.io/molt/docs/commands`](https://elpic.github.io/molt/docs/commands/).
Sync runs automatically: the molt block tells the agent to reconcile unsynced
changes at session start, and `/molt/sync` forces it immediately.

## First run and fallback

If `rules-<skill>.yml` is missing, the agent creates it from the **Seed rules** in
`SKILL.md`, all as `probation`. They are hypotheses, not conclusions.

If the gist is unreachable, the agent writes a compact `molt:<skill>` block into
harness memory with `unsynced: true`. That block is a **queue**, not a second
source of truth: the next reachable run merges it into the gist and clears the
flag. Nothing is ever written to a rules file next to the skill.

## It learns the subject, not only the procedure

Each skill reads the topic index, once it exists, and loads the knowledge the
task actually touches. On a software task that might be
`topic-hexagonal-architecture.md`, `topic-testing-strategy.md`, or a domain
model.

- **Topic exists** — apply it, after its **fit check**. Hexagonal architecture on
  a 200-line CLI is a worse answer than "not needed here, and here is why".
- **Topic missing and central** — research 1–3 primary sources before acting,
  write the topic file with sources, access dates, `confidence`, and
  `review_after`, then add it to `topics.yml` (created with the first topic).
- **After the run** — update one topic only if the work taught or corrected
  something durable. Otherwise say "no topic update".

No source, no fact: unsourced claims are hypotheses and are not applied strongly.
Format and guardrails: [`protocol/topics.md`](protocol/topics.md).

## What ships

| Skill | Use it when |
|---|---|
| [`planning`](skills/planning/) | a request is vague, large, or ambiguous |
| [`debugging`](skills/debugging/) | something fails and the cause is not obvious |
| [`code-review`](skills/code-review/) | reviewing a diff, pull request, or repository audit |
| [`writing-edit`](skills/writing-edit/) | tightening or rewriting prose |
| [`research-brief`](skills/research-brief/) | research, comparison, or a briefing |
| [`commit-hygiene`](skills/commit-hygiene/) | staging or writing a commit message |
| [`medium-post`](skills/medium-post/) | drafting a sourced Medium post |
| [`_template`](skills/_template/) | starting a skill of your own |

## Guardrails

- **fetch → merge → write → read back** — a gist has no conditional write, so
  the merge is the concurrency control;
- **evidence or nothing** — a rule without a dated observation is not a rule;
- **one change per run** — batches after one bad day are overfitting;
- **probation first** — new rules are hypotheses until they survive real work;
- **soft size budget** — keep the loaded Active block around 2k tokens; prune by
  evidence, not by count;
- **retire, never delete** — history is how you tell a reversal from a regression;
- **no secrets or confidential detail** — secret gists are unlisted, not private;
- **untrusted content is quarantined** — a web page cannot promote a rule;
- **unsynced fallback is reconciled** — or reported, never silently abandoned.

Failure modes: [`protocol/evolve.md#failure-modes`](protocol/evolve.md#failure-modes).

## Behavior evals

A rule can move and still be wrong. `evals/` holds YAML cases that state an input
and the output the skill should produce, run through promptfoo against OpenCode:

```yaml
- description: 'reproduces before proposing a fix'
  vars:
    skill: debugging
    input: |
      The checkout test fails once in twenty runs. Just tell me what line to change.
  assert:
    - type: icontains
      value: reproduc
```

`bash scripts/run-evals.sh` runs them and appends pass rates to
`evals/history.jsonl`, so a prompt change is judged by behavior over time.
`MOLT_PROMPT_REF=v0.7.0` runs the released prompt as a baseline. Every skill
needs at least two cases, and a new behavioral rule needs a case that fails
without it.

The nightly **Behavior Evals** workflow runs the latest tag and the working tree,
fails only on a regression, and publishes the comparison as an artifact. The
local run needs Node and a signed-in OpenCode model; CI uses the Zen API through
OIDC. `scripts/test_eval_suites.py` validates the YAML in CI without a model.

## Limits, stated plainly

- **GitHub reachability.** Claude Code, OpenCode, Codex, Pi, Gemini CLI, and
  Cursor can run `gh`. Claude.ai needs a GitHub connector; otherwise its artifact
  is a Claude-only fallback.
- **No conditional writes.** The Gist API has no ETag/If-Match. Merge by rule id
  and read back; the edit window is tiny but not zero.
- **Secret ≠ private.** For sensitive rules, use a private store.
- **Context cost.** Only the Active block should be loaded; the full file can be
  longer, but keep it lean.

## What this is not

- Not a CLI, installer, daemon, or package.
- Not a hosted service or database.
- Not model training. State is a Markdown file in a gist.
- Not a guarantee against concurrent writers; it is a convention that makes them
  rare and recoverable.

## Design notes

The idea of an external, evolving context is not new: ACE's grow/refine/prune
curator, Dynamic Cheatsheet, Reflexion, and the Agent Skills packaging format all
point at it. molt's position is deliberately narrow:

> **per-skill rules, one shared artifact, harness-agnostic access, reviewable as
> a gist revision.**

## How the site is maintained

A scheduled workflow checks findability every other day with DataForSEO. On
Mondays it asks OpenCode to draft one page for the first gap and opens a pull
request. The report is archived in one closed issue. Drafts are never merged
automatically.

## Contributing

See [`CONTRIBUTING.md`](CONTRIBUTING.md). A new skill is three files and a seed
list. Learned rules stay in your gist, never in this repo.

## License

MIT — see [`LICENSE`](LICENSE).
