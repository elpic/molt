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

## Validate without a model

```bash
uv run --no-project --with pyyaml python scripts/test_eval_suites.py
```

It checks that every skill has a suite, every case has an input and supported
assertions, descriptions are unique, and the config references every suite. This
is the CI check; the model run is manual because it needs credentials.
