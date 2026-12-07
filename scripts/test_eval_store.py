#!/usr/bin/env python3
"""Test the memory backend and the store evaluation.

No network, no real store: the fixtures live in MemoryBackend and carry exact
dates, so every state (evolving, stagnant, new, unknown) is deterministic.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from backend_memory import MemoryBackend  # noqa: E402
from eval_store import MemoryStore, evaluate, strict_failure  # noqa: E402

TODAY = date(2026, 12, 7)
OLD = TODAY - timedelta(days=40)
RECENT = TODAY - timedelta(days=5)


def check(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def rules_document(updated: date, rules: str) -> str:
    return (
        "version: 1\n"
        "skill: demo\n"
        "prefix: DM\n"
        f"updated: {updated.isoformat()}\n"
        "rules:\n" + rules
    )


def baseline_rules() -> str:
    return f"""  - id: DM1
    status: active
    confidence: 0.6
    rule: The seed rule.
    applies_to: [demo]
    scope: all
    evidence:
      - date: {OLD.isoformat()}
        note: 'seed: unverified baseline'
  - id: DM2
    status: active
    confidence: 0.7
    rule: The rule that gets retired.
    applies_to: [demo]
    scope: all
    evidence:
      - date: {OLD.isoformat()}
        note: it worked once
  - id: DM3
    status: probation
    confidence: 0.5
    rule: The rule that gets refined.
    applies_to: [demo]
    scope: all
    evidence:
      - date: {OLD.isoformat()}
        note: it worked once
"""


def current_rules() -> str:
    return f"""  - id: DM1
    status: active
    confidence: 0.75
    rule: The seed rule.
    applies_to: [demo]
    scope: all
    evidence:
      - date: {OLD.isoformat()}
        note: 'seed: unverified baseline'
      - date: {RECENT.isoformat()}
        note: confirmed in a real run
  - id: DM2
    status: retired
    confidence: 0.0
    applies_to: [demo]
    scope: all
    evidence: []
    retired:
      date: {RECENT.isoformat()}
      reason: replaced by DM4
      replaced_by: DM4
  - id: DM3
    status: probation
    confidence: 0.55
    rule: The rule that gets refined, now narrower.
    applies_to: [demo]
    scope: all
    evidence:
      - date: {OLD.isoformat()}
        note: it worked once
      - date: {RECENT.isoformat()}
        note: narrowed after a miss
  - id: DM4
    status: probation
    confidence: 0.5
    rule: A new heuristic from the last run.
    applies_to: [demo]
    scope: all
    evidence:
      - date: {RECENT.isoformat()}
        note: a failure no rule covered
  - id: DM5
    status: active
    confidence: 0.2
    rule: An active rule with no evidence.
    applies_to: [demo]
    scope: all
    evidence: []
"""


def wonky_topics() -> str:
    return f"""version: 1
topics:
  - slug: good
    file: topic-good.md
    confidence: high
    updated: {RECENT.isoformat()}
    review_after: {(TODAY + timedelta(days=30)).isoformat()}
    status: active
  - slug: gone
    file: topic-gone.md
    confidence: medium
    updated: {OLD.isoformat()}
    review_after: {(TODAY + timedelta(days=30)).isoformat()}
    status: active
  - slug: stale
    file: topic-stale.md
    confidence: medium
    updated: {OLD.isoformat()}
    review_after: {(TODAY - timedelta(days=10)).isoformat()}
    status: active
