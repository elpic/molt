#!/usr/bin/env python3
"""Reference molt store backend, and the template for your own.

A backend is a program, in any language, that implements the CLI in
protocol/backend.md. Point molt at it with:

    STORE: cmd python3 /path/to/backend-template.py /path/to/store

The protocol is:

    <backend> list
    <backend> read <name> [--rev <rev>]
    <backend> write <name> <local-file>
    <backend> delete <name>
    <backend> history [<name>] [--limit N] [--format text|tsv]
    <backend> open

Exit 0 on success, 1 on error, 2 when an operation is not supported. Read and
list write to stdout; diagnostics go to stderr.

This file stores one file per name in a directory and uses git for history when
the directory is a repository. Standard library only.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

UNSUPPORTED = 2


def fail(message: str, code: int = 1) -> int:
    print(f"backend: {message}", file=sys.stderr)
    return code


def git(root: Path, *args: str, capture: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", "-C", str(root), *args],
        check=True,
        text=True,
        capture_output=capture,
    )


def is_git(root: Path) -> bool:
    if not (root / ".git").exists():
        return False
    try:
        git(root, "rev-parse", "--git-dir")
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False
    return True


def resolve(root: Path, name: str) -> Path:
    if not name or "/" in name or name in {".", ".."}:
        raise ValueError(f"invalid file name: {name!r}")
    return root / name


def cmd_list(root: Path) -> int:
    if not root.is_dir():
        return 0
    for path in sorted(root.iterdir()):
        if path.is_file():
            print(path.name)
    return 0


def cmd_read(root: Path, name: str, rev: str | None) -> int:
    path = resolve(root, name)
    if rev:
        if not is_git(root):
            return fail("history is not supported: the store is not a git repository", UNSUPPORTED)
        try:
            result = git(root, "show", f"{rev}:{name}")
        except subprocess.CalledProcessError as error:
            return fail(error.stderr.strip() or f"cannot read {name} at {rev}")
        sys.stdout.write(result.stdout)
        return 0
    if not path.is_file():
        return fail(f"no such file: {name}")
    sys.stdout.write(path.read_text(encoding="utf-8"))
    return 0


def cmd_write(root: Path, name: str, source: str) -> int:
    path = resolve(root, name)
    src = Path(source)
    if not src.is_file():
        return fail(f"no such source file: {source}")
    root.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, path)
    return 0


def cmd_delete(root: Path, name: str) -> int:
    path = resolve(root, name)
    if path.exists():
        path.unlink()
    return 0


def cmd_history(root: Path, name: str | None, limit: int, fmt: str) -> int:
    if not is_git(root):
        return fail("history is not supported: the store is not a git repository", UNSUPPORTED)

    args = ["log", "--format=%H%x09%cI%x09%s", f"--max-count={limit}"]
    if name:
        args += ["--", name]

    if fmt == "tsv":
        sys.stdout.write(git(root, *args).stdout)
        return 0

    revisions = git(root, *args).stdout.splitlines()
    total = git(root, "rev-list", "--count", "HEAD").stdout.strip()
    print(f"store file {root} · {total} revision(s)")
    print("")
    for line in revisions:
        rev, when, message = (line.split("\t", 2) + ["", ""])[:3]
        print(f"{rev[:7]}  {when}  {message or '(no message)'}")
        try:
            files = git(root, "show", "--name-only", "--format=", rev).stdout.split()
        except subprocess.CalledProcessError:
            files = []
        for file in files:
            if not file.endswith((".yml", ".md")):
                continue
            if name and file != name:
                continue
            print(f"    {file}")
            patch = git(root, "show", "--format=", "--unified=3", rev, "--", file).stdout
            for patch_line in patch.splitlines():
                print(f"    {patch_line}")
        print("")
    return 0


def cmd_open(root: Path) -> int:
    print(root)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Reference molt store backend.")
    parser.add_argument("root", help="directory that holds the store files")
    parser.add_argument("command", choices=["list", "read", "write", "delete", "history", "open"])
    parser.add_argument("name", nargs="?")
    parser.add_argument("source", nargs="?")
    parser.add_argument("--rev")
    parser.add_argument("--limit", type=int, default=20)
    parser.add_argument("--format", choices=["text", "tsv"], default="text")
    args = parser.parse_args()

    root = Path(args.root).expanduser()
    try:
        if args.command == "list":
            return cmd_list(root)
        if args.command == "read":
            if not args.name:
                return fail("read needs a file name")
            return cmd_read(root, args.name, args.rev)
        if args.command == "write":
            if not args.name or not args.source:
                return fail("write needs a file name and a local path")
            return cmd_write(root, args.name, args.source)
        if args.command == "delete":
            if not args.name:
                return fail("delete needs a file name")
            return cmd_delete(root, args.name)
        if args.command == "history":
            return cmd_history(root, args.name, args.limit, args.format)
        if args.command == "open":
            return cmd_open(root)
    except ValueError as error:
        return fail(str(error))
    return fail(f"unknown command: {args.command}")


if __name__ == "__main__":
    raise SystemExit(main())
