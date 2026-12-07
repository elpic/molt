#!/usr/bin/env python3
"""Compute the next SemVer from Conventional Commits since the last tag.

Rules:
  feat! / BREAKING CHANGE  -> major
  feat                     -> minor
  fix, perf, revert        -> patch
  anything else            -> no release

Usage:
  python3 scripts/next_version.py --github
  python3 scripts/next_version.py --previous v0.2.0
  python3 scripts/next_version.py --previous v0.2.0 --to HEAD
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from dataclasses import dataclass

BREAKING_SUBJECT = re.compile(r"^[a-zA-Z]+(?:\([^)]+\))?!:")
FEAT_SUBJECT = re.compile(r"^feat(?:\([^)]+\))?:")
FIX_SUBJECT = re.compile(r"^(?:fix|perf)(?:\([^)]+\))?:")
# Conventional `revert:` and GitHub's `Revert "feat: ..."` title both undo a
# change that already shipped, so they need a patch release of their own.
REVERT_SUBJECT = re.compile(r'^(?:revert(?:\([^)]+\))?:|Revert ")')
BREAKING_BODY = re.compile(r"^BREAKING[ -]CHANGE:", re.MULTILINE)


@dataclass
class Commit:
    subject: str
    body: str


def bump_for(commits: list[Commit]) -> str:
    """Return major, minor, patch, or none for the highest release-worthy bump."""
    bump = "none"
    for commit in commits:
        if BREAKING_SUBJECT.match(commit.subject) or BREAKING_BODY.search(commit.body):
            return "major"
        if FEAT_SUBJECT.match(commit.subject):
            bump = "minor"
        elif (
            FIX_SUBJECT.match(commit.subject) or REVERT_SUBJECT.match(commit.subject)
        ) and bump == "none":
            bump = "patch"
    return bump


def next_version(previous: str | None, bump: str) -> str | None:
    """Return the next vX.Y.Z, or None when the bump is none."""
    if bump == "none":
        return None

    if previous:
        core = previous.lstrip("v").split("-", 1)[0]
        major, minor, patch = (int(part) for part in core.split("."))
    else:
        major = minor = patch = 0

    if bump == "major":
        return f"v{major + 1}.0.0"
    if bump == "minor":
        return f"v{major}.{minor + 1}.0"
    if bump == "patch":
        return f"v{major}.{minor}.{patch + 1}"
    raise ValueError(f"unknown bump: {bump}")


def latest_tag() -> str | None:
    try:
        return subprocess.check_output(
            ["git", "describe", "--tags", "--abbrev=0"],
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip() or None
    except subprocess.CalledProcessError:
        return None


def read_commits(rev_range: str) -> list[Commit]:
    output = subprocess.check_output(
        ["git", "log", "--format=%s%x00%b%x00", rev_range],
        text=True,
    )
    fields = output.split("\x00")
    commits: list[Commit] = []
    for index in range(0, len(fields) - 1, 2):
        subject = fields[index].strip()
        body = fields[index + 1].strip()
        if subject:
            commits.append(Commit(subject, body))
    return commits


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--previous", help="tag to start from; defaults to the latest tag")
    parser.add_argument("--to", default="HEAD", help="end revision, default HEAD")
    parser.add_argument(
        "--github",
        action="store_true",
        help="print key=value lines for $GITHUB_OUTPUT",
    )
    args = parser.parse_args()

    previous = args.previous if args.previous is not None else latest_tag()
    rev_range = f"{previous}..{args.to}" if previous else args.to
    commits = read_commits(rev_range)
    bump = bump_for(commits)
    version = next_version(previous, bump)

    if args.github:
        print(f"previous={previous or ''}")
        print(f"bump={bump}")
        print(f"value={version or ''}")
    else:
        print(f"previous: {previous or '(none)'}")
        print(f"commits:  {len(commits)}")
        print(f"bump:     {bump}")
        print(f"version:  {version or '(none)'}")
        if bump != "none":
            for commit in commits:
                if BREAKING_SUBJECT.match(commit.subject) or BREAKING_BODY.search(commit.body):
                    print(f"  major: {commit.subject}")
                elif FEAT_SUBJECT.match(commit.subject):
                    print(f"  minor: {commit.subject}")
                elif FIX_SUBJECT.match(commit.subject):
                    print(f"  patch: {commit.subject}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
