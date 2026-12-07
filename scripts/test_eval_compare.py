#!/usr/bin/env python3
"""Test the behavior-eval comparison used by the nightly workflow."""

from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from eval_compare import compare, markdown, summarize  # noqa: E402


def check(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def write_results(path: Path, cases: list[tuple[str, bool, bool]]) -> None:
    results = []
    for skill, success, error in cases:
        results.append(
            {
                "vars": {"skill": skill},
                "success": success,
                "error": "boom" if error else None,
                "response": {"error": "boom" if error else None},
            }
        )
    path.write_text(json.dumps({"results": {"results": results}}), encoding="utf-8")


def main() -> int:
    with tempfile.TemporaryDirectory() as work:
        root = Path(work)
        baseline = root / "baseline.json"
        current = root / "current.json"

        write_results(
            baseline,
            [("debugging", True, False), ("debugging", True, False), ("planning", True, False)],
        )
        write_results(
            current,
            [("debugging", True, False), ("debugging", True, False), ("planning", True, False)],
        )
        rows, ok = compare(summarize(baseline), summarize(current), tolerance=0)
        check(ok, "identical runs must not regress")
        check(len(rows) == 2, "expected two skills")

        write_results(
            current,
            [("debugging", True, False), ("debugging", False, False), ("planning", True, False)],
        )
        rows, ok = compare(summarize(baseline), summarize(current), tolerance=0)
        check(not ok, "a lost case must fail")
        check(rows[0]["delta"] == -1, "delta should be -1 for debugging")

        rows, ok = compare(summarize(baseline), summarize(current), tolerance=1)
        check(not ok, "per-skill regressions fail even with overall tolerance")

        write_results(
            current,
            [
                ("debugging", True, False),
                ("debugging", True, False),
                ("planning", True, False),
                ("new-skill", True, False),
            ],
        )
        rows, ok = compare(summarize(baseline), summarize(current), tolerance=0)
        check(ok, "a new suite with passing cases is not a regression")

        write_results(
            current,
            [("debugging", True, False), ("debugging", True, False), ("planning", True, True)],
        )
        rows, ok = compare(summarize(baseline), summarize(current), tolerance=0)
        check(not ok, "a transport error must fail")

        # Both runs erroring is still a failure: it proves nothing.
        write_results(
            baseline,
            [("debugging", False, True), ("planning", False, True)],
        )
        write_results(
            current,
            [("debugging", False, True), ("planning", False, True)],
        )
        rows, ok = compare(summarize(baseline), summarize(current), tolerance=0)
        check(not ok, "two errored runs must not pass as no regression")

        text = markdown(rows, summarize(baseline), summarize(current), ok)
        check("transport errors" in text, "markdown should report transport errors")

    print("ok: behavior comparison detects regressions, new suites, and errors")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
