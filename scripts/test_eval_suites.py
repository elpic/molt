#!/usr/bin/env python3
"""Validate the behavior-eval YAML without calling a model.

Runs in CI: every skill has a suite, every case has an input and at least one
deterministic assertion, and the promptfoo config references every suite.

  python3 scripts/test_eval_suites.py
"""

from __future__ import annotations

import sys
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    print("test_eval_suites: PyYAML is required", file=sys.stderr)
    raise SystemExit(1)

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "evals" / "promptfooconfig.yaml"
SUITES = ROOT / "evals" / "suites"
ALLOWED_ASSERTIONS = {
    "contains",
    "icontains",
    "not-contains",
    "not-icontains",
    "equals",
    "regex",
    "javascript",
    "is-json",
    "python",
    "not-python",
}


def fail(message: str) -> None:
    print(f"FAIL: {message}", file=sys.stderr)
    raise SystemExit(1)


def skill_names() -> set[str]:
    names = set()
    for path in (ROOT / "skills").glob("*/SKILL.md"):
        if path.parent.name != "_template":
            names.add(path.parent.name)
    return names


def config_file_refs(value: object) -> list[Path]:
    refs = []
    for item in value or []:
        if not isinstance(item, str):
            continue
        if item.startswith("file://"):
            refs.append((CONFIG.parent / item.removeprefix("file://")).resolve())
    return refs


def validate_config() -> list[Path]:
    if not CONFIG.is_file():
        fail(f"missing {CONFIG.relative_to(ROOT)}")
    config = yaml.safe_load(CONFIG.read_text(encoding="utf-8"))
    if not isinstance(config, dict):
        fail("promptfooconfig.yaml is not a mapping")
    if not config.get("prompts"):
        fail("promptfooconfig.yaml has no prompts")
    providers = config.get("providers") or []
    if not providers:
        fail("promptfooconfig.yaml has no providers")
    for path in config_file_refs(providers):
        if not path.is_file():
            fail(f"provider file does not exist: {path}")

    refs = config_file_refs(config.get("tests"))
    if not refs:
        fail("promptfooconfig.yaml references no test files")
    return refs


def validate_suite(path: Path, skill: str) -> int:
    cases = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(cases, list) or not cases:
        fail(f"{path.name} must be a non-empty list of cases")
    if len(cases) < 2:
        fail(f"{path.name} needs at least two cases; one is a smoke test, not a suite")
    descriptions: set[str] = set()
    for index, case in enumerate(cases, start=1):
        if not isinstance(case, dict):
            fail(f"{path.name} case {index} is not a mapping")
        description = str(case.get("description") or "").strip()
        if not description:
            fail(f"{path.name} case {index} has no description")
        if description in descriptions:
            fail(f"{path.name} repeats the description: {description}")
        descriptions.add(description)

        variables = case.get("vars") or {}
        if variables.get("skill") != skill:
            fail(f"{path.name} case {index} has vars.skill != {skill}")
        if not str(variables.get("input") or "").strip():
            fail(f"{path.name} case {index} has no vars.input")

        assertions = case.get("assert") or []
        if not assertions:
            fail(f"{path.name} case {index} has no assertions")
        for assertion in assertions:
            kind = assertion.get("type") if isinstance(assertion, dict) else None
            if kind not in ALLOWED_ASSERTIONS:
                fail(f"{path.name} case {index} uses unsupported assertion: {kind}")
            value = assertion.get("value")
            if value is None or value == "":
                fail(f"{path.name} case {index} has an assertion without a value")
            if kind == "javascript":
                code = str(value)
                if "output" not in code:
                    fail(f"{path.name} case {index} javascript assertion does not use output")
                if "require(" in code or "process." in code:
                    fail(f"{path.name} case {index} javascript assertion reaches Node APIs")
    return len(cases)


def main() -> int:
    if not (SUITES / "_template.yaml").is_file():
        fail("evals/suites/_template.yaml is missing; it is the copyable case template")
    refs = validate_config()
    skills = skill_names()
    referenced = {path.stem for path in refs}
    suite_names = {path.stem for path in SUITES.glob("*.yaml") if path.stem != "_template"}
    if referenced != suite_names:
        missing = sorted(suite_names - referenced)
        extra = sorted(referenced - suite_names)
        fail(f"config and suites differ (not referenced: {missing}, missing file: {extra})")
    if referenced != skills:
        missing = sorted(skills - referenced)
        extra = sorted(referenced - skills)
        fail(f"suites and skills differ (no suite: {missing}, no skill: {extra})")

    total = 0
    for path in sorted(refs):
        total += validate_suite(path, path.stem)

    print(f"ok: {total} behavior cases across {len(refs)} skills")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
