#!/usr/bin/env python3
"""Compare two promptfoo result files and fail on a behavior regression.

Used by the Behavior Evals workflow: run the released prompt as the baseline,
run the working tree, and fail only when a skill gets worse. Prints Markdown so
the same text can go to the job summary.

Usage:
  python3 scripts/eval_compare.py <baseline.json> <current.json> [--tolerance N]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def summarize(path: Path) -> dict:
    document = json.loads(path.read_text(encoding="utf-8"))
    suites: dict[str, dict] = {}
    errors = 0
    for result in document.get("results", {}).get("results", []):
        skill = (result.get("vars") or {}).get("skill")
        if not skill:
            continue
        bucket = suites.setdefault(skill, {"passed": 0, "total": 0})
        bucket["total"] += 1
        if result.get("success"):
            bucket["passed"] += 1
        response = result.get("response") or {}
        if result.get("error") or response.get("error"):
            errors += 1
    return {
        "suites": suites,
        "passed": sum(bucket["passed"] for bucket in suites.values()),
        "total": sum(bucket["total"] for bucket in suites.values()),
        "errors": errors,
    }


def compare(baseline: dict, current: dict, tolerance: int) -> tuple[list[dict], bool]:
    skills = sorted(set(baseline["suites"]) | set(current["suites"]))
    rows = []
    regressions = []
    for skill in skills:
        before = baseline["suites"].get(skill, {"passed": 0, "total": 0})
        after = current["suites"].get(skill, {"passed": 0, "total": 0})
        delta = after["passed"] - before["passed"]
        rows.append(
            {
                "skill": skill,
                "before": before,
                "after": after,
                "delta": delta,
            }
        )
        if delta < 0:
            regressions.append(skill)

    overall_delta = current["passed"] - baseline["passed"]
    # A current run with transport errors proves nothing, even when the
    # baseline errored the same way. Baseline errors alone are not a regression.
    ok = overall_delta >= -tolerance and not regressions and current["errors"] == 0
    return rows, ok


def markdown(rows: list[dict], baseline: dict, current: dict, ok: bool) -> str:
    lines = [
        "| skill | baseline | current | delta |",
        "|---|---:|---:|---:|",
    ]
    for row in rows:
        before = f"{row['before']['passed']}/{row['before']['total']}"
        after = f"{row['after']['passed']}/{row['after']['total']}"
        lines.append(f"| {row['skill']} | {before} | {after} | {row['delta']:+d} |")
    lines.append(
        f"| **overall** | **{baseline['passed']}/{baseline['total']}** | "
        f"**{current['passed']}/{current['total']}** | "
        f"**{current['passed'] - baseline['passed']:+d}** |"
    )
    if baseline["errors"] or current["errors"]:
        lines.append("")
        lines.append(
            f"transport errors: baseline {baseline['errors']}, current {current['errors']}"
        )
    lines.append("")
    lines.append("regression" if not ok else "no regression")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Compare two promptfoo result files.")
    parser.add_argument("baseline", type=Path)
    parser.add_argument("current", type=Path)
    parser.add_argument(
        "--tolerance",
        type=int,
        default=0,
        help="allowed overall drop in passed cases (default 0)",
    )
    args = parser.parse_args()

    for path in (args.baseline, args.current):
        if not path.is_file():
            print(f"eval_compare: missing result file: {path}", file=sys.stderr)
            return 1

    baseline = summarize(args.baseline)
    current = summarize(args.current)
    rows, ok = compare(baseline, current, args.tolerance)
    print(markdown(rows, baseline, current, ok))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
