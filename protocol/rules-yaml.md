# YAML rule store (prototype)

Status: **prototype**. The Markdown store is still canonical. Do not migrate a
live store until `add`, `review`, `sync`, `inspect`, `history`, and
`prune-store.sh` all read and write the same format. This page defines the
target so the migration can happen in one direction.

## Shape

One file per skill, not one file for every skill:

```text
gist <id>/
├── debugging.yml
├── planning.yml
├── code-review.yml
├── ...
├── topic-hexagonal-architecture.md
└── index.md                    # topic router, Markdown for now
```

Why per skill:

- a run loads only the skill it needs, so a large store does not grow every
  prompt;
- a malformed file breaks one skill, not the store;
- two harnesses editing different skills do not collide in one file;
- a diff stays small and reviewable.

Topics stay Markdown. They are long prose with sections and sources; YAML block
scalars make that harder to edit, not easier. The topic index can become
`topics.yml` later without touching the rule format.

## Schema

```yaml
# molt rules, one file per skill
version: 1
skill: debugging
prefix: D
updated: 2026-12-06

rules:
  - id: D1
    status: active                 # active | probation | retired
    confidence: 0.9
    rule: >-
      If the failure disappears when you observe it, suspect timing or state,
      not a logic error.
    applies_to: [debugging, flaky-test]
    scope: all
    evidence:
      - date: 2026-12-12
        note: a race only reproduced under a debugger
      - date: 2026-12-18
        note: confirmed on a flaky integration test
    source: null

  - id: D2
    status: probation
    confidence: 0.5
    rule: When the stack trace points into a library, check the caller's contract first.
    applies_to: [debugging]
    scope: all
    evidence:
      - date: 2026-12-06
        note: "seed: unverified baseline"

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

### Fields

| Field | Required | Rule |
|---|---|---|
| `version` | yes | `1`. Bump only for a breaking change. |
| `skill` | yes | Matches the pack folder and the file name. |
| `prefix` | yes | Uppercase, 1 to 3 letters, matches every id. |
| `updated` | yes | ISO date of the last edit. |
| `rules` | yes | Ordered list. May be empty before the first run. |
| `id` | yes | `<prefix><number>`. Stable forever. Never reuse a retired id. |
| `status` | yes | `active`, `probation`, or `retired`. |
| `confidence` | yes | `0.0` to `1.0`. |
| `rule` | unless retired | One imperative sentence. Use `>-` for a wrapped line. |
| `applies_to` | yes | Task contexts. Defaults to `[<skill>]` during migration. |
| `scope` | yes | `all`, a repo, a language, or a package. |
| `evidence` | yes | One or more dated observations, except for retired rules. |
| `source` | no | URL or `PR #123`. Omit or set `null` when there is none. |
| `retired` | retired only | `date`, `reason`, and optional `replaced_by`. |

`applies_to` is the idea worth taking from the downloaded rule set. It lets a
skill load the rules that match the task instead of every rule in the file. The
migration defaults it to the skill name; real values are added as the rules are
confirmed in work.

## Rules of the format

- No anchors, aliases, or merge keys. Agents edit these files as text.
- One rule per list item. Do not put two rules in one mapping.
- Use `>-` for a statement longer than one line.
- Dates are ISO strings, quoted by the emitter when needed.
- Keep the Active block around its existing soft budget.
- Never delete a retired rule. Keep the id, the reason, and what replaced it.
- No secrets, client names, or confidential detail. The gist is unlisted.

## Validation

`scripts/migrate_rule_store.py` parses a Markdown rule file and emits the schema
above. It also validates:

- unique ids;
- the prefix matches every id;
- valid status and confidence range;
- a statement for every non-retired rule;
- at least one evidence item for every active or probation rule;
- `retired` present on a retired rule.

Run the test:

```bash
uv run --no-project --with pyyaml python scripts/test_migrate_rule_store.py
```

## Migration path

The migrator is read-only. It prints or writes local YAML and never edits the
gist:

```bash
# one skill from a gist
uv run --no-project --with pyyaml scripts/migrate_rule_store.py \
  --store <gist-id> --skill debugging --out /tmp/molt-yaml

# a local Markdown file
uv run --no-project --with pyyaml scripts/migrate_rule_store.py \
  --file debugging.md --skill debugging --stdout
```

A full migration needs, in order:

1. the schema and the migrator, this prototype;
2. `inspect` reading `<skill>.yml` and falling back to `<skill>.md`;
3. `add`, `review`, and `sync` writing YAML;
4. `history` showing field-level changes instead of Markdown line diffs;
5. `prune-store.sh` accepting `<skill>.yml`;
6. the live store converted one skill at a time, with the Markdown file removed
   only after the YAML read-back passes.

Do not run step 6 while any writer still emits Markdown. Two formats in one
store means one of them silently wins.
