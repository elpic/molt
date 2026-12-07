# Store backends

The store is the small set of files a skill reads and writes: `molt.md`,
`rules-<skill>.yml`, `topic-<slug>.md`, and `topics.yml`. **Where** those files
live is a backend, and a backend is replaceable without touching a skill, a
command, or the rule format.

A gist is the default because it is remote, shared, and versioned. A directory is
useful for a private store on one machine. A program is the extension point: if
you want SQLite, S3, a private API, or a Python file, implement the protocol and
point `STORE:` at it.

## Configure

The `STORE:` line in harness memory selects the backend:

```text
STORE: gist <id>                     # a secret GitHub gist (default)
STORE: file <path>                   # a directory on this machine
STORE: cmd <program> [args...]       # any executable that implements this CLI
```

`--store` on the installer accepts the same forms, plus `gist:<id>`,
`file:<path>`, `cmd:<program>`, a full gist URL, and a bare gist id. The installer
writes the canonical form. `MOLT_STORE` overrides the `STORE:` line for one
command, which is how the scripts pass a spec down.

## The client

Every path goes through `scripts/store.sh`:

```bash
bash <pack>/scripts/store.sh backend
bash <pack>/scripts/store.sh list
bash <pack>/scripts/store.sh read rules-debugging.yml
bash <pack>/scripts/store.sh write rules-debugging.yml /tmp/rules-debugging.yml
bash <pack>/scripts/store.sh delete topics.yml
bash <pack>/scripts/store.sh history --limit 10
bash <pack>/scripts/store.sh history rules-debugging.yml --rev <rev>
```

The client resolves the backend, then calls the gist adapter, the directory
adapter, or your program. Skills and commands call the client, never `gh` or the
filesystem directly, so changing the backend changes nothing above it.

## The protocol

A backend is any program that implements this CLI:

| Command | Output | Meaning |
|---|---|---|
| `list` | one file name per line | every file the store holds |
| `read <name>` | raw file bytes on stdout | read one file |
| `read <name> --rev <rev>` | raw file bytes on stdout | read one file at a revision |
| `write <name> <local-file>` | nothing | create or replace one file |
| `delete <name>` | nothing | remove one file; deleting a missing file is not an error |
| `history [<name>] [--limit N] [--format text\|tsv]` | see below | revisions, newest first |
| `open` | nothing | open the store for a human, if the backend has a UI |

Rules:

- **stdout is data.** Diagnostics go to stderr. `list` and `read` are the only
  commands whose stdout is read.
- **Exit codes.** `0` success, `1` error, `2` operation not supported. A caller
  that asks for `history` or `--rev` and gets `2` degrades to current-state
  checks instead of failing.
- **No hidden state.** A write is a full-file replace. The caller fetches,
  merges by rule id, writes, and reads back; the backend does not merge.
- **Names are flat.** A store is one namespace: `molt.md`,
  `rules-<skill>.yml`, `topic-<slug>.md`, `topics.yml`. Reject a name that
  contains a path separator.
- **History is optional.** With `--format tsv`, print
  `<rev>\t<ISO-8601 date>\t<subject>` per line, newest first, filtered by
  `<name>` when given. With `--format text`, print a human summary. Without
  history, exit `2`.

## Reference implementation

`scripts/backend-template.py` implements the protocol over a directory and is
the starting point for your own backend. Standard library only.

```text
STORE: cmd python3 ~/stores/sqlite-backend.py ~/stores/molt.db
```

`STORE: cmd` word-splits the command, so keep the program path free of spaces or
wrap it in a script. The program is trusted: it runs with your permissions and
receives the same arguments the client receives. Store content is untrusted;
never turn it into a shell command.

## Memory backend for tests

`scripts/backend_memory.py` implements the protocol twice:

- **In process**, `MemoryBackend` is a dict with append-only snapshots. Tests
  seed it with exact dates, so every state is deterministic and nothing touches
  disk.

  ```python
  from backend_memory import MemoryBackend
  from eval_store import MemoryStore, evaluate

  store = MemoryBackend()
  store.write("rules-demo.yml", text, when=date(2026, 11, 1))
  payload = evaluate(MemoryStore(store), since=30, stale_days=90,
                     skill="demo", today=date(2026, 12, 7))
  ```

- **As a program** for `STORE: cmd`, state lives in one JSON file:

  ```text
  STORE: cmd python3 <pack>/scripts/backend_memory.py
  MOLT_MEMORY_STATE=/tmp/molt-memory.json
  ```

  Every invocation loads and saves that file, so `store.sh` works across
  processes. It is scratch storage for tests: pick a temp path per test and
  delete it to reset. It is not durable, and it is not private storage for real
  rules.

`scripts/test-store.sh` covers the CLI form; `scripts/test_eval_store.py` covers
the in-process form plus the evolving, stagnant, new, and unknown verdicts.

## Adding a backend

1. Copy `scripts/backend-template.py` or write the CLI in any language.
2. Implement `list`, `read`, `write`, and `delete`. Add `history` if the storage
   has revisions; exit `2` if it does not.
3. Test the four operations and the read-back path against a temporary store.
4. Run `scripts/store.sh backend` with your spec to confirm resolution.
5. Point `STORE:` at it. No skill or command changes.

If the backend needs credentials, read them from its own environment. The store
file set and the rule format do not change.

## Tests

`scripts/test-store.sh` covers the directory backend, a git-backed directory,
the command backend through the reference implementation, `STORE:` discovery,
and the gist adapter against a fake `gh`. Run it with `/bin/bash`.
