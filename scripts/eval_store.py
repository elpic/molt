#!/usr/bin/env python3
"""Score whether the molt store is actually evolving.

Reads the store through scripts/store.sh, so it works for every backend. When
the backend has history, it compares the current rules with the newest revision
at or before the window start and reports what moved. It also checks rule and
topic health, because a store can move and still rot.

Usage:
  python3 scripts/eval_store.py [--since DAYS] [--stale-days DAYS]
                                [--skill NAME] [--json] [--strict]
                                [--store SPEC]

Exit codes: 0 report produced, 1 failed the strict gate or could not read the
store, 3 PyYAML is missing.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from dataclasses import dataclass, field
from datetime import date, timedelta
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover - exercised by the missing-dependency path
    print(
        "eval_store: PyYAML is required. Install it with `python3 -m pip install pyyaml` "
        "or run `uv run --no-project --with pyyaml python scripts/eval_store.py`.",
        file=sys.stderr,
    )
    raise SystemExit(3)

STORE_CLIENT = Path(__file__).resolve().with_name("store.sh")
PACK = Path(__file__).resolve().parent.parent


class CliStore:
    """The real store, reached through scripts/store.sh."""

    def __init__(self, spec: str | None = None) -> None:
        self.spec = spec

    def run(self, args: list[str]) -> subprocess.CompletedProcess:
        env = os.environ.copy()
        if self.spec:
            env["MOLT_STORE"] = self.spec
        return subprocess.run(
            ["bash", str(STORE_CLIENT), *args],
            text=True,
            capture_output=True,
            env=env,
            check=False,
        )

    def backend_label(self) -> str:
        result = self.run(["backend"])
        if result.returncode != 0:
            raise SystemExit(result.stderr.strip() or "store: cannot resolve the backend")
        return result.stdout.strip()

    def list(self) -> list[str]:
        result = self.run(["list"])
        if result.returncode != 0:
            raise SystemExit(result.stderr.strip() or "store: cannot list files")
        return [line.strip() for line in result.stdout.splitlines() if line.strip()]

    def read(self, name: str, rev: str | None = None) -> tuple[str | None, str | None]:
        args = ["read", name]
        if rev:
            args += ["--rev", rev]
        result = self.run(args)
        if result.returncode == 2:
            return None, "unsupported"
        if result.returncode != 0:
            return None, result.stderr.strip() or f"cannot read {name}"
        return result.stdout, None

    def revisions(self, limit: int = 200) -> tuple[list[dict], str | None]:
        result = self.run(["history", "--format", "tsv", "--limit", str(limit)])
        if result.returncode == 2:
            return [], "unsupported"
        if result.returncode != 0:
            return [], result.stderr.strip() or "cannot read history"
        revisions = []
        for line in result.stdout.splitlines():
            parts = line.split("\t", 2)
            if len(parts) != 3:
                continue
            rev, when, subject = parts
            parsed = parse_date(when)
            if parsed:
                revisions.append({"rev": rev, "date": parsed, "subject": subject})
        return revisions, None


class MemoryStore:
    """Adapter so a MemoryBackend can be evaluated in process."""

    def __init__(self, backend: object) -> None:
        self.backend = backend

    def backend_label(self) -> str:
        return self.backend.backend_label()

    def list(self) -> list[str]:
        return self.backend.list()

    def read(self, name: str, rev: str | None = None) -> tuple[str | None, str | None]:
        content = self.backend.read(name, rev)
        if content is None:
            return None, f"no such file: {name}"
        return content, None

    def revisions(self, limit: int = 200) -> tuple[list[dict], str | None]:
        return self.backend.history(limit=limit), None


@dataclass
class Rule:
    id: str
    status: str
    confidence: float
    text: str | None
    applies_to: list[str]
    evidence: list[dict]
    retired_reason: str | None = None

    def evidence_dates(self) -> list[date]:
        dates = []
        for item in self.evidence:
            parsed = parse_date(item.get("date") if isinstance(item, dict) else None)
            if parsed:
                dates.append(parsed)
        return dates

    def evidence_keys(self) -> set[tuple[str, str]]:
        keys = set()
        for item in self.evidence:
            if not isinstance(item, dict):
                continue
            keys.add((str(item.get("date", "")), str(item.get("note", ""))))
        return keys

    def latest_evidence(self) -> date | None:
        dates = self.evidence_dates()
        return max(dates) if dates else None

    def seed_only(self) -> bool:
        if not self.evidence:
            return False
        return all(
            isinstance(item, dict) and str(item.get("note", "")).startswith("seed:")
            for item in self.evidence
        )


@dataclass
class SkillSnapshot:
    skill: str
    file: str
    rules: dict[str, Rule] = field(default_factory=dict)
    updated: date | None = None
    error: str | None = None


def parse_date(value: object) -> date | None:
    if isinstance(value, date):
        return value
    if not isinstance(value, str) or not value:
        return None
    try:
        return date.fromisoformat(value[:10])
    except ValueError:
        return None


def load_skill(store: object, name: str, rev: str | None = None) -> SkillSnapshot:
    text, error = store.read(name, rev)
    snapshot = SkillSnapshot(skill=name.removeprefix("rules-").removesuffix(".yml"), file=name)
    if text is None:
        snapshot.error = error
        return snapshot
    try:
        document = yaml.safe_load(text) or {}
    except yaml.YAMLError as parse_error:
        snapshot.error = f"invalid YAML: {parse_error}"
        return snapshot
    snapshot.updated = parse_date(document.get("updated"))
    for raw in document.get("rules") or []:
        if not isinstance(raw, dict) or "id" not in raw:
            continue
        rule = Rule(
            id=str(raw.get("id")),
            status=str(raw.get("status", "probation")),
            confidence=float(raw.get("confidence", 0.0) or 0.0),
            text=raw.get("rule"),
            applies_to=[str(item) for item in raw.get("applies_to") or []],
            evidence=list(raw.get("evidence") or []),
            retired_reason=(raw.get("retired") or {}).get("reason")
            if isinstance(raw.get("retired"), dict)
            else None,
        )
        snapshot.rules[rule.id] = rule
    return snapshot


def load_topics(store: object, files: list[str]) -> tuple[list[dict], str | None, bool]:
    if "topics.yml" not in files:
        return [], None, False
    text, error = store.read("topics.yml")
    if text is None:
        return [], error, True
    try:
        document = yaml.safe_load(text) or {}
    except yaml.YAMLError as parse_error:
        return [], f"invalid YAML: {parse_error}", True
    return list(document.get("topics") or []), None, True


def evidence_delta(current: Rule, baseline: Rule | None) -> int:
    current_keys = current.evidence_keys()
    baseline_keys = baseline.evidence_keys() if baseline else set()
    return len(current_keys - baseline_keys)


def evaluate_skill(
    current: SkillSnapshot,
    baseline: SkillSnapshot | None,
    cutoff: date,
    stale_before: date,
    history_available: bool,
    truncated: bool,
) -> dict:
    rules = current.rules
    active = [rule for rule in rules.values() if rule.status == "active"]
    probation = [rule for rule in rules.values() if rule.status == "probation"]
    retired = [rule for rule in rules.values() if rule.status == "retired"]

    added = retired_now = refined = status_changed = evidence_added = 0
    confidence_delta = 0.0
    if baseline is not None:
        baseline_rules = baseline.rules
        added = len(set(rules) - set(baseline_rules))
        retired_now = len(
            [
                rule
                for rule in rules.values()
                if rule.status == "retired"
                and (rule.id not in baseline_rules or baseline_rules[rule.id].status != "retired")
            ]
        )
        for rule_id, rule in rules.items():
            previous = baseline_rules.get(rule_id)
            if previous is None:
                evidence_added += len(rule.evidence)
                continue
            evidence_added += evidence_delta(rule, previous)
            if previous.status == rule.status:
                confidence_delta += rule.confidence - previous.confidence
            if previous.status == rule.status and previous.text != rule.text:
                refined += 1
            if previous.status != rule.status:
                status_changed += 1

    recent_evidence = sum(
        1 for rule in rules.values() for when in rule.evidence_dates() if when >= cutoff
    )

    substantive = added + retired_now + refined + status_changed + evidence_added
    if not history_available:
        state, reason = "unknown", "the backend has no history"
    elif truncated:
        state, reason = "new", "the store is younger than the window; deltas are since its first revision"
    elif substantive == 0:
        state, reason = "stagnant", "no rule, status, text, confidence, or evidence change in the window"
    elif confidence_delta < -0.05 and retired_now > added and evidence_added == 0:
        state, reason = "decaying", "confidence fell and rules were retired without new evidence"
    else:
        state, reason = "evolving", "rules or evidence changed in the window"

    health: list[str] = []
    for rule in rules.values():
        if rule.status in {"active", "probation"} and not rule.evidence:
            health.append(f"{rule.id} has no evidence")
        if rule.status == "active" and rule.confidence < 0.3:
            health.append(f"{rule.id} is active at confidence {rule.confidence:.2f}")
        if rule.status == "active" and rule.seed_only() and not rule.evidence_dates():
            health.append(f"{rule.id} is a seed with no dated evidence")
        if rule.status == "retired" and not rule.retired_reason:
            health.append(f"{rule.id} is retired without a reason")
        latest = rule.latest_evidence()
        if rule.status in {"active", "probation"} and latest and latest < stale_before:
            health.append(f"{rule.id} was last confirmed {latest.isoformat()}")
    budget = sum(len(rule.text or "") for rule in active) // 4
    if budget > 2000:
        health.append(f"active block is about {budget} tokens, over the soft budget")

    return {
        "skill": current.skill,
        "file": current.file,
        "rules": len(rules),
        "active": len(active),
        "probation": len(probation),
        "retired": len(retired),
        "added": added,
        "newly_retired": retired_now,
        "refined": refined,
        "status_changes": status_changed,
        "evidence_added": evidence_added,
        "recent_evidence": recent_evidence,
        "confidence_delta": round(confidence_delta, 3),
        "latest_evidence": max(
            (rule.latest_evidence() for rule in rules.values() if rule.latest_evidence()),
            default=None,
        ),
        "state": state,
        "reason": reason,
        "health": health,
        "error": current.error,
    }


def evaluate_topics(entries: list[dict], files: list[str], today: date) -> list[dict]:
    rows = []
    present = set(files)
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        name = str(entry.get("file", ""))
        review_after = parse_date(entry.get("review_after"))
        row = {
            "slug": entry.get("slug"),
            "file": name,
            "confidence": entry.get("confidence"),
            "updated": str(entry.get("updated") or ""),
            "review_after": str(review_after) if review_after else None,
            "state": "ok",
        }
        if name and name not in present:
            row["state"] = "missing file"
        elif review_after and review_after < today:
            row["state"] = "overdue"
        rows.append(row)

    indexed = {str(entry.get("file", "")) for entry in entries if isinstance(entry, dict)}
    for name in files:
        if name.startswith("topic-") and name not in indexed:
            rows.append(
                {
                    "slug": name.removeprefix("topic-").removesuffix(".md"),
                    "file": name,
                    "confidence": None,
                    "updated": "",
                    "review_after": None,
                    "state": "not indexed",
                }
            )
    return rows


def verdict_for(skills: list[dict]) -> str:
    states = [entry["state"] for entry in skills if entry["state"] != "unseeded"]
    if not states:
        return "empty"
    if all(state == "new" for state in states):
        return "new"
    if all(state in {"evolving", "new"} for state in states) and "evolving" in states:
        return "evolving"
    if all(state == "stagnant" for state in states):
        return "stagnant"
    if all(state == "unknown" for state in states):
        return "unknown"
    return "mixed"


def evaluate(
    store: object,
    since: int,
    stale_days: int,
    skill: str | None,
    today: date,
    pack: Path = PACK,
) -> dict:
    cutoff = today - timedelta(days=since)
    stale_before = today - timedelta(days=stale_days)

    backend = store.backend_label()
    files = store.list()
    revisions, history_error = store.revisions()
    history_available = history_error is None

    baseline_rev = None
    truncated = False
    if history_available:
        older = [rev for rev in revisions if rev["date"] <= cutoff]
        if older:
            baseline_rev = older[0]["rev"]
        elif revisions:
            truncated = True
            baseline_rev = revisions[-1]["rev"]

    rule_files = sorted(name for name in files if name.startswith("rules-") and name.endswith(".yml"))
    if skill:
        rule_files = [name for name in rule_files if name == f"rules-{skill}.yml"]

    skills = []
    for name in rule_files:
        current = load_skill(store, name)
        if current.error:
            skills.append(
                {
                    "skill": current.skill,
                    "file": name,
                    "rules": 0,
                    "active": 0,
                    "probation": 0,
                    "retired": 0,
                    "added": 0,
                    "newly_retired": 0,
                    "refined": 0,
                    "status_changes": 0,
                    "evidence_added": 0,
                    "recent_evidence": 0,
                    "confidence_delta": 0.0,
                    "latest_evidence": None,
                    "state": "error",
                    "reason": current.error,
                    "health": [],
                    "error": current.error,
                }
            )
            continue
        baseline = None
        if baseline_rev:
            baseline = load_skill(store, name, baseline_rev)
            if baseline.error:
                baseline = SkillSnapshot(skill=current.skill, file=name, rules={})
        skills.append(
            evaluate_skill(current, baseline, cutoff, stale_before, history_available, truncated)
        )

    if not skill:
        for path in sorted((pack / "skills").glob("*/SKILL.md")):
            if path.parent.name == "_template":
                continue
            file = f"rules-{path.parent.name}.yml"
            if file not in rule_files:
                skills.append(
                    {
                        "skill": path.parent.name,
                        "file": file,
                        "state": "unseeded",
                        "reason": "no store file yet",
                        "health": [],
                    }
                )

    topics, topic_error, has_topics = load_topics(store, files)
    topic_rows = evaluate_topics(topics, files, today) if has_topics else []
    if topic_error and topic_error != "unsupported":
        topic_rows.append(
            {
                "slug": "topics.yml",
                "file": "topics.yml",
                "confidence": None,
                "updated": "",
                "review_after": None,
                "state": topic_error,
            }
        )

    return {
        "version": 1,
        "backend": backend,
        "window_days": since,
        "generated": today.isoformat(),
        "revisions": len(revisions),
        "history_error": history_error,
        "verdict": verdict_for(skills),
        "skills": [
            {
                **{key: value for key, value in entry.items() if key != "latest_evidence"},
                "latest_evidence": str(entry["latest_evidence"])
                if entry.get("latest_evidence")
                else None,
            }
            for entry in skills
        ],
        "topics": topic_rows,
    }


def print_report(payload: dict) -> None:
    print(
        f"store {payload['backend']} · window {payload['window_days']}d · "
        f"{payload['revisions']} revision(s)"
    )
    if payload["history_error"]:
        print(f"history: {payload['history_error']}; evolution is unknown")
    print("")

    print(
        f"{'skill':<16}{'rules':>6}{'active':>7}{'prob':>6}{'ret':>5}"
        f"{'+add':>6}{'ret':>5}{'evid':>6}{'conf':>8}  {'last':<12}{'state'}"
    )
    for entry in payload["skills"]:
        if entry["state"] == "unseeded":
            print(
                f"{entry['skill']:<16}{'-':>6}{'-':>7}{'-':>6}{'-':>5}{'-':>6}"
                f"{'-':>5}{'-':>6}{'-':>8}  {'':<12}unseeded"
            )
            continue
        last = entry["latest_evidence"] or "-"
        print(
            f"{entry['skill']:<16}{entry['rules']:>6}{entry['active']:>7}{entry['probation']:>6}"
            f"{entry['retired']:>5}{entry['added']:>6}{entry['newly_retired']:>5}"
            f"{entry['evidence_added']:>6}{entry['confidence_delta']:>+8.2f}  {last:<12}{entry['state']}"
        )

    if payload["topics"]:
        print("")
        print(f"{'topic':<20}{'confidence':>12}{'updated':>12}{'review after':>14}  state")
        for topic in payload["topics"]:
            print(
                f"{str(topic['slug']):<20}{str(topic['confidence']):>12}{topic['updated']:>12}"
                f"{str(topic['review_after']):>14}  {topic['state']}"
            )

    problems = []
    for entry in payload["skills"]:
        for flag in entry.get("health", []):
            problems.append(f"{entry['skill']} {flag}")
    for topic in payload["topics"]:
        if topic["state"] != "ok":
            problems.append(f"topic {topic['slug']} {topic['state']}")
    if problems:
        print("")
        print("health:")
        for problem in problems:
            print(f"  - {problem}")

    print("")
    print(f"verdict: {payload['verdict']}")
    stuck = [
        entry["skill"] for entry in payload["skills"] if entry["state"] in {"stagnant", "decaying"}
    ]
    if stuck:
        print(f"stuck: {', '.join(stuck)}")
        print("next: review one stuck skill and write one evidence-backed change.")


def strict_failure(payload: dict) -> bool:
    failed_states = {"stagnant", "decaying", "error"}
    if any(entry["state"] in failed_states for entry in payload["skills"]):
        return True
    if any(entry.get("health") for entry in payload["skills"]):
        return True
    return any(topic["state"] != "ok" for topic in payload["topics"])


def main() -> int:
    parser = argparse.ArgumentParser(description="Score molt store evolution and rule health.")
    parser.add_argument("--since", type=int, default=30, help="window in days (default 30)")
    parser.add_argument(
        "--stale-days",
        type=int,
        default=90,
        help="a rule with no evidence newer than this is stale (default 90)",
    )
    parser.add_argument("--skill", help="only evaluate one skill")
    parser.add_argument("--json", action="store_true", help="print machine-readable JSON")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="exit 1 when a skill is stagnant or decaying, or health fails",
    )
    parser.add_argument("--store", help="backend specification, overriding the STORE: line")
    args = parser.parse_args()

    payload = evaluate(
        CliStore(args.store),
        since=args.since,
        stale_days=args.stale_days,
        skill=args.skill,
        today=date.today(),
    )

    if args.json:
        print(json.dumps(payload, indent=2, default=str))
    else:
        print_report(payload)

    return 1 if args.strict and strict_failure(payload) else 0


if __name__ == "__main__":
    raise SystemExit(main())
