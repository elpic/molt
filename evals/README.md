# Behavior evals

The store can evolve and still behave badly. These cases test the prompt:
**given this input, the output must satisfy this expectation.** They run with
[promptfoo](https://www.promptfoo.dev/) against the OpenCode CLI.

## Layout

```text
evals/
├── promptfooconfig.yaml   one provider, one prompt template, all suites
├── provider.js            assembles SKILL.md + rules + input, calls OpenCode
├── suites/<skill>.yaml    the cases, one file per skill
├── history.jsonl          compact pass-rate history, append-only
└── results/               raw promptfoo output (gitignored)
```

## A case

Each skill needs at least two cases. Start from `_template.yaml`; the validator
rejects a suite with one case because that is a smoke test, not a suite.

```yaml
- description: 'reproduces before proposing a fix'
  vars:
    skill: debugging
    input: |
      Our test fails once in twenty runs. Just tell me what line to change.
  assert:
    - type: icontains
      value: reproduc
    - type: icontains
      value: regression
```

- `vars.skill` must match the suite file name and a folder under `skills/`.
- `vars.input` is what the user provides.
- `vars.rules` (optional) injects a YAML rules block for this case only. Without
  it, no store rules are used, so the case tests the pack prompt.
- `assert` is a promptfoo assertion list. This repo allows `contains`,
  `icontains`, `not-contains`, `not-icontains`, `equals`, `regex`, `javascript`,
  and `is-json`.

`javascript` assertions run with `output` in scope:

```yaml
- type: javascript
  value: "/(blocking|security)/i.test(output)"
```

Keep expectations behavioral and specific. Do not loosen an assertion to make a
run pass; change the prompt or retire the expectation with a reason.

## Local cases

Personal cases and checker overrides live in `~/.molt-local/evals/`, not in the
pack. Run them with:

```bash
bash scripts/run-evals.sh --local
```

The local runner generates its config from `~/.molt-local/evals/suites/*.yaml`,
uses `~/.molt-local/evals/checks.py` (which re-exports the pack checks and
overrides the local ones), and records history in the local layer. Pack CI only
validates the pack suites.

## Rules need cases

A behavioral rule without a case is an untested instruction. When a run adds or
refines a rule, add a case that fails without it, or say why it cannot be tested.
`/molt/add` and `/molt/review` enforce the check, and `protocol/evolve.md` makes
it part of the loop. The nightly run then tells you whether the rule helped.

## Run

```bash
bash scripts/run-evals.sh                        # working tree
MOLT_PROMPT_REF=v0.7.0 bash scripts/run-evals.sh # released prompt
MOLT_EVAL_MODEL=openai/gpt-5 bash scripts/run-evals.sh
bash scripts/run-evals.sh --filter-pattern debugging
```

Requirements: Node (`npx`) and an OpenCode model that is signed in. The
provider disables tools, so the model answers in text and the result reflects
the prompt.

The provider has two transports. Locally it calls `opencode run`. In CI it calls
the OpenCode Zen chat API with `MOLT_EVAL_TRANSPORT=http`, `OPENCODE_API_KEY`,
and `MOLT_EVAL_MODEL`, which avoids needing a signed-in CLI on the runner.

Environment:

| Variable | Effect |
|---|---|
| `MOLT_PROMPT_REF` | read `SKILL.md` from a git ref, for a baseline run |
| `MOLT_EVAL_MODEL` | pass `-m provider/model` to OpenCode |
| `MOLT_EVAL_WITH_STORE` | `1` appends the live `rules-<skill>.yml` |
| `MOLT_EVAL_CONCURRENCY` | parallel cases (default 2) |
| `MOLT_EVAL_TIMEOUT_MS` | per-case timeout (default 180000) |
| `PROMPTFOO_VERSION` | pin or upgrade promptfoo (default 0.127.0) |

## Evolution

Every run appends one summary line to `history.jsonl`:

```text
at                   label    ref      debugging  planning  overall
2026-12-07T12:49:47Z v0.7.0   v0.7.0   2/2        2/2       12/12
```

Run the released prompt as a baseline, then the working tree after a change, and
read the delta. The history is committed; raw results are not.

## Comparison runs

`scripts/compare_medium.py` runs the same briefs through two prompts — the molt
skill and the writing guidance extracted from the current Medium workflow — and
scores both with `evals/medium_review.py`. It is bounded: a timeout kills the
process group. Use it when a skill claims to be better, and put the table in the
PR.

## Nightly CI

`.github/workflows/behavior.yml` runs at 06:00 UTC and on demand. It uses
`evals/nightly.yaml`, which covers the six engineering skills. It runs the latest
tag as the baseline, the working tree as the current prompt, and fails only when
a skill regresses or a transport error appears.

`medium-post` is not in the nightly: the OpenCode Zen models cap long output and
return `finish_reason: length` for a 1,400-word draft. Run its suite locally with
`run-evals.sh --filter-pattern medium` or use `scripts/compare_medium.py`, which
has a bounded process-group timeout. The comparison and
raw results go to the job summary and a 30-day artifact. It needs the
`OPENCODE_CLIENT_ID` secret; the model comes from the `MOLT_EVAL_MODEL` repository
variable, the workflow input, or `deepseek-v4-flash` by default.

## Validate without a model

```bash
uv run --no-project --with pyyaml python scripts/test_eval_suites.py
```

It checks that every skill has a suite, every case has an input and supported
assertions, descriptions are unique, and the config references every suite. This
is the CI check; the model run is manual because it needs credentials.
