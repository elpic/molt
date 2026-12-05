# The rule store

The pack in this repository is **read-only distribution**. What a skill learns
does not live here, and it does not live in a local file on one machine.

That is the central rule:

> A skill's knowledge belongs in a **store the harness can reach**, keyed by
> skill, shared across harnesses and machines. The repository only ships the
> procedure, the seeds, and the eval.

## Why not a local file

A `RULES.md` next to the skill feels simple and fails in four ways:

1. `git pull` overwrites it, so learning is lost on update.
2. Every harness that copies the folder gets a separate brain.
3. A new machine starts from zero.
4. It is invisible to the user's other tools and cannot be reviewed or shared.

The knowledge is the valuable part. It should outlive the installation.

## The contract

Every store binding must provide:

| Operation | Requirement |
|---|---|
| **read(skill)** | return the document for that skill, or "missing" |
| **write(skill, document, revision)** | persist a new revision without clobbering a newer one |
| **list()** | show which skills have documents |
| **history(skill)** | optional; revisions or a git log |

Rules:

- **One document per skill**, keyed by the skill slug (`debugging`).
- **Read before acting.** Never act from memory of a previous session.
- **Re-read before writing.** Another harness may have changed it.
- **Append evidence, never rewrite history.** Retire rules; do not delete them.
- **Private by default.** Rules describe how you work; they are not public.
- **No secrets, tokens, transcripts, or user data.** Evidence is a pointer.

The document format is in [`rules-format.md`](rules-format.md).

## Capability ladder

Use the first binding that can both read *and* write. "Depending on what the
harness supports" refers to this ladder, not to the format.

1. **Memory or artifact tool** — an MCP memory server, or the harness's own
   persistent memory, if it survives sessions and is shared by the harnesses you
   use.
2. **Connected document store** — Notion, Google Drive, a database, or a wiki the
   harness already has a connector for. One page or record per skill.
3. **Remote repository artifact** — a private repo with `rules/<skill>.md`.
   Readable and writable through the harness's GitHub/GitLab connector or CLI.
4. **Nothing** — stop. Tell the user the knowledge cannot persist and ask where
   to store it. Do not fall back to a local file.

| Binding | Read | Write | Shared | History | Good for |
|---|---|---|---|---|---|
| MCP memory server | tools | tools | if hosted | varies | several harnesses, one brain |
| Notion database | connector | connector | yes | page history | human review, non-devs |
| GitHub private repo | MCP / `gh` | MCP / `gh` | yes | git | dev teams, audit, default |
| Harness-native memory | memory tool | memory tool | vendor-locked | limited | a single harness |
| Local file | — | — | no | no | **not allowed** |

## Default binding: a private GitHub repo

Because the pack already lives on GitHub and a GitHub connector (or `gh`) is
common, the default is a private state repository:

```bash
gh repo create <you>/molt-state --private --add-readme
```

Layout:

```text
molt-state/
└── rules/
    ├── planning.md
    ├── debugging.md
    ├── code-review.md
    └── ...
```

Read with the GitHub MCP server (`get_file_contents`) or:

```bash
gh api repos/<you>/molt-state/contents/rules/debugging.md --jq '.content' | base64 -d
```

Write with `create_or_update_file` (pass the current `sha`), or:

```bash
gh api --method PUT repos/<you>/molt-state/contents/rules/debugging.md \
  -f message="rules: confirm D1 after a flaky-test run" \
  -f content="$(base64 < debugging.md)" \
  -f sha="$(gh api repos/<you>/molt-state/contents/rules/debugging.md --jq .sha)"
```

The `sha` is the concurrency check. If it changed, re-read and merge before
writing. Never force a write over a newer revision.

The store repo can be public if you do not mind the rules being visible; private
is the safer default.

## Other bindings

Concrete recipes, including Notion and MCP memory:
[`../store/README.md`](../store/README.md).

The short version:

- **Notion** — one database `molt rules`, one page per skill, title = slug, body
  = the document.
- **MCP memory** — one entry per skill (`molt/<skill>`), read and replaced whole.
- **MCP key-value / database** — one row per skill with a `revision` column.
- **Harness memory** — one memory entry per skill; acceptable when you use one
  harness and the vendor syncs it.

## Concurrency

Two harnesses can finish at the same time. The store must not lose a rule:

1. read `revision` (or `sha`);
2. when writing, include it;
3. if the store rejects the write, re-read;
4. merge by rule id, keep **all** evidence lines;
5. write again with the new revision.

If the store has no revision support, record `updated:` and merge by id anyway.
When in doubt, the merge is additive: never drop an evidence line.

## When the store is unavailable

Say what failed and which binding was tried. Propose the rule change in chat so
the user can persist it. Do not write a local file "just for now" — that is how
the two brains problem starts.

## Bootstrapping

On the first run for a skill, the store has no document. Create it from the
**Seed rules** section of `SKILL.md`:

- all seeds go in as **Probation**;
- add the date and the provenance `seed: unverified` to each;
- tell the user where the document now lives.

From then on, the store is the source of truth. Updating the pack never touches
it.
