#!/usr/bin/env python3
"""Draft one findability page with OpenCode and prepare a PR.

Reads the brief produced by findability_report.py, asks an OpenCode Zen model
for an HTML body, fills the docs template, updates the guides index and the
sitemap, and writes findability/pr.json for the workflow to open a PR.

Standard library only.
"""

from __future__ import annotations

import argparse
import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

API_URL = "https://opencode.ai/zen/v1/chat/completions"
ALLOWED_TAGS = {
    "a", "p", "h2", "h3", "h4", "ul", "ol", "li", "strong", "em", "code", "pre",
    "blockquote", "table", "thead", "tbody", "tr", "th", "td", "br", "hr",
}


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def read_gap(latest: Path) -> tuple[str, dict]:
    data = json.loads(latest.read_text(encoding="utf-8"))
    for keyword, value in (data.get("keywords") or {}).items():
        if value.get("position") is None and not value.get("error"):
            slug = slugify(keyword)
            if not (Path(slug) / "index.html").exists():
                return keyword, value
    raise SystemExit("no gap without an existing page")


def build_prompt(keyword: str, brief: str, top: dict | None) -> str:
    source = ""
    if top:
        source = f'\nCurrent top result: {top.get("site", "")}: {top.get("title", "")}\n'
    return f"""You are writing one documentation page for molt, an open-source pack of self-evolving agent skills.

Target query: {keyword}
{source}
Use this brief, including its sources:
---
{brief}
---

Write a useful, original page. Do not copy the sources. Answer the query in the first 100 words, then go deeper.

Return only JSON with these keys:
- "title": 45 to 60 characters, includes the query
- "description": 140 to 160 characters
- "h1": one headline that matches the query
- "body_html": 700 to 900 words of HTML, starting with <p>

Body rules:
- Allowed tags: p, h2, h3, h4, ul, ol, li, a, strong, em, code, pre, blockquote, table, thead, tbody, tr, th, td, br, hr.
- Do not include an h1. The template provides it.
- Do not include script, style, iframe, images, or event handlers.
- Cite the sources from the brief with links.
- Link to https://elpic.github.io/molt/ and https://github.com/elpic/molt/tree/main/protocol.
- Direct, technical voice. No hype. No em dashes. No invented statistics.
"""


