---
description: Add one rule or topic to the YAML molt store with evidence
disable-model-invocation: true
---

Add to the molt store: $ARGUMENTS

Interpret the target as `<skill> <rule text>`. If the rule text is missing, ask for it and stop.

Follow `protocol/artifact.md` and step 4 of `protocol/evolve.md`:

1. Read the `STORE:` line and the current `rules-<skill>.yml`.
2. If the file is missing, create it from `<pack>/skills/<skill>/SKILL.md` with the seed rules as `probation`.
3. Merge by rule id and never drop an existing evidence item.
4. Append one mapping to `rules`:

```yaml
  - id: <next-free-id>
    status: probation
    confidence: 0.5
    rule: '<the rule, single-quoted>'
    applies_to: [<skill>]
    scope: all
    evidence:
      - date: <YYYY-MM-DD>
        note: '<what happened and why the rule changed>'
```

Double any single quote inside the rule or note. Use the next free id for the prefix. New rules enter as `probation`: a seed or a hypothesis, not a conclusion.

5. Write with `bash <pack>/scripts/store.sh write <file> <local-path>`, read it back with `bash <pack>/scripts/store.sh read <file>`, and confirm the rule is present.
6. Report the rule id, its status, and the read-back result.

If the target starts with `topic `, write `topic-<slug>.md` with `updated`, `confidence`, `review_after`, `status`, the knowledge sections, a fit check, and sources with access dates. Then add or update its entry in `topics.yml`:

```yaml
version: 1
topics:
  - slug: <slug>
    file: topic-<slug>.md
    confidence: medium
    updated: <YYYY-MM-DD>
    review_after: <YYYY-MM-DD>
    status: active
```

Create `topics.yml` if it does not exist. Do not invent a source. If the fact has no source, mark it as a hypothesis in the topic file.
