# The shared artifact

The canonical store is **one secret GitHub gist**, with one YAML file per
skill. A gist is a single remote, versioned object: no repository layout, no
state branch, no file next to the skill.

The transport is a **backend**. A gist is the default; `scripts/store.sh` also
speaks to a directory and to any program that implements
[`backend.md`](backend.md). The file set and the rule format below do not change
with the backend. Skills, commands, and scripts call the store client, never `gh`
or the filesystem directly.

```text
gist <id>/
├── molt.md                       # store README
├── rules-planning.yml                     # skill rules
├── rules-debugging.yml
├── rules-code-review.yml
├── rules-writing-edit.yml
├── rules-research-brief.yml
├── rules-commit-hygiene.yml
├── topic-hexagonal-architecture.md # domain knowledge
├── topic-<slug>.md
└── topics.yml                        # topic index, created with the first topic
```

The store holds nothing else. `molt.md` is the README, not a rule file. The gist
description also says
what it is, and a file that no run reads is a file that drifts. No `topics.yml`
until a topic exists, and `scripts/prune-store.sh` removes either one if an
older install left it behind.

The skill reads its file before acting and writes one evidence-backed change
after the run. Topic files hold what the system has learned about the *subject*
(architecture, testing, security, a domain), indexed by `topics.yml` once a topic
exists. Because the gist is remote, the same brain is available to Claude Code,
OpenCode, Codex, Pi, Gemini CLI, and Cursor on any machine.

Two kinds of files, one namespace:

| File | Holds | Indexed |
|---|---|---|
| `molt.md` | store README | no |
| `rules-<skill>.yml` | procedural rules for a skill | no |
| `topic-<slug>.md` | sourced domain knowledge | yes, in `topics.yml` |
| `topics.yml` | topic index: slug, file, confidence, dates | — |

## Why a gist

| | Gist | Repo file | Local file |
|---|---|---|---|
| One-step creation | yes | no | yes |
| Remote and shared | yes | yes | no |
| Versioned | yes (revisions) | yes | no |
| One file per skill | yes (multi-file gist) | needs directories | yes |
| Survives `git pull` | yes | yes | no |
| No repo to manage | yes | no | yes |

A gist is also a git repository, so `git clone https://gist.github.com/<id>.git`
gives you a full local history when you want one. The skill does not need it.

## Privacy, stated clearly

`gh gist create` makes **secret** gists by default. Secret means **unlisted, not
private**: anyone with the URL can read it, and it is not indexed.

- Fine for generic working rules.
- Wrong for client names, internal incidents, credentials, or anything you would
  not paste into a public issue.
- Never store secrets, tokens, cookies, transcripts, or customer data.

If the rules need real privacy, use a **private** repository or a private
database instead. The skill format is the same; only the transport changes.

## Setup

Create the gist once, holding the skill files and nothing else:

```bash
mkdir -p /tmp/molt
bash scripts/seed-store.sh --dir /tmp/molt      # writes molt.md + rules-<skill>.yml
gh gist create --desc "molt" /tmp/molt/molt.md /tmp/molt/rules-*.yml
```

Pass `molt.md` as well as the rule files. It sorts first, and GitHub names the
gist after its first file, so skipping it makes the header a skill name.

It prints the gist URL. Copy the id (the part after the last `/`) into the
`STORE:` line of the router:

```text
STORE: gist 0123456789abcdef0123456789abcdef
```

The installer does this for you. It renders the skill files and creates the gist
from them, then seeds every file from its **Seed rules**, so the store is usable
on the first session instead of waiting for each skill's first run. Seeds enter
as **Probation** with a `seed:` note. Pass `--no-seed` to create the
skill files with empty `rules` lists instead, or run `scripts/seed-store.sh`
later; it never overwrites a file that already exists.

A store created this way has no `README.md` and no `topics.yml`. Neither is read:
the description says what the gist is, and the topic index appears with the first
topic. An existing store that carries them is cleaned by
`scripts/prune-store.sh`, which runs at the end of every install.

Then symlink the skills and start a session. If you skipped seeding, the first
run for a skill adds `rules-<skill>.yml` to the gist from the seed rules. Topic files are
added when a task needs knowledge that is not there yet.

If you do not have a store yet, the skill should offer to create one instead of
guessing.

## Reading

```bash
bash <pack>/scripts/store.sh backend                       # which backend
bash <pack>/scripts/store.sh list                          # what the store holds
bash <pack>/scripts/store.sh read rules-debugging.yml
bash <pack>/scripts/store.sh read topics.yml               # only when a topic exists
```

