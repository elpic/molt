# Contributing

The best contribution is a skill that learned something in real work — but the
learning belongs in your gist, not in this repository.

## Adding a skill

1. Copy `skills/_template/` to `skills/<name>/`.
2. Write `SKILL.md`: when to use it, the procedure, the **Seed rules**, and the
   after-run step. Keep it under ~100 lines. The loop text should match the other
   skills.
3. Write `EVAL.md`: three checks that decide whether a run succeeded.
4. Do **not** add a `RULES.md`, a store id, or a config file. The gist holds the
   rules.
5. Test it in at least one real harness with a real gist: seed the file, write
   one change, then start a new session and confirm it is retrieved.
6. Open a PR. Say which harness, which task, and which gist command you used.

Naming: lowercase, hyphenated, verb-ish (`code-review`, not `reviewer`). Rule
prefixes: two or three letters, unique across the pack (`CR`, `D`, `RB`).

## Seeds versus rules

Seeds ship in `SKILL.md`; rules live in the gist.

- Seeds are unverified hypotheses, written into the gist as **Probation** on the
  first run.
- A seed should be short, testable, and plausibly universal.
- Do not ship "learned" rules in the pack. Evidence from your work does not
  belong in everyone else's gist.

Changing a rule in your gist needs no PR here.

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
5. Simulate an outage (unset `GH_TOKEN` or use a bad id) and confirm the
   `unsynced` fallback is written and later reconciled.
6. Check that `git status` shows **no** rules file in the pack.

CI checks structure only: every skill folder has `SKILL.md` and `EVAL.md`, valid
frontmatter, a seed section, gist instructions, and no committed rule file.
Behavior and persistence are tested by use.

## Commit messages

Conventional Commits. One logical change per commit.

## Code of conduct

Be decent. Disagree with the rule, not the person.
