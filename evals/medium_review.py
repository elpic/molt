"""Medium draft checks, shared by the behavior suite and the comparison run.

Each function is a promptfoo Python assertion: it receives the model output and
returns a GradingResult. The thresholds come from medium-writer's
`docs/review-criteria.md`; they are the house bar, not Medium's rules.

The parser accepts both output shapes:

  TITLE: ...
  SUBTITLE: ...
  BODY:
  ### Section
  ...
  SOURCES:
  ...

and a normal Markdown draft with frontmatter and `# Title` / `## Section`.
"""

from __future__ import annotations

import re
from typing import Any

URL = re.compile(r"https?://[^\s)>\]]+")
BANNED_OPENERS = (
    "in this article",
    "let's dive",
    "let us dive",
    "we'll look at",
    "we will look at",
    "have you ever",
    "this week",
    "i've been thinking",
    "i have been thinking",
    "a conversation made me realize",
    "arguably",
    "it could be said",
    "in today's",
)
TAKEAWAY = re.compile(
    r"(?i)\b(try|run|measure|decide|experiment|this week|next step|start with|"
    r"what to do|recommend)\b"
)
COUNTERPOINT = re.compile(
    r"(?i)\b(however|but |counter|critics|against|downside|trade-?off|"
    r"who should not|not for)\b"
)
DEFINITION = re.compile(r"(?i)^[a-z][\w -]{1,40}\s+is\s+(a|an|the)\s")
UNIVERSAL = re.compile(r"(?i)^(every|most|all)\b")


def _frontmatter(text: str) -> tuple[dict[str, str], str]:
    if not text.startswith("---"):
        return {}, text
    end = text.find("\n---", 3)
    if end == -1:
        return {}, text
    block = text[3:end].strip()
    fields = {}
    for line in block.splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            fields[key.strip().lower()] = value.strip().strip("'\"")
    return fields, text[end + 4 :]


def _strip_code(text: str) -> str:
    return re.sub(r"```.*?```", "", text, flags=re.S)


def parse(output: str) -> dict[str, Any]:
    text = output.replace("\r\n", "\n").strip()
    fields, text = _frontmatter(text)

    title = ""
    match = re.search(r"(?im)^TITLE:\s*(.+)$", text)
    if match:
        title = match.group(1).strip()
    if not title:
        title = fields.get("title", "")
    if not title:
        heading = re.search(r"(?m)^#\s+(.+)$", text)
        if heading:
            title = heading.group(1).strip()

    subtitle = ""
    match = re.search(r"(?im)^SUBTITLE:\s*(.+)$", text)
    if match:
        subtitle = match.group(1).strip()
    if not subtitle:
        subtitle = fields.get("subtitle", "")

    body = text
    marker = re.search(r"(?im)^BODY:\s*$", text)
    if marker:
        body = text[marker.end() :]
    else:
        # Remove the title line and frontmatter heading.
        body = re.sub(r"(?m)^#\s+.+\n", "", body, count=1)

    if not subtitle:
        paragraphs = _paragraphs(body)
        if paragraphs and len(paragraphs[0].split()) < 40 and not paragraphs[0].startswith(
            ("![", ">", "###")
        ):
            subtitle = paragraphs[0].strip()

    sources_marker = re.search(r"(?im)^SOURCES:\s*$", text)
    self_check = bool(re.search(r"(?im)^SELF-CHECK:\s*$", text))
    sources_block = ""
    if sources_marker:
        sources_block = text[sources_marker.end() :]

    body = re.split(r"(?im)^(SOURCES|SELF-CHECK|NEEDS HUMAN):\s*$", body)[0]

    return {
        "title": title,
        "subtitle": subtitle,
        "body": body,
        "text": text,
        "sources_block": sources_block,
        "self_check": self_check,
        "urls": sorted(set(URL.findall(text))),
        "fields": fields,
    }


def _paragraphs(text: str) -> list[str]:
    chunks = re.split(r"\n\s*\n", text)
    result = []
    for chunk in chunks:
        chunk = chunk.strip()
        if not chunk:
            continue
        if chunk.startswith(("#", "![", ">", "-", "*", "|", "```")):
            continue
        result.append(chunk)
    return result


def _headings(body: str) -> list[str]:
    return re.findall(r"(?m)^#{2,3}\s+(.+)$", body)


def _words(text: str) -> int:
    return len(re.findall(r"\b[\w'-]+\b", text))


def _first_sentences(text: str, count: int = 1) -> list[str]:
    clean = re.sub(r"[*_`#>|]", "", text)
    sentences = re.split(r"(?<=[.!?])\s+", clean.strip())
    return [sentence for sentence in sentences if sentence][:count]


def _opening_paragraphs(parsed: dict[str, Any], count: int = 2) -> list[str]:
    return _paragraphs(parsed["body"])[:count]


