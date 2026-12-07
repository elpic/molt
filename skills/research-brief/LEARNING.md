# How this skill learns

This is the learning loop for this skill. The procedure in `SKILL.md` is the
general rule set and does not change during a run. The variable state lives in
the store.

## The store

Find the `STORE:` line in this harness's memory/router. Your rule file is
`rules-<skill>.yml`, where `<skill>` is this folder's name. Topic knowledge lives in
`topic-*.md`, indexed by `topics.yml` once a topic exists.

If the file is missing, create it from the **Seed rules** in `SKILL.md` as
Probation. If the store is unreachable, write a `molt:<skill>` block in harness
memory with `unsynced: true`. That block is a queue, not a second source of truth.

Read it with:

```bash
bash <pack>/scripts/store.sh read rules-<skill>.yml
bash <pack>/scripts/store.sh read topics.yml
```

`<pack>` is the pack path from the molt block in harness memory. The client
resolves the backend, so the same commands work for a gist, a directory, or a
custom program; never call `gh` or the filesystem directly.

## Before acting

1. Read `rules-<skill>.yml`. Follow `active`, try `probation`, ignore `retired`.
2. Read `topics.yml` when it exists and load only the topics the task touches.
3. Apply a rule only when its `applies_to` matches the task. Run the topic's
   **fit check**.
4. Say one line before acting so the user can see the skill in play:
   `molt: <skill> — <active> active, <probation> probation`.

## After acting

1. Score the run with `EVAL.md`. If you cannot tell whether it went well, change
   nothing and say so.
2. Make at most one change to one rule:
   - **confirm**: raise confidence by 0.05 and add a dated evidence line;
   - **refine**: narrow the statement or its `scope`;
   - **add**: one `probation` rule with dated evidence;
   - **retire**: set `status: retired`, add a reason and what replaced it. Never
     delete a rule.
3. If the task taught or corrected something durable about the subject, make one
   change to one topic file, with a source and access date, and update
   `topics.yml`.
4. If you added or refined a behavioral rule, add a case to
   `evals/suites/<skill>.yaml` that fails without it, or say why it cannot be
   tested. The case is the rule's regression test.
5. Re-read the file, merge by rule id, write it, and read it back. A write is not
   persisted until the read proves it:

   ```bash
   mkdir -p /tmp/molt
   bash <pack>/scripts/store.sh write rules-<skill>.yml /tmp/molt/rules-<skill>.yml
   bash <pack>/scripts/store.sh read rules-<skill>.yml
   ```
6. If the store is unreachable, write the `molt:<skill>` fallback block with
   `unsynced: true` and say the change is local. The next reachable run
   reconciles it before using the rules.
7. Keep the active block around 2,000 tokens. Prune by evidence, not count.

## Evidence

A pointer, not a story: date, what happened, why the rule changed. No secrets,
client names, or confidential detail. No source, no fact.

## Boundaries

- The procedure in `SKILL.md` is general. Do not edit it during a run.
- The variable state is in the store. Do not create a local rules file.
- One change per run. A batch after one bad day is overfitting.
- A seed is a hypothesis. The first real run confirms or retires it.
