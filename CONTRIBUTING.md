# Contributing

The best contribution is a skill that learned something in real work — but the
learning belongs in your gist, not in this repository.

## Adding a skill

1. Copy `skills/_template/` to `skills/<name>/`.
2. Write `SKILL.md`: when to use it, the general procedure, and the **Seed
   rules**. Keep it under ~100 lines.
3. Write `EVAL.md`: three checks that decide whether a run succeeded.
4. Copy `LEARNING.md` from another skill or `_template`. It is the first-class
   learning loop and should stay the same across the pack.
5. Do **not** add a `RULES.md`, a store id, or a config file. The gist holds the
   variable rules as `rules-<skill>.yml`.
6. Add at least two cases in `evals/suites/<name>.yaml` using
   `_template.yaml`. One proves the main behavior, one proves a behavior a seed
   changed. A skill without behavior cases is an untested prompt.
7. Test it in at least one real harness with a real store: seed the file, write
   one change, then start a new session and confirm it is retrieved.
8. Open a PR. Say which harness, which task, and which store command you used.

## Checks

Integration runs on the pull request, not on `main`. Branch protection requires
`Validate skills` and `Installer smoke test`, and requires the branch to be up to
date with `main` before merging, so the tested head matches the base it lands on.
Delivery still deploys every merge.

Naming: lowercase, hyphenated, verb-ish (`code-review`, not `reviewer`). Rule
prefixes: two or three letters, unique across the pack (`CR`, `D`, `RB`), declared
as `prefix:` in `SKILL.md` frontmatter so the installer can seed the gist without
a hardcoded map.

## Seeds versus rules

Seeds ship in `SKILL.md`; the variable rules live in the gist as `rules-<skill>.yml`.

- Seeds are unverified hypotheses, written into the gist as `probation` on the
  first run.
- At most three per skill. A seed must be a heuristic the procedure does not
  already enforce; a restatement of a numbered step is noise.
- A seed should be short, testable, and plausibly universal.
- Do not ship "learned" rules in the pack. Evidence from your work does not
  belong in everyone else's gist.

Changing a rule in your gist needs no PR here.

## Topic knowledge

The system also learns the **subject**: architecture, testing, security, a
domain. Those files live in the gist too (`topic-<slug>.md`, indexed by
`topics.yml` once a topic exists) and are written at runtime, not shipped here.

If you contribute a skill, make sure its inlined loop keeps the topic steps:

- list the gist files, read `topics.yml` if it exists, and load the topics the
  task touches;
- research a missing central topic before acting;
- run the topic's **fit check** and say why when a pattern does not fit;
- update one topic after the run only if something durable was learned.

Do not add topic files to this repo. Format and guardrails:
[`protocol/topics.md`](protocol/topics.md).

## Findability drafts

The findability act job opens model-written pages. Treat them as drafts:

- check every claim against the cited source;
- remove invented statistics or vague filler;
- confirm internal links, canonical, and sitemap entries;
- never add tokens, private data, or customer details.

## Delivery

`.github/workflows/delivery.yml` deploys on every push to `main`. It reads the
commits since the last tag and applies Conventional Commits to decide whether the
push also earns a release:

- `fix:`, `perf:`, or a revert bumps the patch;
- `feat:` bumps the minor;
- `feat!:` or a `BREAKING CHANGE:` footer bumps the major;
- anything else (`chore`, `docs`, `test`, `ci`, `style`) does not release.

Every push builds and deploys the Pages site. On a release it also tags the merge
commit and creates the GitHub release with generated notes. The page shows the
new version on a release, and the latest released version otherwise. The version
badge in `index.html` is a `v0.0.0-dev` placeholder that Delivery replaces at
deploy time, so a tag checkout never shows a stale version. The deployed page is
what visitors see.

A manual run (**Actions -> Delivery -> Run workflow**) can force a version or
redeploy an existing one. Leave the input empty to compute from commits. A tag
whose release is missing gets the release created on the next run.

No `AUTOMATION_TOKEN` is needed for this path.

## Changing the protocol

`protocol/` is the source of truth for the artifact, the loop, the format, the
fallback, and harness support. Because skills must work standalone, the short
loop is inlined in every `SKILL.md`. If you change it, change all of them in the
same PR. A mismatch between the protocol and a skill is a bug.

## Changing harness support

Update `protocol/harnesses.md` and `install.md` together. Include:

- the harness version you tested;
- where it looks for skills or instructions;
- whether it can run `gh` (or reach the Gist API) and how;
- which memory file it loads as the fallback;
- whether symlinks work or a copy is required.

Do not document a path you have not verified.

## Testing a change

There is no test runner by design. Verify by using the skill:

1. Point your harness at the folder and set the gist id.
2. Give it a real task that matches the skill.
3. Confirm it read the gist file, wrote one change, and read it back.
4. Start a **new session** and confirm it retrieves the change.
5. Give it a task that needs domain knowledge and confirm it loads a topic,
   runs the fit check, and updates at most one topic file with a source.
6. Simulate an outage (unset `GH_TOKEN` or use a bad id) and confirm the
   `unsynced` fallback is written and later reconciled.
7. Check that `git status` shows **no** rules or topic file in the pack.

CI checks structure only: every skill folder has `SKILL.md`, `EVAL.md`, and
`LEARNING.md`, valid frontmatter, a seed section, the YAML store instructions,
and no committed rule file. Behavior, topic learning, and persistence are tested
by use.

## Commit messages

Conventional Commits. One logical change per commit.

## Code of conduct

Be decent. Disagree with the rule, not the person.
