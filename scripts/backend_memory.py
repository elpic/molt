#!/usr/bin/env python3
"""An in-memory store backend for tests and local experiments.

Two ways to use it:

1. **In process**, import `MemoryBackend` and pass it to code that accepts a
   store. Nothing touches disk, and you can seed history with exact dates.

       from backend_memory import MemoryBackend
       store = MemoryBackend()
       store.write("rules-demo.yml", text, when=date(2026, 11, 1))

2. **As a backend program** for `STORE: cmd`:

       STORE: cmd python3 <pack>/scripts/backend_memory.py
       MOLT_MEMORY_STATE=/tmp/molt-memory.json

   Every process invocation loads and saves that JSON file, so the store
   survives across `store.sh` calls. Point `MOLT_MEMORY_STATE` at a temp file
   per test; delete the file to reset. This mode is scratch storage for testing,
   not a durable store.

The revision model is append-only: every write or delete stores a full snapshot
with an incrementing id, so `read --rev` and `history` work like the gist
backend.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path

UNSUPPORTED = 2


@dataclass
class Revision:
    rev: str
    when: date
    subject: str
    files: dict[str, str] = field(default_factory=dict)

    def as_json(self) -> dict:
        return {"rev": self.rev, "date": self.when.isoformat(), "subject": self.subject, "files": self.files}


@dataclass
class MemoryBackend:
    """A dict-backed store with append-only snapshots."""

    files: dict[str, str] = field(default_factory=dict)
    revisions: list[Revision] = field(default_factory=list)
    clock: object = date.today

    # -- protocol ---------------------------------------------------------
    def backend_label(self) -> str:
        return "memory"

    def list(self) -> list[str]:
        return sorted(self.files)

    def read(self, name: str, rev: str | None = None) -> str | None:
        if rev is None:
            return self.files.get(name)
        snapshot = self._revision(rev)
        if snapshot is None:
            return None
        return snapshot.files.get(name)

    def write(self, name: str, content: str, subject: str | None = None, when: date | None = None) -> None:
        self.files[name] = content
        self._commit(subject or f"memory: write {name}", when)

    def delete(self, name: str, subject: str | None = None, when: date | None = None) -> None:
        self.files.pop(name, None)
        self._commit(subject or f"memory: delete {name}", when)

    def history(self, limit: int = 20, name: str | None = None) -> list[dict]:
        rows = []
        for revision in reversed(self.revisions):
            if name and name not in revision.files:
                continue
            rows.append({"rev": revision.rev, "date": revision.when, "subject": revision.subject})
            if len(rows) >= limit:
                break
        return rows

    def open(self) -> str:
        return "memory"

    # -- helpers ----------------------------------------------------------
    def _revision(self, rev: str) -> Revision | None:
        for revision in self.revisions:
            if revision.rev == rev:
                return revision
        return None

    def _commit(self, subject: str, when: date | None) -> None:
        stamp = when or self.clock()
        if isinstance(stamp, datetime):
            stamp = stamp.date()
        rev = f"m{len(self.revisions) + 1}"
        self.revisions.append(
            Revision(rev=rev, when=stamp, subject=subject, files=dict(self.files))
        )

    # -- persistence for the CLI -----------------------------------------
    def dump(self) -> dict:
        return {
            "version": 1,
            "files": self.files,
            "revisions": [revision.as_json() for revision in self.revisions],
        }

    @classmethod
    def load(cls, path: Path) -> "MemoryBackend":
        store = cls()
        if not path.is_file():
            return store
        document = json.loads(path.read_text(encoding="utf-8"))
        store.files = dict(document.get("files") or {})
        for raw in document.get("revisions") or []:
            try:
                when = date.fromisoformat(str(raw.get("date")))
            except ValueError:
                when = date.today()
            store.revisions.append(
                Revision(
                    rev=str(raw.get("rev")),
                    when=when,
                    subject=str(raw.get("subject") or ""),
                    files=dict(raw.get("files") or {}),
                )
            )
        return store

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(self.dump(), indent=2), encoding="utf-8")


def default_state_path() -> Path:
    explicit = os.environ.get("MOLT_MEMORY_STATE")
    if explicit:
        return Path(explicit).expanduser()
    return Path(tempfile.gettempdir()) / "molt-memory.json"


def fail(message: str, code: int = 1) -> int:
    print(f"memory-backend: {message}", file=sys.stderr)
    return code


def run(store: MemoryBackend, command: str, positionals: list[str], options: dict) -> int:
    if command == "list":
        for name in store.list():
            print(name)
        return 0
    if command == "read":
        if not positionals:
            return fail("read needs a file name")
        content = store.read(positionals[0], options.get("rev"))
        if content is None:
            return fail(f"no such file or revision: {positionals[0]}")
        sys.stdout.write(content)
        return 0
    if command == "write":
        if len(positionals) != 2:
            return fail("write needs a file name and a local path")
        source = Path(positionals[1])
        if not source.is_file():
            return fail(f"no such source file: {positionals[1]}")
        store.write(positionals[0], source.read_text(encoding="utf-8"))
        return 0
    if command == "delete":
        if not positionals:
            return fail("delete needs a file name")
        store.delete(positionals[0])
        return 0
    if command == "history":
        name = positionals[0] if positionals else None
        rows = store.history(limit=int(options.get("limit", 20)), name=name)
        if options.get("format", "text") == "tsv":
            for row in rows:
                print(f"{row['rev']}\t{row['date'].isoformat()}T00:00:00Z\t{row['subject']}")
            return 0
        print(f"store memory · {len(store.revisions)} revision(s)")
        print("")
        for row in rows:
            print(f"{row['rev']:<7}  {row['date'].isoformat()}  {row['subject']}")
        return 0
    if command == "backend":
        print("memory")
        return 0
    if command == "open":
        print("memory")
        return 0
    return fail(f"unknown command: {command}")


def main() -> int:
    parser = argparse.ArgumentParser(description="In-memory molt store backend.")
    parser.add_argument("command", choices=["list", "read", "write", "delete", "history", "backend", "open"])
    parser.add_argument("positionals", nargs="*")
    parser.add_argument("--rev")
    parser.add_argument("--limit", type=int, default=20)
    parser.add_argument("--format", choices=["text", "tsv"], default="text")
    parser.add_argument("--state", help="JSON state file (default: $MOLT_MEMORY_STATE)")
    args = parser.parse_args()

    path = Path(args.state).expanduser() if args.state else default_state_path()
    store = MemoryBackend.load(path)
    options = {"rev": args.rev, "limit": args.limit, "format": args.format}
    status = run(store, args.command, args.positionals, options)
    if status == 0 and args.command in {"write", "delete"}:
        store.save(path)
    return status


if __name__ == "__main__":
    raise SystemExit(main())
