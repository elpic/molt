#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml"]
# ///
"""Convert a legacy Markdown molt rule file to the YAML store.

Reads one `<skill>.md` from a gist or a local file, parses the Active,
Probation, and Retired sections, and emits `rules-<skill>.yml` per
protocol/rules-format.md. Read-only: it never edits the gist.

  uv run --no-project --with pyyaml scripts/migrate_rule_store.py \
    --store <gist-id> --skill debugging --out /tmp/molt-yaml

  uv run --no-project --with pyyaml scripts/migrate_rule_store.py \
    --file debugging.md --skill debugging --stdout

  uv run --no-project --with pyyaml scripts/migrate_rule_store.py \
    --check /tmp/molt-yaml/rules-debugging.yml
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

try:
    import yaml
except ModuleNotFoundError:  # pragma: no cover - the error is the point
    raise SystemExit(
        "pyyaml is required: uv run --no-project --with pyyaml "
        "scripts/migrate_rule_store.py ..."
    )

TITLE_RE = re.compile(r"^# Rules\s+[—-]\s+(?P<skill>[a-z0-9-]+)\s*$")
UPDATED_RE = re.compile(r"^updated:\s*(?P<date>\d{4}-\d{2}-\d{2})\s*$")
SECTION_RE = re.compile(r"^## (?P<section>Active|Probation|Retired)\s*$")
RULE_RE = re.compile(
    r"^- \*\*(?P<id>[A-Za-z]{1,3}\d+)\*\*\s+·\s+(?P<confidence>[0-9.]+)\s+·\s+(?P<text>.*)$"
)
EVIDENCE_RE = re.compile(
    r"^\s{2,}- (?P<date>\d{4}-\d{2}-\d{2})\s+·\s+(?P<note>.*)$"
)
RETIRED_RE = re.compile(
    r"^- ~~(?P<id>[A-Za-z]{1,3}\d+)~~(?:\s+·\s+retired\s+(?P<date>\d{4}-\d{2}-\d{2}))?"
    r"\s+·\s+(?P<reason>.*)$"
)
RETIRED_DASH_RE = re.compile(
    r"^- ~~(?P<id>[A-Za-z]{1,3}\d+)~~\s+[—-]\s+(?P<reason>.*)$"
)
ID_RE = re.compile(r"^[A-Z]{1,3}\d+$")
SKILL_RE = re.compile(r"^[a-z0-9-]+$")
PREFIX_RE = re.compile(r"^[A-Z]{1,3}$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def parse_markdown(
    text: str,
    *,
    skill: str | None = None,
    prefix: str | None = None,
    updated: str | None = None,
) -> dict:
    """Parse the current Markdown rule format into the YAML document shape."""
    detected_skill = skill
    detected_updated = updated
    rules: list[dict] = []
    unparsed: list[str] = []
    section: str | None = None
    current: dict | None = None
    current_evidence: dict | None = None

    def flush() -> None:
        nonlocal current, current_evidence
        if current is not None:
            rules.append(current)
        current = None
        current_evidence = None

    for raw in text.splitlines():
        line = raw.rstrip()

        if not line.strip() or line.strip() == "_none_":
            continue

        match = TITLE_RE.match(line)
        if match:
            detected_skill = detected_skill or match.group("skill")
            continue

        match = UPDATED_RE.match(line)
        if match:
            detected_updated = detected_updated or match.group("date")
            continue

        match = SECTION_RE.match(line)
        if match:
            flush()
            section = match.group("section").lower()
            continue

        match = RULE_RE.match(line)
        if match:
            flush()
            current = {
                "id": match.group("id").upper(),
                "status": section or "probation",
                "confidence": float(match.group("confidence")),
                "rule": match.group("text").strip(),
                "applies_to": [detected_skill] if detected_skill else [],
                "scope": "all",
                "evidence": [],
            }
            continue

        match = EVIDENCE_RE.match(line)
        if match and current is not None:
            evidence = {
                "date": match.group("date"),
                "note": match.group("note").strip(),
            }
            current["evidence"].append(evidence)
            current_evidence = evidence
            continue

        if section == "retired":
            match = RETIRED_RE.match(line) or RETIRED_DASH_RE.match(line)
            if match:
                flush()
                reason = match.group("reason").strip()
                retired_date = (match.groupdict().get("date") or "").strip()
                if not retired_date:
                    found = re.search(r"\((\d{4}-\d{2}-\d{2})\)", reason)
                    retired_date = found.group(1) if found else ""
                replaced = re.search(r"replaced by ([A-Za-z]{1,3}\d+)", reason, re.I)
                clean_reason = re.sub(r"\s*\(\d{4}-\d{2}-\d{2}\)\s*", "", reason).strip()
                rules.append(
                    {
                        "id": match.group("id").upper(),
                        "status": "retired",
                        "confidence": 0.0,
                        "applies_to": [detected_skill] if detected_skill else [],
                        "scope": "all",
                        "evidence": [],
                        "retired": {
                            "date": retired_date or detected_updated or str(date.today()),
                            "reason": clean_reason,
                            "replaced_by": replaced.group(1).upper() if replaced else None,
                        },
                    }
                )
                continue

        if current is not None:
            if current_evidence is not None and raw[:1].isspace():
                current_evidence["note"] += " " + line.strip()
            else:
                current["rule"] += " " + line.strip()
            continue

        unparsed.append(line)

    flush()

    if unparsed:
        sample = "; ".join(unparsed[:3])
        raise ValueError(f"could not parse {len(unparsed)} line(s): {sample}")

    if not detected_skill:
        raise ValueError("could not determine the skill name; pass --skill")
    if not detected_updated:
        detected_updated = str(date.today())
    if not prefix:
        first = rules[0]["id"] if rules else ""
        found = re.match(r"^[A-Z]+", first)
        prefix = found.group(0) if found else ""

    document = {
        "version": 1,
        "skill": detected_skill,
        "prefix": prefix,
        "updated": detected_updated,
        "rules": rules,
    }
    validate_document(document)
    return document


def validate_document(document: dict) -> None:
    """Raise ValueError when a document does not match the rule schema."""
    if document.get("version") != 1:
        raise ValueError("version must be 1")

    skill = document.get("skill")
    if not isinstance(skill, str) or not SKILL_RE.fullmatch(skill):
        raise ValueError(f"invalid skill: {skill!r}")

    prefix = document.get("prefix")
    if not isinstance(prefix, str) or not PREFIX_RE.fullmatch(prefix):
        raise ValueError(f"invalid prefix: {prefix!r}")

    updated = document.get("updated")
    if not isinstance(updated, str) or not DATE_RE.fullmatch(updated):
        raise ValueError(f"invalid updated date: {updated!r}")

    rules = document.get("rules")
    if not isinstance(rules, list):
        raise ValueError("rules must be a list")

    seen: set[str] = set()
    for index, rule in enumerate(rules, start=1):
        if not isinstance(rule, dict):
            raise ValueError(f"rule {index} is not a mapping")
        rule_id = rule.get("id")
        if not isinstance(rule_id, str) or not ID_RE.fullmatch(rule_id):
            raise ValueError(f"rule {index}: invalid id {rule_id!r}")
        if not rule_id.startswith(prefix):
            raise ValueError(f"rule {index}: id {rule_id} does not start with {prefix}")
        if rule_id in seen:
            raise ValueError(f"duplicate id: {rule_id}")
        seen.add(rule_id)

        status = rule.get("status")
        if status not in {"active", "probation", "retired"}:
            raise ValueError(f"{rule_id}: invalid status {status!r}")

        confidence = rule.get("confidence")
        if not isinstance(confidence, (int, float)) or not 0 <= confidence <= 1:
            raise ValueError(f"{rule_id}: confidence must be between 0 and 1")

        applies_to = rule.get("applies_to")
        if (
            not isinstance(applies_to, list)
            or not applies_to
            or any(not isinstance(item, str) or not item for item in applies_to)
        ):
            raise ValueError(f"{rule_id}: applies_to must be a non-empty list of strings")

        scope = rule.get("scope")
        if not isinstance(scope, str) or not scope:
            raise ValueError(f"{rule_id}: scope must be a non-empty string")

        if status != "retired":
            statement = rule.get("rule")
            if not isinstance(statement, str) or not statement.strip():
                raise ValueError(f"{rule_id}: rule statement is required")
            evidence = rule.get("evidence")
            if not isinstance(evidence, list) or not evidence:
                raise ValueError(f"{rule_id}: at least one evidence item is required")
            for item in evidence:
                if not isinstance(item, dict):
                    raise ValueError(f"{rule_id}: evidence item is not a mapping")
                if not DATE_RE.fullmatch(str(item.get("date", ""))):
                    raise ValueError(f"{rule_id}: evidence date must be ISO")
                if not isinstance(item.get("note"), str) or not item["note"].strip():
                    raise ValueError(f"{rule_id}: evidence note is required")
        else:
            retired = rule.get("retired")
            if not isinstance(retired, dict):
                raise ValueError(f"{rule_id}: retired rules need a retired mapping")
            if not DATE_RE.fullmatch(str(retired.get("date", ""))):
                raise ValueError(f"{rule_id}: retired date must be ISO")
            if not isinstance(retired.get("reason"), str) or not retired["reason"].strip():
                raise ValueError(f"{rule_id}: retired reason is required")
            replaced = retired.get("replaced_by")
            if replaced is not None and (
                not isinstance(replaced, str) or not ID_RE.fullmatch(replaced)
            ):
                raise ValueError(f"{rule_id}: replaced_by must be a rule id")

    if not rules:
        return


class RuleDumper(yaml.SafeDumper):
    """Emit long prose as folded scalars instead of wrapped plain strings."""


def _represent_string(dumper: yaml.SafeDumper, data: str):
    style = ">" if len(data) > 80 else None
    return dumper.represent_scalar("tag:yaml.org,2002:str", data, style=style)


RuleDumper.add_representer(str, _represent_string)


def to_yaml(document: dict) -> str:
    """Render the document with a stable header and key order."""
    header = "# molt, one file per skill. Schema: protocol/rules-format.md\n"
    body = yaml.dump(
        document,
        Dumper=RuleDumper,
        sort_keys=False,
        allow_unicode=True,
        default_flow_style=False,
        width=88,
    )
    return header + body


def read_source(args: argparse.Namespace) -> tuple[str, str | None]:
    if args.file:
        path = Path(args.file)
        skill = args.skill or path.stem
        return path.read_text(encoding="utf-8"), skill
    if args.store:
        if not args.skill:
            raise SystemExit("--store needs --skill, for example --skill debugging")
        filename = args.filename or f"{args.skill}.md"
        command = [
            "gh",
            "gist",
            "view",
            args.store,
            "--filename",
            filename,
            "--raw",
        ]
        try:
            result = subprocess.run(
                command, check=True, capture_output=True, text=True
            )
        except FileNotFoundError:
            raise SystemExit("gh is required to read a gist")
        except subprocess.CalledProcessError as error:
            raise SystemExit(error.stderr.strip() or f"could not read {filename}")
        return result.stdout, args.skill
    raise SystemExit("use --file or --store; --check validates an existing file")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--file", help="local Markdown rule file")
    source.add_argument("--store", help="gist id to read from")
    parser.add_argument("--skill", help="skill name, inferred from the file when possible")
    parser.add_argument("--filename", help="gist file name, defaults to <skill>.md")
    parser.add_argument("--prefix", help="rule prefix, inferred from the ids")
    parser.add_argument("--updated", help="updated date, inferred from the file")
    parser.add_argument("--out", type=Path, default=Path("/tmp/molt-yaml"))
    parser.add_argument("--stdout", action="store_true", help="print the YAML instead of writing it")
    parser.add_argument("--check", type=Path, help="validate an existing YAML file")
    args = parser.parse_args()

    if args.check:
        document = yaml.safe_load(args.check.read_text(encoding="utf-8"))
        validate_document(document)
        print(f"ok: {args.check}")
        return 0

    text, skill = read_source(args)
    document = parse_markdown(
        text,
        skill=skill,
        prefix=args.prefix.upper() if args.prefix else None,
        updated=args.updated,
    )
    rendered = to_yaml(document)

    if args.stdout:
        print(rendered, end="")
        return 0

    args.out.mkdir(parents=True, exist_ok=True)
    target = args.out / f"rules-{document['skill']}.yml"
    target.write_text(rendered, encoding="utf-8")

    counts: dict[str, int] = {}
    for rule in document["rules"]:
        counts[rule["status"]] = counts.get(rule["status"], 0) + 1
    summary = ", ".join(f"{count} {status}" for status, count in sorted(counts.items()))
    print(f"wrote {target} ({summary or 'no rules'})")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except ValueError as error:
        print(f"error: {error}", file=sys.stderr)
        raise SystemExit(1)
