#!/usr/bin/env python3
"""Test the molt status summary without touching the real pack or store."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run_status(env: dict) -> dict:
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "status.py"), "--json"],
        text=True,
        capture_output=True,
        env=env,
        check=False,
    )
    if result.returncode != 0:
        raise AssertionError(result.stderr)
    return json.loads(result.stdout)


def main() -> int:
    with tempfile.TemporaryDirectory() as work:
        root = Path(work)
        pack = root / "pack"
        store = root / "store"
        memory = root / "memory"
        other = root / "other"
        for path in (pack / "skills" / "demo", pack / "skills" / "_template", store, memory, other):
            path.mkdir(parents=True)
        (pack / "skills" / "demo" / "SKILL.md").write_text("---\nname: demo\n---\n", encoding="utf-8")
        (pack / "skills" / "_template" / "SKILL.md").write_text("---\nname: t\n---\n", encoding="utf-8")
        (pack / "scripts").mkdir()
        shutil.copy(ROOT / "scripts" / "store.sh", pack / "scripts" / "store.sh")

        (memory / "CLAUDE.md").write_text(
            "# memory\n\nSTORE: file " + str(store) + "\n", encoding="utf-8"
        )
        old = (date.today() - timedelta(days=60)).isoformat()
        (store / "rules-demo.yml").write_text(
            f"version: 1\nskill: demo\nupdated: '{old}'\nrules: []\n", encoding="utf-8"
        )

        env = os.environ.copy()
        env.update(
            {
                "MOLT_DIR": str(pack),
                "MOLT_LOCAL_DIR": str(root / "local"),
                "MOLT_CACHE_DIR": str(root / "cache"),
                "CLAUDE_CONFIG_DIR": str(memory),
                "OPENCODE_CONFIG_DIR": str(other),
            }
        )

        payload = run_status(env)
        if payload["skills"] != 1:
            raise AssertionError(f"expected 1 skill, got {payload['skills']}")
        if payload["store"] != f"file {store}":
            raise AssertionError(payload["store"])
        if payload["backend"] != f"file {store}":
            raise AssertionError(payload["backend"])
        if not payload["store_cached"]:
            raise AssertionError("the file store should be readable")
        if [row["skill"] for row in payload["stale"]] != ["demo"]:
            raise AssertionError(payload["stale"])

        (store / "rules-demo.yml").write_text(
            f"version: 1\nskill: demo\nupdated: '{date.today().isoformat()}'\nrules: []\n",
            encoding="utf-8",
        )
        payload = run_status(env)
        if payload["stale"]:
            raise AssertionError("a fresh rule file should not be stale")

        (memory / "CLAUDE.md").write_text("# memory\n", encoding="utf-8")
        payload = run_status(env)
        if payload["store"] != "none" or payload["store_cached"]:
            raise AssertionError("a missing store should be reported, not guessed")

    print("ok: status reads version, store, skills, and stale rules")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