def _request(prompt: str, model: str) -> dict:
    key = os.environ.get("OPENCODE_API_KEY")
    if not key:
        raise SystemExit("OPENCODE_API_KEY is required")
    payload = json.dumps(
        {
            "model": model,
            "messages": [
                {
                    "role": "system",
                    "content": "You are a precise technical writer. Output JSON only.",
                },
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.4,
            "max_tokens": 6000,
        }
    ).encode("utf-8")
    request = urllib.request.Request(API_URL, data=payload, method="POST")
    request.add_header("Authorization", f"Bearer {key}")
    request.add_header("Content-Type", "application/json")
    request.add_header("User-Agent", "molt-findability-act/1.0")

    last = ""
    for attempt in range(3):
        try:
            with urllib.request.urlopen(request, timeout=180) as response:
                return json.load(response)
        except urllib.error.HTTPError as exc:
            last = f"HTTP {exc.code}: {exc.read().decode('utf-8', 'replace')[:300]}"
            if exc.code in (429, 500, 502, 503, 504) and attempt < 2:
                time.sleep(5 * (attempt + 1))
                continue
            raise
        except urllib.error.URLError as exc:
            last = f"network error: {exc.reason}"
            if attempt < 2:
                time.sleep(5 * (attempt + 1))
                continue
            raise
    raise RuntimeError(last or "request failed")


def parse_json(content: str) -> dict:
    text = content.strip()
    if text.startswith("```"):
        text = re.sub(r"^```[a-zA-Z]*\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end > start:
            return json.loads(text[start : end + 1])
        raise


def call_model(prompt: str, models: list[str]) -> tuple[dict, str]:
    errors: list[str] = []
    for model in models:
        for attempt in range(2):
            try:
                data = _request(prompt, model)
            except urllib.error.HTTPError as exc:
                errors.append(f"{model}: HTTP {exc.code}")
                if exc.code in (401, 403):
                    raise SystemExit("OpenCode authentication failed")
                break
            except Exception as exc:
                errors.append(f"{model}: {exc}")
                break

            try:
                choice = data["choices"][0]
                content = ((choice.get("message") or {}).get("content") or "").strip()
            except (KeyError, IndexError, TypeError):
                errors.append(f"{model}: malformed response")
                break
            if not content:
                errors.append(f"{model}: empty content ({choice.get('finish_reason')})")
                break
            try:
                return parse_json(content), model
            except json.JSONDecodeError:
                errors.append(f"{model}: returned non-JSON")
                continue
    raise SystemExit("all models failed: " + "; ".join(errors))


def validate(page: dict) -> None:
    for key in ("title", "description", "h1", "body_html"):
        if not isinstance(page.get(key), str) or not page[key].strip():
            raise SystemExit(f"missing or empty {key}")
    title = page["title"].strip()
    description = page["description"].strip()
    body = page["body_html"].strip()
    if not 20 <= len(title) <= 70:
        raise SystemExit(f"title length {len(title)} is outside 20-70")
    if not 80 <= len(description) <= 180:
        raise SystemExit(f"description length {len(description)} is outside 80-180")
    if not 1500 <= len(body) <= 30000:
        raise SystemExit(f"body length {len(body)} is outside 1500-30000")
    if "<p" not in body.lower():
        raise SystemExit("body must start with HTML paragraphs")
    if re.search(r"<\s*h1\b", body, re.I):
        raise SystemExit("body contains an h1")
    if re.search(r"<\s*(script|style|iframe|img|object|embed)\b", body, re.I):
        raise SystemExit("body contains a forbidden tag")
    if re.search(r"\bon[a-z]+\s*=", body, re.I):
        raise SystemExit("body contains an event handler")
    if "javascript:" in body.lower():
        raise SystemExit("body contains a javascript URL")
    tags = {match.group(1).lower() for match in re.finditer(r"</?([a-zA-Z0-9]+)", body)}
    unknown = tags - ALLOWED_TAGS
    if unknown:
        raise SystemExit(f"body uses unsupported tags: {sorted(unknown)}")
    page["title"] = title
    page["description"] = description
    page["h1"] = page["h1"].strip()
    page["body_html"] = body


def render_page(template: str, page: dict, slug: str, keyword: str, date: str) -> str:
    result = template.replace("{{TITLE}}", html.escape(page["title"]))
    result = result.replace("{{DESCRIPTION}}", html.escape(page["description"]))
    result = result.replace("{{H1}}", html.escape(page["h1"]))
    result = result.replace("{{SLUG}}", slug)
    result = result.replace("{{DATE}}", date)
    result = result.replace("{{KEYWORD}}", html.escape(keyword))
    result = result.replace("{{BODY}}", page["body_html"])
    return result


def render_index(template: str, pages: list[dict]) -> str:
    items = []
    for item in pages:
        items.append(
            f'<li><a href="/molt/{item["slug"]}/">{html.escape(item["title"])}</a>'
            f'<p>{html.escape(item["description"])}</p></li>'
        )
    return template.replace("{{ITEMS}}", "\n  ".join(items))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--latest", type=Path, default=Path("findability/latest.json"))
    parser.add_argument("--brief", type=Path, default=Path("findability/brief.md"))
    parser.add_argument("--template", type=Path, default=Path("findability/docs-template.html"))
    parser.add_argument("--index-template", type=Path, default=Path("findability/docs-index-template.html"))
    parser.add_argument("--sitemap", type=Path, default=Path("sitemap.xml"))
    parser.add_argument("--home", type=Path, default=Path("index.html"))
    parser.add_argument("--pr-out", type=Path, default=Path("findability/pr.json"))
    parser.add_argument("--body-out", type=Path, default=Path("findability/pr-body.md"))
    parser.add_argument("--model", default=None)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--response-file", type=Path, default=None, help="Use a saved model response (testing).")
    args = parser.parse_args()

    keyword, snapshot = read_gap(args.latest)
    slug = slugify(keyword)
    page_path = Path(slug) / "index.html"
    if page_path.exists():
        print(f"page already exists: {page_path}")
        return 0

    brief = args.brief.read_text(encoding="utf-8")
    prompt = build_prompt(keyword, brief, snapshot.get("top"))
    if args.dry_run:
        print(f"keyword: {keyword}")
        print(f"slug: {slug}")
        print(f"models: {args.model or os.environ.get('OPENCODE_MODELS', 'default list')}")
        print("--- prompt ---")
        print(prompt)
        return 0

    if args.response_file:
        page = json.loads(args.response_file.read_text(encoding="utf-8"))
    else:
        models = (
            [args.model]
            if args.model
            else os.environ.get(
                "OPENCODE_MODELS",
                "minimax-m2.5,minimax-m2.7,deepseek-v4-flash,glm-5.1,deepseek-v4-pro",
            ).split(",")
        )
        page, used = call_model(prompt, [item.strip() for item in models if item.strip()])
        print(f"model used: {used}")
    validate(page)

    date = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    template = args.template.read_text(encoding="utf-8")
    page_path.parent.mkdir(parents=True, exist_ok=True)
    page_path.write_text(render_page(template, page, slug, keyword, date), encoding="utf-8")

    docs = Path("docs")
    docs.mkdir(exist_ok=True)
    pages_path = docs / "pages.json"
    pages = json.loads(pages_path.read_text(encoding="utf-8")) if pages_path.exists() else []
    pages = [item for item in pages if item.get("slug") != slug]
    pages.append(
        {
            "slug": slug,
            "title": page["title"],
            "description": page["description"],
            "date": date,
            "keyword": keyword,
        }
    )
    pages.sort(key=lambda item: (item.get("date", ""), item.get("title", "")), reverse=True)
    pages_path.write_text(json.dumps(pages, indent=2) + "\n", encoding="utf-8")
    index_template = args.index_template.read_text(encoding="utf-8")
    (docs / "index.html").write_text(render_index(index_template, pages), encoding="utf-8")

    url = f"https://elpic.github.io/molt/{slug}/"
    sitemap = args.sitemap.read_text(encoding="utf-8")
    if url not in sitemap:
        entry = (
            "  <url>\n"
            f"    <loc>{url}</loc>\n"
            f"    <lastmod>{date}</lastmod>\n"
            "    <changefreq>monthly</changefreq>\n"
            "    <priority>0.8</priority>\n"
            "  </url>\n"
        )
        sitemap = sitemap.replace("</urlset>", entry + "</urlset>")
        args.sitemap.write_text(sitemap, encoding="utf-8")

    home = args.home.read_text(encoding="utf-8")
    home = home.replace(
        'href="https://github.com/elpic/molt/blob/main/install.md"',
        'href="/molt/docs/"',
    )
    args.home.write_text(home, encoding="utf-8")

    branch = f"findability/{slug}-{date}"
    pr = {
        "slug": slug,
        "branch": branch,
        "title": page["title"],
        "description": page["description"],
        "keyword": keyword,
        "url": url,
    }
    args.pr_out.write_text(json.dumps(pr, indent=2) + "\n", encoding="utf-8")

    sources = ""
    if snapshot.get("top"):
        sources = f'- {snapshot["top"].get("site", "")}: {snapshot["top"].get("title", "")}\n'
    body = (
        f"## What\n\nAdds `/{slug}/` targeting **{keyword}**.\n\n"
        f"{page['description']}\n\n"
        "## Review\n\n"
        "- Check the claims and examples.\n"
        "- Confirm the internal links and sources.\n"
        "- Merge only if the page is better than what is already there.\n\n"
        "## Sources\n\n"
        f"{sources or '- see `findability/brief.md`'}\n"
        "Generated by OpenCode from the findability brief.\n"
    )
    args.body_out.write_text(body, encoding="utf-8")

    print(f"created {page_path}")
    print(f"branch {branch}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
