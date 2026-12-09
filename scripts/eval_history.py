#!/usr/bin/env python3
"""Record and report behavior-eval runs produced by promptfoo.

Promptfoo writes a JSON result file. `record` appends a compact summary to
evals/history.jsonl; `report` prints the pass rate per skill over time, which is
how prompt and rule changes show whether behavior is improving.

Usage:
  python3 scripts/eval_history.py record <promptfoo.json> [--label NAME] [--ref REF]
  python3 scripts/eval_history.py report [--last N] [--json]
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HISTORY = Path(os.environ.get("MOLT_EVAL_HISTORY") or ROOT / "evals" / "history.jsonl")


def load_results(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    if path.suffix in {".yaml", ".yml"}:
        try:
            import yaml
        except ImportError:  # pragma: no cover
            raise SystemExit("eval_history: PyYAML is required to read YAML results")
        return yaml.safe_load(text)
    return json.loads(text)


def summarize(document: dict) -> dict:
    suites: dict[str, dict] = {}
    model = ""
    for result in document.get("results", {}).get("results", []):
        vars_ = result.get("vars") or {}
        skill = vars_.get("skill") or (result.get("testCase") or {}).get("vars", {}).get("skill")
        if not skill:
            continue
        bucket = suites.setdefault(skill, {"passed": 0, "total": 0})
        bucket["total"] += 1
        if result.get("success"):
            bucket["passed"] += 1
        metadata = (result.get("response") or {}).get("metadata") or {}
        if metadata.get("model"):
            model = metadata["model"]
    passed = sum(bucket["passed"] for bucket in suites.values())
    total = sum(bucket["total"] for bucket in suites.values())
    return {
        "at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "label": "",
        "ref": "",
        "model": model or "unknown",
        "passed": passed,
        "total": total,
        "suites": suites,
    }


def record(path: Path, label: str, ref: str) -> int:
    entry = summarize(load_results(path))
    entry["label"] = label
    entry["ref"] = ref
    entry["results_file"] = str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path)
    HISTORY.parent.mkdir(parents=True, exist_ok=True)
    with HISTORY.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(entry, sort_keys=True) + "\n")
    shown = HISTORY.relative_to(ROOT) if HISTORY.is_relative_to(ROOT) else HISTORY
    print(
        f"recorded {entry['passed']}/{entry['total']} "
        f"({entry['label'] or 'unlabeled'}, {entry['ref'] or 'HEAD'}) in {shown}"
    )
    return 0


def report(last: int, as_json: bool) -> int:
    if not HISTORY.is_file():
        print("eval_history: no runs recorded yet; run scripts/run-evals.sh", file=sys.stderr)
        return 1
    entries = [
        json.loads(line) for line in HISTORY.read_text(encoding="utf-8").splitlines() if line.strip()
    ][-last:]
    if as_json:
        print(json.dumps(entries, indent=2))
        return 0

    skills = sorted({skill for entry in entries for skill in entry["suites"]})
    width = max([10, *(len(skill) for skill in skills)])
    header = f"{'at':<21}{'label':<12}{'ref':<12}"
    header += "".join(f"  {skill:<{width}}" for skill in skills)
    header += f"{'overall':>9}"
    print(header)

    for entry in entries:
        row = f"{entry['at']:<21}{entry['label'][:11]:<12}{entry['ref'][:11]:<12}"
        for skill in skills:
            bucket = entry["suites"].get(skill)
            cell = "--" if not bucket else f"{bucket['passed']}/{bucket['total']}"
            row += f"  {cell:<{width}}"
        overall = f"{entry['passed']}/{entry['total']}"
        row += f"{overall:>9}"
        print(row)

    if len(entries) >= 2:
        change = entries[-1]["passed"] - entries[-2]["passed"]
        print("")
        print(f"change since the previous run: {change:+d} case(s)")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Record and report molt behavior evals.")
    sub = parser.add_subparsers(dest="command", required=True)

    rec = sub.add_parser("record", help="append one promptfoo result file to the history")
    rec.add_argument("results", type=Path)
    rec.add_argument("--label", default="manual")
    rec.add_argument("--ref", default="")

    rep = sub.add_parser("report", help="print the pass rate over recorded runs")
    rep.add_argument("--last", type=int, default=10)
    rep.add_argument("--json", action="store_true")

    args = parser.parse_args()
    if args.command == "record":
        return record(args.results, args.label, args.ref)
    return report(args.last, args.json)


if __name__ == "__main__":
    raise SystemExit(main())
