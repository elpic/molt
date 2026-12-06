#!/usr/bin/env python3
"""Daily findability report for elpic.github.io/molt.

Uses DataForSEO's Live Google Organic endpoint for a short keyword list.
Standard library only. Reads credentials from DATAFORSEO_LOGIN and
DATAFORSEO_PASSWORD.
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

API_URL = "https://api.dataforseo.com/v3/serp/google/organic/live/advanced"
TARGET_HOST = "elpic.github.io"
TARGET_PATH = "/molt"
DEFAULT_TARGET = "https://elpic.github.io/molt/"


def read_keywords(path: Path, limit: int) -> list[str]:
    if not path.exists():
        raise SystemExit(f"keyword file not found: {path}")
    words: list[str] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line not in words:
            words.append(line)
    return words[:limit]


def auth_header() -> str:
    login = os.environ.get("DATAFORSEO_LOGIN")
    password = os.environ.get("DATAFORSEO_PASSWORD")
    if not login or not password:
        raise SystemExit("DATAFORSEO_LOGIN and DATAFORSEO_PASSWORD are required")
    token = base64.b64encode(f"{login}:{password}".encode()).decode()
    return f"Basic {token}"


class ApiError(RuntimeError):
    pass


def _post_task(task: dict) -> dict:
    payload = json.dumps([task]).encode("utf-8")
    request = urllib.request.Request(API_URL, data=payload, method="POST")
    request.add_header("Authorization", auth_header())
    request.add_header("Content-Type", "application/json")
    request.add_header("Accept", "application/json")
    request.add_header("User-Agent", "molt-findability/1.0")

    data: dict | None = None
    last_error = ""
    for attempt in range(3):
        try:
            with urllib.request.urlopen(request, timeout=90) as response:
                data = json.load(response)
            break
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", "replace")[:300]
            last_error = f"HTTP {exc.code}: {body}"
            if exc.code in (403, 429, 500, 502, 503, 504) and attempt < 2:
                time.sleep(2 * (attempt + 1))
                continue
            raise ApiError(last_error) from exc
        except urllib.error.URLError as exc:
            last_error = f"network error: {exc.reason}"
            if attempt < 2:
                time.sleep(2 * (attempt + 1))
                continue
            raise ApiError(last_error) from exc

    if data is None:
        raise ApiError(last_error or "empty response")
    if data.get("status_code") != 20000:
        raise ApiError(
            f"API {data.get('status_code')}: {data.get('status_message')}"
        )
    return data


def fetch_serps(
    keywords: list[str],
    *,
    depth: int,
    location_code: int,
    language_code: str,
) -> tuple[list[dict], float]:
    # The Live endpoint accepts one task per request.
    results: list[dict] = []
    cost = 0.0

    for index, keyword in enumerate(keywords):
        if index:
            # Live mode is limited to roughly 12 requests per minute.
            time.sleep(6)
        task = {
            "keyword": keyword,
            "location_code": location_code,
            "language_code": language_code,
            "depth": depth,
            "device": "desktop",
            "os": "windows",
        }
        try:
            data = _post_task(task)
        except ApiError as exc:
            results.append({"keyword": keyword, "error": str(exc), "items": []})
            continue

        task_data = (data.get("tasks") or [{}])[0]
        cost += float(task_data.get("cost") or 0)
        if task_data.get("status_code") != 20000:
            results.append(
                {
                    "keyword": keyword,
                    "error": task_data.get("status_message", "task failed"),
                    "items": [],
                }
            )
            continue
        result = (task_data.get("result") or [{}])[0]
        results.append(
            {
                "keyword": result.get("keyword", keyword),
                "error": None,
                "items": [
                    item
                    for item in result.get("items") or []
                    if item.get("type") == "organic"
                ],
            }
        )
    return results, cost


def real_site(item: dict) -> str:
    breadcrumb = (item.get("breadcrumb") or "").strip()
    if "›" in breadcrumb:
        site = breadcrumb.split("›")[0].strip()
    else:
        site = (item.get("domain") or "").strip()
    if site.startswith(("http://", "https://")):
        site = urllib.parse.urlparse(site).netloc
    return site


def display_site(item: dict) -> str:
    site = real_site(item)
    name = (item.get("website_name") or "").strip()
    if site and name and name.lower() not in site.lower():
        return f"{site} ({name})"
    return site or name or "unknown"


def is_target(item: dict) -> bool:
    haystack = " ".join(
        str(item.get(field) or "")
        for field in ("breadcrumb", "website_name", "url", "domain")
    ).lower()
    return TARGET_HOST in haystack or (TARGET_PATH in haystack and "molt" in haystack)


def position_of(items: list[dict]) -> int | None:
    ranks = [int(item.get("rank_group")) for item in items if is_target(item) and item.get("rank_group")]
    return min(ranks) if ranks else None


def suggestion(keyword: str, position: int | None, top: dict | None) -> str:
    top_note = ""
    if top:
        top_note = f' Current top result: {display_site(top)} with "{top.get("title", "")[:90]}".'
    if position is None:
        return f"**{keyword}**: not in the top results. Create a dedicated page targeting it.{top_note}"
    if position <= 3:
        return f"**{keyword}**: ranks #{position}. Defend it: refresh the title and opening paragraph, and add internal links."
    if position <= 10:
        return f"**{keyword}**: ranks #{position}. Improve it: add a section that answers the query and match the depth of the top result."
    return f"**{keyword}**: ranks #{position}. Push it: expand the page and add internal links from related docs."


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def build_brief(keyword: str, items: list[dict], target: str) -> str:
    slug = slugify(keyword)
    sources = "\n".join(
        f"* {display_site(item)}: {item.get('title', '')}" for item in items[:3]
    ) or "* none"
    return f"""## Build this next

