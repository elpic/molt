# The shared artifact

The canonical store is **one secret GitHub gist**, with one Markdown file per
skill. A gist is a single remote, versioned object: no repository layout, no
state branch, no file next to the skill.

```text
gist <id>/
├── README.md
├── planning.md
├── debugging.md
├── code-review.md
├── writing-edit.md
├── research-brief.md
└── commit-hygiene.md
```

The skill reads its file before acting and writes one evidence-backed change
after the run. Because the gist is remote, the same brain is available to Claude
Code, OpenCode, Codex, Pi, Gemini CLI, and Cursor on any machine.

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

Create the gist once:

```bash
echo "# molt rules" | gh gist create --desc "molt rules" --filename README.md -
```

It prints the gist URL. Copy the id (the part after the last `/`) into the
`STORE:` line of the router:

```text
STORE: gist 0123456789abcdef0123456789abcdef
```

Then symlink the skills and start a session. On the first run for a skill, the
agent adds `<skill>.md` to the gist from the seed rules.

If you do not have a gist id yet, the skill should offer to create one instead of
guessing.

## Reading

```bash
gh gist view <id> --filename debugging.md --raw
```

If the file is missing, that is a first run: seed it. If the command fails
because GitHub is unreachable, use the fallback (below).

## Writing

Save the document to a temporary file, then replace the gist file:

```bash
mkdir -p /tmp/molt
# write the document to /tmp/molt/debugging.md first
gh gist edit <id> --filename debugging.md /tmp/molt/debugging.md
```

First time, add it instead:

```bash
gh gist edit <id> --add /tmp/molt/debugging.md
```

Then read it back:

```bash
gh gist view <id> --filename debugging.md --raw
```

The read-back is mandatory. A write is not persisted until a read proves it.

API equivalent, if the harness has HTTP but not `gh`:

```text
PATCH /gists/<id>
{ "files": { "debugging.md": { "content": "..." } } }
```

## Concurrency

The Gist API has no conditional write (`If-Match`/ETag). Two harnesses can
clobber each other, so the rule is **fetch → merge → write**:

1. read the file;
2. merge by rule id, keeping **all** evidence lines and the later
   `last_confirmed`;
3. write;
4. read back.

If the read-back does not contain the merged result, redo it. When in doubt,
merge additively: never drop an evidence line.

This is the price of not running a server. Rule edits are small and infrequent;
the race window is tiny.

## Fallback when GitHub is unreachable

A harness can lose `gh` auth, be offline, or run where shell is unavailable. Do
not fall back to a local rules file. Fall back to **harness memory**:

- write the compact document into a `molt:<skill>` block in the harness's memory
  file (`CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, or the memory tool);
- mark the block `unsynced: true`;
- say clearly that the change is local and not yet in the shared artifact.

The fallback is a **queue**, not a second source of truth. On the next run where
the gist is reachable:

1. read the gist file;
2. read the `unsynced` block;
3. merge by rule id;
4. write the merged document to the gist;
5. mark the block `unsynced: false` (or remove it).

Details of the block: [`memory.md`](memory.md).

## Bootstrapping a skill

If `<skill>.md` does not exist in the gist:

- take the **Seed rules** from `SKILL.md`;
- assign ids (`D1`, `D2`, …);
- set every rule to **Probation** with `seed: unverified` evidence;
- add the file to the gist;
- tell the user the gist now holds the skill's rules.

The first real run confirms or retires the seeds.

## Failure modes

| Failure | Response |
|---|---|
| Gist unreachable | write to harness memory with `unsynced: true`; report it |
| No gist id configured | offer to create one; do not invent a store |
| File missing | seed it from `SKILL.md` |
| Write did not persist | report; retry; do not pretend |
| Concurrent write | merge by rule id, keep evidence, write again |
| Sensitive content | it does not belong in a secret gist; stop and ask |

The file format is in [`rules-format.md`](rules-format.md).
