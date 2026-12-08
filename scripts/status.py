#!/usr/bin/env python3
"""One compact molt status: version, update state, store, skills, stale rules.

Used by `commands/molt/doctor.md` and by the installer summary. It is read-only
and offline: it reports what the local pack and the store cache know, not a
fresh fetch. Run the installer to update.

  python3 scripts/status.py [--json] [--stale-days 30]
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path

HOME = Path.home()
PACK = Path(os.environ.get("MOLT_DIR", HOME / ".molt"))
LOCAL = Path(os.environ.get("MOLT_LOCAL_DIR", HOME / ".molt-local"))
CACHE = Path(os.environ.get("MOLT_CACHE_DIR", HOME / ".cache" / "molt"))
MEMORY = [
    Path(os.environ.get("CLAUDE_CONFIG_DIR", HOME / ".claude")) / "CLAUDE.md",
    Path(os.environ.get("OPENCODE_CONFIG_DIR", HOME / ".config" / "opencode")) / "AGENTS.md",
]


def run(args: list[str], timeout: int = 5) -> str | None:
    try:
        result = subprocess.run(
            args, text=True, capture_output=True, timeout=timeout, check=False
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if result.returncode != 0:
        return None
    return result.stdout.strip()


def version() -> str:
    return run(["git", "-C", str(PACK), "describe", "--tags", "--abbrev=0"], timeout=2) or "unknown"


def behind() -> int | None:
    value = run(["git", "-C", str(PACK), "rev-list", "--count", "HEAD..@{upstream}"], timeout=2)
    if value is None or not value.isdigit():
        return None
    return int(value)


def store_spec() -> str:
    for file in MEMORY:
        try:
            match = re.search(r"^STORE:\s*(.+)$", file.read_text(encoding="utf-8"), re.M)
        except OSError:
            continue
        if match:
            return match.group(1).strip()
    return ""


def backend(spec: str) -> str:
    script = PACK / "scripts" / "store.sh"
    if not script.is_file():
        return "none"
    return run(["bash", str(script), "backend"], timeout=5) or "none"


def skills() -> list[str]:
    names = set()
    for root in (PACK / "skills", LOCAL / "skills"):
        if not root.is_dir():
            continue
        for entry in root.iterdir():
            if entry.is_dir() and entry.name != "_template" and (entry / "SKILL.md").is_file():
                names.add(entry.name)
    return sorted(names)


def rule_file(spec: str, skill: str) -> Path | None:
    if spec.startswith("gist "):
        gist = spec.split()[1]
        return CACHE / f"gist-{gist}" / f"rules-{skill}.yml"
    if spec.startswith("file "):
        return Path(spec[5:].strip()).expanduser() / f"rules-{skill}.yml"
    return None


def updated_date(path: Path) -> date | None:
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return None
    match = re.search(r"^updated:\s*['\"]?([0-9-]+)", text, re.M)
    if not match:
        return None
    try:
        return date.fromisoformat(match.group(1))
    except ValueError:
        return None


def stale(spec: str, names: list[str], days: int) -> tuple[list[dict], bool]:
    cutoff = date.today() - timedelta(days=days)
    rows = []
    readable = False
    for skill in names:
        path = rule_file(spec, skill)
        if path is None:
            continue
        when = updated_date(path)
        if when is None:
            continue
        readable = True
        if when < cutoff:
            rows.append(
                {
                    "skill": skill,
                    "updated": when.isoformat(),
                    "age_days": (date.today() - when).days,
                }
            )
    return rows, readable


def main() -> int:
    parser = argparse.ArgumentParser(description="Show molt version, store, and stale rules.")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--stale-days", type=int, default=30)
    args = parser.parse_args()

    spec = store_spec()
    names = skills()
    stale_rows, store_readable = stale(spec, names, args.stale_days)
    payload = {
        "version": version(),
        "skills": len(names),
        "store": spec or "none",
        "backend": backend(spec) if spec else "none",
        "store_cached": store_readable,
        "behind": behind(),
        "stale": stale_rows,
    }

    if args.json:
        print(json.dumps(payload, indent=2))
        return 0

    print(f"molt {payload['version']} · {payload['skills']} skills")
    print(f"store {payload['store']}" + ("" if payload["store_cached"] else " · cache not available"))
    if payload["behind"] is None:
        print("update unknown (run git fetch, or reinstall)")
    elif payload["behind"] == 0:
        print("update up to date")
    else:
        print(f"update {payload['behind']} commit(s) behind; run ~/.molt/install.sh")
    if stale_rows:
        detail = "; ".join(
            f"{row['skill']} ({row['updated']}, {row['age_days']}d)" for row in stale_rows
        )
        print(f"stale {detail}")
    elif store_readable:
        print(f"stale none over {args.stale_days} days")
    else:
        print("stale unknown (store cache not available)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
