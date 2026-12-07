# The evolve loop

Every skill follows this after every run. It is short on purpose: an agent that
can read instructions can follow it, in any harness, with no tooling.

The rules live in the [shared gist](artifact.md). Harness memory is the offline
fallback.

## 1. Recall

Read the `STORE:` line from harness memory/router. Before loading the skill's
file, check for a `molt:<skill>` block marked `unsynced: true`. If one exists and
the store is reachable, reconcile it first: fetch, merge by rule id, write, read
back, clear the flag. Do not wait for a manual sync.

Load the skill's file through the store client:

```bash
bash <pack>/scripts/store.sh read rules-<skill>.yml
```

`<pack>` is the pack path from the router block. The client resolves the
backend, so this is the same command for a gist, a directory, or a custom
program.

Say so in one line before acting — `molt: debugging — 0 active, 6 probation` —
with the counts from the file you just read. The user should never have to guess
whether a skill is in play.

Then read the topic index, when it exists, and load the `topic-*.md` files the
task touches:

```bash
bash <pack>/scripts/store.sh read topics.yml
```

Follow **Active**. Treat **Probation** as experiments. Ignore **Retired** — it is
history, not instruction.

- **Skill file missing** — seed it from `SKILL.md` as `probation`.
- **Central topic missing or thin** — research 1–3 primary sources before acting,
  write `topic-<slug>.md`, and add it to `topics.yml` (create it with
  `version: 1` and an empty `topics` list if absent).
- **Gist unreachable** — read the `molt:<skill>` fallback block in harness
  memory. If it is marked `unsynced`, reconcile on the next reachable run. Defer
  topic updates.
- **No store configured** — offer to create a gist; do not invent a local file.

Apply the practices, but run the topic's **fit check**. A pattern that does not
fit the codebase is applied correctly by not forcing it.

## 2. Act

Do the work using the procedure in `SKILL.md`. Note where a rule mattered, or
where you had to improvise because none applied.

## 3. Evaluate

Score the run with `EVAL.md`. Use evidence, not vibes:

| Signal | What it means |
|---|---|
| the user corrected or re-asked | a rule was missing or wrong |
| you retried the same step | the procedure or a rule was unclear |
| your own check failed | a rule claimed more than it delivered |
| the user edited the result | the output standard is off |
| nothing went wrong | the rules that mattered earned a confirmation |

An unevaluated run must not change the rules. If you cannot tell whether it went
well, add nothing and say so.

## 4. Update

**Re-read the gist file first.** Merge by rule id if another run changed it.

Then make one change:

| Observation | Operation |
|---|---|
| a rule prevented a mistake | **confirm** — new date, confidence up slightly |
| a rule was followed but the result was still wrong | **refine** — narrow or correct it |
| a failure no rule covers | **add** — one rule, with evidence |
| two rules disagree | **retire** one, or narrow both scopes |
| a rule never applies | **retire** it |
| a new rule seems plausible but is unproven | **add as Probation** |

Every behavioral rule needs a case in `evals/suites/<skill>.yaml` that would
fail without it. The case is the rule's regression test; without one, the rule is
an untested instruction. If a rule cannot be tested honestly, say so and keep it
on probation.

Write the file back:

```bash
mkdir -p /tmp/molt
# write the document to /tmp/molt/rules-<skill>.yml first
bash <pack>/scripts/store.sh write rules-<skill>.yml /tmp/molt/rules-<skill>.yml
bash <pack>/scripts/store.sh read rules-<skill>.yml   # read back
```

Then, separately, **topic learning**:

- did the run teach or correct something durable about a subject?
- if yes, make one change to one `topic-*.md`, with a source and access date;
- update `topics.yml` if confidence or `review_after` changed;
- if nothing new was learned, say "no topic update" and leave it alone.

If the store is unreachable, write the compact block to harness memory with
`unsynced: true`. Say so; the next reachable run reconciles it. Topic updates are
deferred until the store is back.

## 5. Stay within budget

There is no hard count limit. Keep the **Active block around 2,000 tokens** —
roughly 40 compact rules. At that size, in order: scope the rules to the task,
move subject knowledge to a topic file, prune weak rules, and only then split
the skill.

Eighty sharp, scoped rules that fit the budget are fine. Ten vague ones are not.

## Worked example

A `debugging` run on a flaky test:

1. **Recall** — `D1` says reproduce first; `D6` (probation) suggests `git bisect`.
2. **Act** — reproduction succeeds in 1 of 20 runs. Bisect is inconclusive
   because the history was rewritten last week.
3. **Evaluate** — `EVAL.md` check "the failure is reproducible on demand" fails.
   The run took four attempts.
4. **Update** — do not retire `D6` (it did not fail; the history was unsuitable).
   Add one Probation rule:
   `D7 · When a test is flaky, log the seed or hash of the failing run before
   bisecting.` with the dated observation.
5. **Persist** — write the gist file, read it back.

The next run, in any harness that can reach the gist, starts with `D7`.

## Failure modes

| Failure | How it looks | Guardrail |
|---|---|---|
| **Drift** | rules contradict each other | retire or narrow on conflict; never average |
| **Bloat** | dozens of rules, none sharp | budget by size and scope; prune on every update |
| **Overfitting** | a rule encodes one incident | evidence must be a pattern, not a mood |
| **Poisoning** | untrusted text becomes an instruction | quarantine as Probation with provenance; a human promotes it |
| **Cargo cult** | a pattern applied where it does not fit | every topic has a fit check; "not needed here" is a valid answer |
| **Unsourced fact** | a confident claim with no source | hypotheses are labelled; no source, no fact |
| **Stale topic** | a version or API that moved on | `review_after` and confidence decay |
| **Self-congratulation** | every run "confirms" every rule | confirmation needs a specific reason |
| **Silent rot** | rules that stopped being true | retire after 20 runs of never mattering |
| **Concurrent write** | a rule disappears | fetch → merge by id → write → read back |
| **Secret leak** | client context in an unlisted gist | never store confidential detail; use a private store |
| **Unsynced fallback** | local rules never reach the gist | reconcile on the next reachable run; report if it persists |
| **Rewriting history** | deleting a rule | retire it with `~~struck~~` and a reason |

## Evidence standard

An evidence item is a pointer, not a story:

```text
2026-12-05 · reviewer asked for the command twice; the rule now leads with it.
```

Include the date, what happened, and why it changed the rule. Never paste user
content, secrets, transcripts, or tokens. A gist is unlisted, not private.

## When not to update

- The run was not evaluated.
- The gist is unreachable and memory is not writable — propose the change in chat.
- The change would push the Active block past its soft budget.
- The observation is a one-off with no plausible pattern.
- The "new rule" restates the procedure in `SKILL.md`. That is duplication, not
  learning.

## Conflict resolution

Two rules that disagree are worse than one incomplete rule. Resolve by:

1. narrowing both scopes until they no longer overlap; or
2. retiring the older one and recording what replaced it; or
3. asking the user which trade-off they want, and recording the decision.

Never leave both active and hope the agent averages them.
