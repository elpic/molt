#!/usr/bin/env python3
"""Test the Conventional Commit version calculation."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from next_version import Commit, bump_for, next_version  # noqa: E402


def check(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def main() -> int:
    check(bump_for([Commit("feat: add commands", "")]) == "minor", "feat")
    check(bump_for([Commit("fix: repair installer", "")]) == "patch", "fix")
    check(bump_for([Commit("feat!: replace the store", "")]) == "major", "feat!")
    check(
        bump_for([Commit("feat: add commands", "BREAKING CHANGE: store moved")])
        == "major",
        "breaking body",
    )
    check(bump_for([Commit("revert: feat: add commands", "")]) == "patch", "revert")
    check(
        bump_for([Commit('Revert "feat: add commands" (#61)', "")]) == "patch",
        "github revert title",
    )
    check(bump_for([Commit("chore: tidy docs", "")]) == "none", "chore")
    check(
        bump_for([Commit("fix: one", ""), Commit("feat: two", "")]) == "minor",
        "highest bump wins",
    )
    check(
        bump_for([Commit("feat: one", ""), Commit("fix!: two", "")]) == "major",
        "breaking wins",
    )

    check(next_version("v0.2.0", "patch") == "v0.2.1", "patch version")
    check(next_version("v0.2.0", "minor") == "v0.3.0", "minor version")
    check(next_version("v0.2.0", "major") == "v1.0.0", "major version")
    check(next_version("v0.2.3", "patch") == "v0.2.4", "patch increment")
    check(next_version(None, "patch") == "v0.0.1", "first patch")
    check(next_version(None, "minor") == "v0.1.0", "first minor")
    check(next_version("v0.2.0", "none") is None, "none")

    print("ok: bump detection and version calculation")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