`<pack>` is the pack path from the router block. The client resolves the
backend, so these commands are identical for a gist, a directory, or a custom
program. Never call `gh` or the filesystem directly.

Load the skill file, then the `topic-*.md` files the task touches. Topic format
and the learning protocol: [`topics.md`](topics.md).

Announce the load in one line before acting, so the user sees which rules are in
play and whether they are still on probation:

```text
molt: debugging — 0 active, 6 probation
```

The counts come from the file you just read, not from memory. Say `no store` when
there is no gist to read, and `rules unreachable` when the fetch fails; silence
looks like the skill did nothing.

If a skill file is missing, that is a first run: create it. If the
command fails because the store is unreachable, use the fallback (below).

## Writing

Save the document to a temporary file, then write it through the client:

```bash
mkdir -p /tmp/molt
# write the document to /tmp/molt/rules-debugging.yml first
bash <pack>/scripts/store.sh write rules-debugging.yml /tmp/molt/rules-debugging.yml
```

`write` creates the file when it does not exist and replaces it when it does.
Topic files are written the same way. `topics.yml` comes with the first topic, not
before it.

Then read it back:

```bash
bash <pack>/scripts/store.sh read rules-debugging.yml
```

The read-back is mandatory. A write is not persisted until a read proves it.

### Name the change

A versioned backend records a revision per write, so history is the record of
intent. Two ways to write, and they differ in history:

- `store.sh write` is one step, but on a gist it records a revision with an
  **empty commit message**. The diff and the evidence items are the only record
  of intent.
- Clone, commit, push records a message, which is what `store.sh history` shows
  first:

```bash
gh gist clone <id> /tmp/molt-store
cd /tmp/molt-store
# edit rules-debugging.yml
git commit -am "debugging: confirm D3 (+0.05); retire D6 as too slow"
git push
```

Prefer the second when the reason for the change will matter later. Either way,
the **evidence item on the rule is the durable why**; the message is a summary of
it. Never write a message that disagrees with the evidence.

A directory backend that is a git repository has the same options. A plain
directory has no history; the evidence items are then the only record.

## Concurrency

A gist has no conditional write (`If-Match`/ETag). Two harnesses can clobber
each other, so the rule is **fetch → merge → write**:

1. read the file;
2. merge by rule id, keeping **all** evidence items and the later
   `last_confirmed`;
3. write;
4. read back.

If the read-back does not contain the merged result, redo it. When in doubt,
merge additively: never drop an evidence item.

This is the price of not running a server. Rule edits are small and infrequent;
the race window is tiny. A custom backend can implement stronger concurrency in
`write`, but the merge stays the caller's job so every backend behaves the same.

## Fallback when GitHub is unreachable

A harness can lose `gh` auth, be offline, or run where shell is unavailable. Do
not fall back to a local rules file. Fall back to **harness memory**:

- write the compact document into a `molt:<skill>` block in the harness's memory
  file (`CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, or the memory tool);
- mark the block `unsynced: true`;
- say clearly that the change is local and not yet in the shared artifact.

The fallback is a **queue**, not a second source of truth. At the start of the
next reachable run, before the task:

1. read the gist file;
2. read the `unsynced` block;
3. merge by rule id;
4. write the merged document to the gist;
5. mark the block `unsynced: false` (or remove it).

Details of the block: [`memory.md`](memory.md).

## Bootstrapping a skill

If `rules-<skill>.yml` does not exist in the gist:

- take the **Seed rules** from `SKILL.md`;
- assign ids (`D1`, `D2`, …);
- set every rule to **Probation** with a `seed:` note;
- add the file to the gist;
- tell the user the gist now holds the skill's rules.

If `topics.yml` does not exist, create it with `version: 1` and an empty
`topics` list before adding a topic.

The first real run confirms or retires the seeds. Topic knowledge is created on
demand, with sources — see [`topics.md`](topics.md).

## Failure modes

| Failure | Response |
|---|---|
| Gist unreachable | write to harness memory with `unsynced: true`; report it |
| No gist id configured | offer to create one; do not invent a store |
| File missing | seed it from `SKILL.md` |
| Topic missing | research 1–3 primary sources, write `topic-<slug>.md`, update `topics.yml` |
| Topic contradicts a source | record the conflict, lower confidence, do not silently rewrite |
| Write did not persist | report; retry; do not pretend |
| Concurrent write | merge by rule id, keep evidence, write again |
| Sensitive content | it does not belong in a secret gist; stop and ask |

The file format is in [`rules-format.md`](rules-format.md).