"""


def evolving_backend() -> MemoryBackend:
    store = MemoryBackend()
    store.write("rules-demo.yml", rules_document(OLD, baseline_rules()), when=OLD)
    store.write("topics.yml", wonky_topics(), when=OLD)
    store.write("topic-good.md", "# good\n", when=OLD)
    store.write("topic-stale.md", "# stale\n", when=OLD)
    store.write("topic-orphan.md", "# orphan\n", when=OLD)
    store.write("rules-demo.yml", rules_document(RECENT, current_rules()), when=RECENT)
    return store


def test_evolving() -> None:
    payload = evaluate(MemoryStore(evolving_backend()), since=30, stale_days=90, skill="demo", today=TODAY)
    skill = payload["skills"][0]
    check(skill["state"] == "evolving", f"expected evolving, got {skill['state']}")
    check(skill["added"] == 2, f"expected 2 added rules, got {skill['added']}")
    check(skill["newly_retired"] == 1, f"expected 1 retirement, got {skill['newly_retired']}")
    check(skill["refined"] == 1, f"expected 1 refinement, got {skill['refined']}")
    check(skill["evidence_added"] == 3, f"expected 3 evidence items, got {skill['evidence_added']}")
    check(skill["confidence_delta"] > 0, "confidence should rise")
    check(payload["verdict"] == "evolving", "verdict should be evolving")

    health = " ".join(skill["health"])
    check("DM5 has no evidence" in health, health)
    check("DM5 is active at confidence 0.20" in health, health)

    topics = {row["slug"]: row["state"] for row in payload["topics"]}
    check(topics["good"] == "ok", topics)
    check(topics["gone"] == "missing file", topics)
    check(topics["stale"] == "overdue", topics)
    check(topics["orphan"] == "not indexed", topics)

    check(strict_failure(payload), "health failures should trip the strict gate")
    print("ok: an evolving store reports additions, retirements, refinements, and evidence")


def test_stagnant() -> None:
    store = MemoryBackend()
    store.write("rules-demo.yml", rules_document(OLD, baseline_rules()), when=OLD)
    payload = evaluate(MemoryStore(store), since=30, stale_days=90, skill="demo", today=TODAY)
    skill = payload["skills"][0]
    check(skill["state"] == "stagnant", f"expected stagnant, got {skill['state']}")
    check(strict_failure(payload), "stagnation should trip the strict gate")
    print("ok: an unchanged store is stagnant and fails --strict")


def test_new_and_unknown() -> None:
    store = MemoryBackend()
    store.write("rules-demo.yml", rules_document(RECENT, current_rules()), when=RECENT)
    payload = evaluate(MemoryStore(store), since=30, stale_days=90, skill="demo", today=TODAY)
    check(payload["skills"][0]["state"] == "new", payload["skills"][0]["state"])

    class NoHistory:
        def backend_label(self) -> str:
            return "plain"

        def list(self) -> list[str]:
            return ["rules-demo.yml"]

        def read(self, name: str, rev: str | None = None) -> tuple[str | None, str | None]:
            return rules_document(RECENT, baseline_rules()), None

        def revisions(self, limit: int = 200) -> tuple[list[dict], str | None]:
            return [], "unsupported"

    payload = evaluate(NoHistory(), since=30, stale_days=90, skill="demo", today=TODAY)
    check(payload["skills"][0]["state"] == "unknown", payload["skills"][0]["state"])
    check(payload["verdict"] == "unknown", payload["verdict"])
    check(not strict_failure(payload), "unknown history should not fail --strict")
    print("ok: a young store is new, and no history is unknown rather than a failure")


def test_memory_cli() -> None:
    store = evolving_backend()
    with tempfile.TemporaryDirectory() as work:
        state = Path(work) / "memory.json"
        store.save(state)
        env = os.environ.copy()
        env["MOLT_MEMORY_STATE"] = str(state)
        env["PYTHONPATH"] = str(Path(__file__).resolve().parent)
        result = subprocess.run(
            [
                sys.executable,
                str(Path(__file__).resolve().parent / "eval_store.py"),
                "--store",
                f"cmd {sys.executable} {Path(__file__).resolve().parent / 'backend_memory.py'}",
                "--since",
                "30",
                "--json",
            ],
            text=True,
            capture_output=True,
            env=env,
            check=False,
        )
        check(result.returncode == 0, result.stderr)
        payload = json.loads(result.stdout)
        check(payload["backend"].startswith("cmd "), payload["backend"])
        check("backend_memory.py" in payload["backend"], payload["backend"])
        check(payload["verdict"] == "evolving", payload["verdict"])

        history = subprocess.run(
            ["bash", str(Path(__file__).resolve().parent / "store.sh"), "history", "--format", "tsv"],
            text=True,
            capture_output=True,
            env={**env, "MOLT_STORE": f"cmd {sys.executable} {Path(__file__).resolve().parent / 'backend_memory.py'}"},
            check=False,
        )
        check(history.returncode == 0, history.stderr)
        check("memory: write" in history.stdout, history.stdout)
    print("ok: the memory backend works across processes through STORE: cmd")


def main() -> int:
    test_evolving()
    test_stagnant()
    test_new_and_unknown()
    test_memory_cli()
    print("all eval tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
