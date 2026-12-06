#!/usr/bin/env python3
"""Test the Markdown-to-YAML rule migrator against a fixture."""

from __future__ import annotations

import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from migrate_rule_store import parse_markdown, to_yaml, validate_document  # noqa: E402


def check(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def main() -> int:
    fixture = (ROOT / "tests" / "fixtures" / "debugging.md").read_text(encoding="utf-8")
    document = parse_markdown(fixture, skill="debugging")

    check(document["version"] == 1, "version")
    check(document["skill"] == "debugging", "skill")
    check(document["prefix"] == "D", "prefix")
    check(document["updated"] == "2026-12-06", "updated")
    check(len(document["rules"]) == 4, "rule count")

    by_id = {rule["id"]: rule for rule in document["rules"]}
    check(by_id["D1"]["status"] == "active", "D1 status")
    check(by_id["D1"]["confidence"] == 0.9, "D1 confidence")
    check(len(by_id["D1"]["evidence"]) == 2, "D1 evidence")
    check(by_id["D1"]["applies_to"] == ["debugging"], "D1 applies_to")

    check(by_id["D3"]["status"] == "probation", "D3 status")
    check("continues on the next line" in by_id["D3"]["rule"], "wrapped rule text")
    check(
        "wraps onto a second line" in by_id["D3"]["evidence"][0]["note"],
        "wrapped evidence",
    )

    retired = by_id["D4"]
    check(retired["status"] == "retired", "D4 status")
    check(retired["retired"]["date"] == "2026-11-20", "D4 date")
    check(retired["retired"]["replaced_by"] == "D3", "D4 replacement")
    check("replaced by D3" in retired["retired"]["reason"], "D4 reason")

    rendered = to_yaml(document)
    loaded = yaml.safe_load(rendered)
    validate_document(loaded)
    check(loaded == document, "YAML round trip")

    duplicate = {
        "version": 1,
        "skill": "debugging",
        "prefix": "D",
        "updated": "2026-12-06",
        "rules": [
            {
                "id": "D1",
                "status": "probation",
                "confidence": 0.5,
                "rule": "one",
                "applies_to": ["debugging"],
                "scope": "all",
                "evidence": [{"date": "2026-12-06", "note": "seed"}],
            },
            {
                "id": "D1",
                "status": "probation",
                "confidence": 0.5,
                "rule": "two",
                "applies_to": ["debugging"],
                "scope": "all",
                "evidence": [{"date": "2026-12-06", "note": "seed"}],
            },
        ],
    }
    try:
        validate_document(duplicate)
    except ValueError as error:
        check("duplicate id" in str(error), f"duplicate error: {error}")
    else:
        raise AssertionError("duplicate ids passed validation")

    print("ok: markdown to yaml, 4 rules, round trip, duplicate rejected")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
