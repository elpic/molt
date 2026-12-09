# The local layer

The pack is a read-only clone. Anything that is yours — a local skill, a local
eval case, a local checker override — lives in **`~/.molt-local`**, outside the
clone. Updates replace the pack; the local layer is never touched.

```text
~/.molt-local/
├── skills/<name>/              local skills, linked like pack skills
├── evals/
│   ├── suites/<skill>.yaml     local behavior cases
│   ├── checks.py               local Python assertions
│   ├── history.jsonl           local pass-rate history
│   └── results/                raw local runs (gitignored upstream)
└── plugins/                    local OpenCode plugins (future)
```

`MOLT_LOCAL_DIR` overrides the location.

## Precedence

- A local skill with the same name as a pack skill **shadows** it. The installer
  links the pack first and the local layer second, so the last link wins.
- A local eval suite is separate from the pack suites. It runs with
  `--local` and uses `checks.py`; it does not change pack CI.
- `checks.py` re-exports every pack check and overrides the ones your house
  style changes. A local suite points at `file://checks.py:<name>`.
- Local plugins are not installed automatically yet; keep them in the local
  layer and link them by hand.

## Running local evals

```bash
bash ~/.molt/scripts/run-evals.sh --local
bash ~/.molt/scripts/run-evals.sh --local --filter-pattern medium
```

It generates `~/.molt-local/evals/promptfooconfig.yaml` from the local suites,
uses the pack provider, writes results under `evals/results/`, and appends to
`evals/history.jsonl`. The pack's `evals/history.jsonl` is untouched.

## Moving an edit out of the clone

If `~/.molt` has local changes, the installer refuses to update:

```text
==> local changes in the pack; refusing to update
    move them to ~/.molt-local or commit them on a branch
```

That is deliberate: a `git pull` with local edits fails, and stashing them
silently makes the next update a surprise. Move the edit into the local layer,
or make a branch in the clone when you intend to contribute it upstream.

A checker override moves in three steps:

1. copy the changed function into `~/.molt-local/evals/checks.py`, importing
   helpers from the pack module;
2. copy the suite to `~/.molt-local/evals/suites/` and point assertions at
   `file://checks.py:<name>`;
3. `git -C ~/.molt checkout -- <paths>` to clean the clone, then run
   `run-evals.sh --local` to prove the local copy still works.

## Why not a folder inside `.molt`

Untracked files inside the clone survive a pull, but they are invisible to
review, can be removed by `git clean`, and collide if upstream adds the same
path. The local layer has none of those failure modes and is already linked by
the installer.
