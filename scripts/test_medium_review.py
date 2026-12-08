#!/usr/bin/env python3
"""Test the Medium draft checks used by the behavior suite and comparison."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "evals"))

import medium_review as review  # noqa: E402


def check(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


GOOD_TITLE = "Why a Retry Without an Idempotency Key Charges Twice"
GOOD_SUBTITLE = (
    "A payment retry is safe only when the server can recognize the same request. "
    "Here is the failure, the fix, and the test that proves it."
)
SECTION = (
    "The first attempt reached the processor and the response was lost. The client "
    "retried because a timeout is indistinguishable from a failure. The server created "
    "a second charge because nothing in the request said this was the same operation. "
    "That is the whole bug: a retry is a new request unless the payload carries an "
    "identity. Add a key, store the result with the key, and return the stored result "
    "on every repeat. The client keeps the same key across retries; a new operation "
    "gets a new key."
)


def body(words_target: int = 1000) -> str:
    sections = []
    per_section = 160
    for index in range(5):
        text = f"### Section {index + 1}\n\n"
        block = ""
        while len(block.split()) < per_section:
            block += SECTION + " "
        words = block.split()
        paragraphs = []
        for start in range(0, len(words), 70):
            paragraphs.append(" ".join(words[start : start + 70]))
        text += "\n\n".join(paragraphs) + "\n"
        sections.append(text)
    result = "\n".join(sections)
    return result


def good_draft() -> str:
    return (
        f"TITLE: {GOOD_TITLE}\n"
        f"SUBTITLE: {GOOD_SUBTITLE}\n"
        "TAGS: payments, reliability, backend\n"
        "BODY:\n"
        "A 2024 incident at Stripe-scale cost eleven duplicate charges in four minutes. "
        "The retry looked correct in every dashboard.\n\n"
        + body()
        + "\nHowever, a key alone is not a lock; it only works when the result is stored.\n\n"
        "Try it this week: send the same key twice and assert one charge.\n"
        + "\nSOURCES:\n"
        "- https://example.com/idempotency\n"
        "- https://example.com/retry-guide\n"
        "\nSELF-CHECK:\n"
        "| check | result |\n"
        "| title | pass |\n"
        "\nNEEDS HUMAN: tags and canonical URL\n"
    )


def bad_draft() -> str:
    return (
        "TITLE: Retries\n"
        "SUBTITLE: Short.\n"
        "BODY:\n"
        "In this article, we will look at retries. They are important. "
        "Retries are a thing that every team does.\n\n"
        "## One section\n\n"
        "Some **bold** text and a table | here.\n\n"
        "In conclusion, retries are good.\n"
    )


def main() -> int:
    good = good_draft()
    check(review.check_title(good)["pass"], "good title should pass")
    check(review.check_subtitle(good)["pass"], "good subtitle should pass")
    check(review.check_opening(good)["pass"], f"good opening: {review.check_opening(good)}")
    check(review.check_structure(good)["pass"], f"good structure: {review.check_structure(good)}")
    check(review.check_markdown(good)["pass"], f"good markdown: {review.check_markdown(good)}")
    check(review.check_sources(good)["pass"], "good sources should pass")
    check(review.check_takeaway(good)["pass"], "good ending should pass")
    check(review.check_counterpoint(good)["pass"], "good draft should address a counterpoint")
    check(review.check_self_check(good)["pass"], "good draft should have a self-check")

    bad = bad_draft()
    check(not review.check_title(bad)["pass"], "short title should fail")
    check(not review.check_subtitle(bad)["pass"], "short subtitle should fail")
    check(not review.check_opening(bad)["pass"], "banned opener should fail")
    check(not review.check_structure(bad)["pass"], "short draft should fail structure")
    check(not review.check_markdown(bad)["pass"], "markdown artifacts should fail")
    check(not review.check_sources(bad)["pass"], "no sources should fail")
    check(not review.check_takeaway(bad)["pass"], "a summary ending should fail")

    baseline = (
        "---\n"
        f'title: "{GOOD_TITLE}"\n'
        f'subtitle: "{GOOD_SUBTITLE}"\n'
        "---\n\n"
        f"# {GOOD_TITLE}\n\n"
        "![A terminal](assets/hero.png)\n\n"
        "*A caption that sets up the first paragraph.*\n\n"
        + body()
        + "\n## Sources\n\n"
        "- https://example.com/one\n"
        "- https://example.com/two\n"
    )
    parsed = review.parse(baseline)
    check(parsed["title"] == GOOD_TITLE, "frontmatter title should parse")
    check(parsed["subtitle"] == GOOD_SUBTITLE, "frontmatter subtitle should parse")
    check(review.check_sources(baseline)["pass"], "a ## Sources section should count")

    list_ending = good_draft().replace(
        "Try it this week: send the same key twice and assert one charge.",
        "### What to do this week\n\n- Send the same key twice.\n- Assert one charge.",
    )
    check(
        review.check_takeaway(list_ending)["pass"],
        "a takeaway section with a list should pass",
    )

    fenced = good_draft().replace(
        "### Section 1",
        "### Section 1\n\n```\n**this is code** | not prose\n```\n",
        1,
    )
    check(
        review.check_markdown(fenced)["pass"],
        "markdown inside a code fence should be ignored",
    )

    print("ok: Medium draft checks parse both shapes and catch the house failures")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
