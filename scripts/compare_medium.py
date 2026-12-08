#!/usr/bin/env python3
"""Compare the medium-post skill with the current writing prompt.

Runs the same briefs through the model for each variant, scores every draft with
`evals/medium_review.py` (the house review criteria), and prints a per-check
table. The CLI transport is bounded: a timeout kills the whole process group, so
a prompt that loops cannot hang the run.

  python3 scripts/compare_medium.py [--brief explainer] [--timeout 240]
"""

from __future__ import annotations

import argparse
import json
import os
import re
import signal
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    print("compare_medium: PyYAML is required", file=sys.stderr)
    raise SystemExit(1)

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "evals"))

import medium_review as review  # noqa: E402

VARIANTS = {
    "molt-medium-post": ROOT / "skills" / "medium-post" / "SKILL.md",
    "current-writing": ROOT / "evals" / "compare" / "baseline-writing.md",
}
CHECKS = [
    "check_title",
    "check_subtitle",
    "check_opening",
    "check_structure",
    "check_markdown",
    "check_sources",
    "check_takeaway",
    "check_counterpoint",
    "check_em_dashes",
]
LABELS = {
    "check_title": "Title 40-70",
    "check_subtitle": "Subtitle 80-160",
    "check_opening": "Opening",
    "check_structure": "Structure",
    "check_markdown": "Paste-ready",
    "check_sources": "Sources",
    "check_takeaway": "Ending",
    "check_counterpoint": "Counterpoint",
    "check_em_dashes": "Em dashes",
}


def build_prompt(variant: str, text: str, brief: str) -> str:
    if variant == "molt-medium-post":
        header = (
            'You are executing the molt skill "medium-post". Its procedure and seed rules follow.\n'
            "Follow them exactly. Do not use tools, edit files, or ask to continue; answer in text."
        )
    else:
        header = (
            "Follow the instructions below exactly. Do not use tools, edit files, or ask to continue; "
            "answer in text."
        )
    return "\n\n".join(
        [
            header,
            text.strip(),
            "## Task\n" + brief.strip(),
            "## Response\nProduce the work product. Keep the total response under 1,600 words.",
        ]
    )


def run_model(prompt: str, timeout: int) -> tuple[str | None, str | None, float]:
    started = time.time()
    process = subprocess.Popen(
        ["opencode", "run", "--standalone", "--format", "json", "--archived", prompt],
        cwd=tempfile.gettempdir(),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        start_new_session=True,
    )
    try:
        stdout, stderr = process.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        # The child can leave a server holding the pipe open. Close our ends and
        # reap briefly; never wait on a pipe that another process still owns.
        for stream in (process.stdout, process.stderr):
            try:
                stream.close()
            except Exception:
                pass
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            pass
        return None, f"timed out after {timeout}s", time.time() - started

    if process.returncode != 0:
        return None, (stderr.strip() or f"opencode exited {process.returncode}")[:300], time.time() - started

    parts = []
    for line in stdout.splitlines():
        if not line.strip():
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("type") == "text" and (event.get("part") or {}).get("type") == "text":
            parts.append(event["part"]["text"])
    output = "\n".join(parts).strip()
    if not output:
        return None, "no text returned", time.time() - started
    return output, None, time.time() - started


def score(output: str) -> dict[str, dict]:
    return {name: review.CHECKS[name.replace("check_", "")](output) for name in CHECKS}


def render(results: list[dict]) -> str:
    variants = []
    for result in results:
        if result["variant"] not in variants:
            variants.append(result["variant"])

    lines = [
        "| check | " + " | ".join(variants) + " |",
        "|---|" + "---:|" * len(variants),
    ]
    for name in CHECKS:
        row = [LABELS[name]]
        for variant in variants:
            rows = [r for r in results if r["variant"] == variant]
            passed = sum(1 for r in rows if r["checks"].get(name, {}).get("pass"))
            row.append(f"{passed}/{len(rows)}")
        lines.append("| " + " | ".join(row) + " |")

    lines.append("")
    lines.append("| score | " + " | ".join(variants) + " |")
    lines.append("|---|" + "---:|" * len(variants))
    for variant in variants:
        rows = [r for r in results if r["variant"] == variant]
        passed = sum(1 for r in rows for name in CHECKS if r["checks"].get(name, {}).get("pass"))
        total = len(rows) * len(CHECKS)
        percent = (passed / total * 100) if total else 0
        lines.append(f"| **draft quality** | {passed}/{total} ({percent:.0f}%) |")

    for variant in variants:
        errors = [r for r in results if r["variant"] == variant and r["error"]]
        if errors:
            lines.append(f"| errors ({variant}) | {len(errors)} |")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Compare medium-post with the current writing prompt.")
    parser.add_argument("--brief", help="only run briefs whose description matches this regex")
    parser.add_argument("--timeout", type=int, default=240, help="per-draft timeout in seconds")
    parser.add_argument("--variant", action="append", choices=sorted(VARIANTS), help="variant to run")
    parser.add_argument("--repeat", type=int, default=1, help="runs per brief and variant")
    args = parser.parse_args()

    briefs = yaml.safe_load((ROOT / "evals" / "compare" / "briefs.yaml").read_text(encoding="utf-8"))
    if args.brief:
        pattern = re.compile(args.brief, re.IGNORECASE)
        briefs = [brief for brief in briefs if pattern.search(brief.get("description", ""))]
    variants = args.variant or list(VARIANTS)

    results = []
    for repeat in range(1, args.repeat + 1):
        for brief in briefs:
            for variant in variants:
                text = VARIANTS[variant].read_text(encoding="utf-8")
                prompt = build_prompt(variant, text, brief["vars"]["input"])
                print(
                    f"running {variant} · {brief['description']} · repeat {repeat}/{args.repeat} ...",
                    file=sys.stderr,
                )
                output, error, elapsed = run_model(prompt, args.timeout)
                record = {
                    "variant": variant,
                    "brief": brief["description"],
                    "repeat": repeat,
                    "error": error,
                    "seconds": round(elapsed, 1),
                    "words": len(output.split()) if output else 0,
                    "checks": score(output) if output else {},
                }
                results.append(record)
                print(
                    f"  {record['words']} words, {record['seconds']}s, "
                    f"{'error: ' + error if error else 'scored'}",
                    file=sys.stderr,
                )

    print(render(results))
    results_dir = ROOT / "evals" / "compare" / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    path = results_dir / f"{stamp}-medium-compare.json"
    path.write_text(json.dumps({"results": results}, indent=2), encoding="utf-8")
    print(f"\nresults: {path.relative_to(ROOT)}", file=sys.stderr)

    errors = [r for r in results if r["error"]]
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