Query: {keyword}
Suggested URL: /{slug}/
Target: {target}

### Lovable prompt

```text
Add a new page to the molt site at /{slug}/.

Goal: rank for "{keyword}" and answer the intent behind it.

Keep the existing design system exactly: near-black background, off-white text, Inter, 72px/600 hero with -1.8px tracking, JetBrains Mono for code, thin borders, green/cyan glow, breadcrumb "elpic / molt".

Requirements:
* Write a title tag and meta description for "{keyword}".
* Use an H1 that matches the query.
* Answer the query in the first 100 words.
* Add 3 to 5 sections with concrete examples.
* Link to https://elpic.github.io/molt/ and the protocol docs.
* Cite the sources below. Do not invent statistics.
* No em dashes.

Current top results:
{sources}
```"""


def build_report(
    results: list[dict],
    *,
    cost: float,
    target: str,
    depth: int,
) -> tuple[str, dict, str]:
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    lines = [
        f"# Findability report: {today}",
        "",
        f"Target: {target}",
        f"Depth: top {depth}",
        f"Keywords: {len(results)}",
        f"Cost: ${cost:.4f}",
        "",
        "| Keyword | Position | Top result |",
        "|---|---|---|",
    ]
    snapshot: dict[str, dict] = {}
    suggestions: list[str] = []

    for result in results:
        keyword = result["keyword"]
        items = result["items"]
        error = result.get("error")
        position = position_of(items)
        top = items[0] if items else None
        top_cell = "n/a"
        shown = "not in top"
        if error:
            shown = "error"
            top_cell = str(error)[:110].replace("|", " ")
        elif top:
            title = (top.get("title") or "").replace("|", " ")[:110]
            top_cell = f"{display_site(top)}: {title}"
        if position is not None:
            shown = f"#{position}"
        lines.append(f"| {keyword} | {shown} | {top_cell} |")
        snapshot[keyword] = {
            "position": position,
            "error": error,
            "top": (
                {
                    "rank": top.get("rank_group"),
                    "site": real_site(top),
                    "title": top.get("title"),
                }
                if top
                else None
            ),
        }
        if error:
            suggestions.append(
                f"**{keyword}**: the SERP request failed ({str(error)[:80]}). It will retry on the next run."
            )
        else:
            suggestions.append(suggestion(keyword, position, top))

    lines.extend(["", "## Suggestions", ""])
    lines.extend(f"- {text}" for text in suggestions)

    gap_keyword = next(
        (key for key, value in snapshot.items() if value["position"] is None and not value.get("error")),
        None,
    )
    brief = ""
    if gap_keyword:
        gap_items = next(
            (result["items"] for result in results if result["keyword"] == gap_keyword), []
        )
        brief = build_brief(gap_keyword, gap_items, target)
        lines.extend(["", brief])
    lines.append("")
    report = "\n".join(lines)
    latest = {
        "date": today,
        "target": target,
        "depth": depth,
        "cost": round(cost, 6),
        "keywords": snapshot,
    }
    return report, latest, brief


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--keywords-file", type=Path, default=Path("findability/keywords.txt"))
    parser.add_argument("--out-dir", type=Path, default=Path("findability/reports"))
    parser.add_argument("--latest", type=Path, default=Path("findability/latest.json"))
    parser.add_argument("--issue-out", type=Path, default=Path("findability/issue.md"))
    parser.add_argument("--brief-out", type=Path, default=Path("findability/brief.md"))
    parser.add_argument("--depth", type=int, default=20)
    parser.add_argument("--max-keywords", type=int, default=20)
    parser.add_argument("--location-code", type=int, default=2840)
    parser.add_argument("--language-code", default="en")
    parser.add_argument("--target", default=DEFAULT_TARGET)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    keywords = read_keywords(args.keywords_file, args.max_keywords)
    if not keywords:
        raise SystemExit("no keywords to check")
    estimated = len(keywords) * (max(args.depth, 10) / 10) * 0.002

    if args.dry_run:
        print(f"Target: {args.target}")
        print(f"Keywords: {len(keywords)}")
        print(f"Depth: {args.depth}")
        print(f"Estimated cost: ${estimated:.4f}")
        for keyword in keywords:
            print(f"  {keyword}")
        return 0

    results, cost = fetch_serps(
        keywords,
        depth=args.depth,
        location_code=args.location_code,
        language_code=args.language_code,
    )
    report, latest, brief = build_report(
        results,
        cost=cost,
        target=args.target,
        depth=args.depth,
    )

    args.out_dir.mkdir(parents=True, exist_ok=True)
    stamp = latest["date"]
    (args.out_dir / f"{stamp}.md").write_text(report, encoding="utf-8")
    args.issue_out.write_text(report, encoding="utf-8")
    if brief:
        args.brief_out.write_text(brief, encoding="utf-8")
    args.latest.write_text(json.dumps(latest, indent=2) + "\n", encoding="utf-8")
    print(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
