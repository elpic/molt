---
name: code-review
description: "Use when reviewing a diff, pull request, patch, or a repository-wide upgrade audit. Produces prioritized, actionable comments and an explicit verdict."
prefix: CR
---

# Code Review

## When to use

Use when the user asks you to review a change, a PR, a patch, or the repository as
a whole: an upgrade audit, a release or deploy review, or a sweep for drift. Not
for reviewing a design document; that is closer to planning.

## How this skill learns

This file is the general procedure. It does not change during a run. The variable
state lives in the store as `rules-<skill>.yml`; topic knowledge lives beside it.

Read `LEARNING.md` before acting and after every run.

### Seed rules (first write only)

Write these into the gist file as `probation`. They are unverified hypotheses, not
conclusions.

- The most dangerous hunk is the one with no tests, not the largest one.
- A persisted file rename is an upgrade path; test the old name before pruning it.
- A release workflow that skips non-release merges leaves the deployed site stale.

## Procedure

1. State what the change or the audit is for in one sentence. If you cannot, ask
   before going line by line.
2. Read the tests and the riskiest surfaces first: data, contracts, concurrency,
   auth, migrations, install and deploy paths.
3. Run the documented checks. Read the failure output before the code.
4. Classify every finding: **blocking**, **non-blocking**, or **nit**.
5. A blocking finding must name a concrete failure mode or a concrete
   alternative. If it names neither, it is a preference; say so.
6. Give a verdict: approve, approve with nits, or request changes.

### Reviewing a diff or PR

1. Read the description and the linked issue. State what the change is supposed
   to do in one sentence.
2. Read the tests before the implementation. Do they fail for the right reason
   without the change?
3. Walk the riskiest hunk first. A long diff does not deserve a linear read.
4. Run the tests or trace the changed path when the environment allows it.
5. Review the tests for what they do not assert; a passing suite can still miss
   the contract.

### Reviewing the repository

Use this mode when the target is the whole repository, not one change.

1. Map the tree and name the risky surfaces: install, upgrade, store migration,
   deploy, generated files, permissions, and tests.
2. Run the documented tests, linters, and generators. A generated file that
   changes on a rerun is a finding, not a detail.
3. Check the upgrade path for every persisted name or format change. If an old
   file is renamed, the installer must migrate it before the pruner removes it;
   otherwise learned data is lost.
4. Check the deploy path. What runs on merge, what is skipped, and what is the
   source of truth for the deployed version? A release-only deploy leaves docs,
   chores, and generated pages stale.
5. Check the docs against the code for stale file names, counts, versions, and
   commands.
6. Report P1/P2/P3 with file:line and a concrete failure mode. Do not read a
   large repository linearly.

## After every run

Read `LEARNING.md` and follow it. The run is not finished until the store has
been evaluated and, if warranted, updated once.

## Output

- For a diff or PR: one sentence describing the change, blocking comments first,
  non-blocking comments and nits separated, then the verdict.
- For a repository audit: one line with the verdict, P1/P2/P3 findings with
  file:line and a concrete failure mode, what is good, then the first fix.