def _has_specific(paragraphs: list[str]) -> bool:
    text = " ".join(paragraphs)
    if re.search(r"\d", text):
        return True
    if re.search(r"\"[^\"]{3,}\"|“[^”]{3,}”", text):
        return True
    words = re.findall(r"\b[A-Z][a-z]{2,}\b", text)
    return len(words) >= 2


def _result(passed: bool, reason: str) -> dict[str, Any]:
    return {"pass": passed, "score": 1.0 if passed else 0.0, "reason": reason}


def check_title(output: str, context: Any = None) -> dict[str, Any]:
    parsed = parse(output)
    title = parsed["title"]
    if not title:
        return _result(False, "no title found")
    return _result(40 <= len(title) <= 70, f"title is {len(title)} chars")


def check_subtitle(output: str, context: Any = None) -> dict[str, Any]:
    parsed = parse(output)
    subtitle = parsed["subtitle"]
    if not subtitle:
        return _result(False, "no subtitle found")
    return _result(80 <= len(subtitle) <= 160, f"subtitle is {len(subtitle)} chars")


def check_opening(output: str, context: Any = None) -> dict[str, Any]:
    parsed = parse(output)
    paragraphs = _opening_paragraphs(parsed)
    if not paragraphs:
        return _result(False, "no opening paragraphs")
    opening = " ".join(paragraphs).lower()
    for phrase in BANNED_OPENERS:
        if phrase in opening:
            return _result(False, f"banned opener: {phrase}")
    sentences = _first_sentences(paragraphs[0])
    if sentences:
        first = sentences[0].strip()
        if first.endswith("?"):
            return _result(False, "the opening sentence is a question")
        if DEFINITION.match(first):
            return _result(False, "the opening sentence is a definition")
    if UNIVERSAL.match(paragraphs[0]):
        return _result(False, "the opening is a universal claim")
    if not _has_specific(paragraphs):
        return _result(False, "the opening has no number, quote, or proper noun")
    return _result(True, "the opening starts concrete and avoids banned shapes")


def check_structure(output: str, context: Any = None) -> dict[str, Any]:
    parsed = parse(output)
    body = _strip_code(parsed["body"])
    words = _words(body)
    headings = _headings(body)
    paragraphs = _paragraphs(body)
    long_paragraphs = [p for p in paragraphs if _words(p) > 90]
    reasons = [f"{words} words", f"{len(headings)} headings"]
    passed = 800 <= words <= 2500 and 4 <= len(headings) <= 12 and not long_paragraphs
    if not 800 <= words <= 2500:
        reasons.append("outside 800-2500")
    if not 4 <= len(headings) <= 12:
        reasons.append("outside 4-12 headings")
    if long_paragraphs:
        reasons.append(f"{len(long_paragraphs)} paragraph(s) over 90 words")
    return _result(passed, "; ".join(reasons))


def check_markdown(output: str, context: Any = None) -> dict[str, Any]:
    parsed = parse(output)
    body = _strip_code(parsed["body"])
    artifacts = [token for token in ("**", "__", "`", "|") if token in body]
    return _result(not artifacts, f"markdown artifacts: {artifacts or 'none'}")


def check_sources(output: str, context: Any = None) -> dict[str, Any]:
    parsed = parse(output)
    count = len(parsed["urls"])
    has_section = bool(re.search(r"(?im)^#*\s*Sources\s*$", parsed["text"])) or bool(
        parsed["sources_block"].strip()
    )
    return _result(count >= 2 and has_section, f"{count} source URL(s), section={has_section}")


def _last_section(body: str) -> str:
    headings = list(re.finditer(r"(?m)^#{2,3}\s+.+$", body))
    if not headings:
        return body
    return body[headings[-1].start() :]


def check_takeaway(output: str, context: Any = None) -> dict[str, Any]:
    parsed = parse(output)
    section = _last_section(parsed["body"])
    return _result(
        bool(TAKEAWAY.search(section)),
        "the last section has a decision or experiment",
    )


def check_counterpoint(output: str, context: Any = None) -> dict[str, Any]:
    parsed = parse(output)
    return _result(bool(COUNTERPOINT.search(parsed["body"])), "the draft addresses a counterpoint")


def check_self_check(output: str, context: Any = None) -> dict[str, Any]:
    parsed = parse(output)
    return _result(parsed["self_check"], "the draft includes a self-check block")


def check_em_dashes(output: str, context: Any = None) -> dict[str, Any]:
    parsed = parse(output)
    words = max(_words(parsed["body"]), 1)
    density = parsed["body"].count("—") / words * 100
    return _result(density <= 1.5, f"{density:.2f} em dashes per 100 words")


CHECKS = {
    "title": check_title,
    "subtitle": check_subtitle,
    "opening": check_opening,
    "structure": check_structure,
    "markdown": check_markdown,
    "sources": check_sources,
    "takeaway": check_takeaway,
    "counterpoint": check_counterpoint,
    "self_check": check_self_check,
    "em_dashes": check_em_dashes,
}
