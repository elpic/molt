# Rule store recipes

One document per skill, stored where your harness can read **and** write it. Pick
one binding and tell your agent where it is. The format is identical in all of
them.

Start from [`document-template.md`](document-template.md).

## GitHub private repo (default)

Zero new infrastructure, full history, reviewable with a normal diff.

```bash
gh repo create <you>/molt-state --private --add-readme
```

The agent reads and writes `rules/<skill>.md` through the GitHub MCP server
(`get_file_contents`, `create_or_update_file`) or `gh api`. Pass the file `sha`
when updating; that is the concurrency check.

Why this is the default:

- the pack already lives on GitHub;
- a GitHub connector or `gh` is common across dev harnesses;
- every change has an author, a message, and a diff;
- `git log rules/debugging.md` is the learning history.

## Notion

Best when humans want to read and edit the rules.

1. Create a database called `molt rules`.
2. One row per skill: `Name` = slug, `Updated` = date, `Revision` = integer,
   body = the rule document.
3. Give the agent access to that database through your Notion connector.

The agent reads the page, updates the body, and increments `Revision`. Notion
keeps page history.

## MCP memory server

Best when you already run a memory MCP server and want one brain across
harnesses.

- key: `molt/<skill>`;
- value: the full document;
- read the whole document, merge, write the whole document back;
- if the server exposes timestamps, use them as the revision.

If the memory server stores data on the same laptop, it is a local file with
extra steps. Make sure it is hosted or synced.

## Harness-native memory

Some harnesses expose a built-in memory. It is acceptable **only** when:

- you use that harness for all the work; and
- its memory survives sessions and machines.

Otherwise it forks the brain. One memory entry per skill, named `molt/<skill>`.

## Notion vs GitHub vs memory

| | GitHub | Notion | Memory |
|---|---|---|---|
| Human-friendly | medium | high | low |
| Review / diff | best | page history | none |
| Setup cost | low | medium | lowest |
| Cross-harness | via connector | via connector | vendor-dependent |
| Concurrency control | `sha` | revision | varies |

## What never goes in a store

- API keys, tokens, cookies, session ids.
- Transcripts, customer data, or raw user messages.
- Opinions about people. Rules describe work, not individuals.

Evidence is a pointer: a date, what happened, what changed. Not a data dump.
