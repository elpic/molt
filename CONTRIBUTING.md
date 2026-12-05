# Contributing

The best contribution is a skill that learned something in real work — but the
learning belongs in your store, not in this repository.

## Adding a skill

1. Copy `skills/_template/` to `skills/<name>/`.
2. Write `SKILL.md`: when to use it, the procedure, the **Seed rules**, and the
   after-run step. Keep it under ~90 lines. The loop text should match the other
   skills.
3. Write `EVAL.md`: three checks that decide whether a run succeeded.
4. Do **not** add a `RULES.md`. The store holds the rules.
5. Test it in at least one real harness on a real task, with a real store.
6. Open a PR. Say which harness, which task, and which store binding.

Naming: lowercase, hyphenated, verb-ish (`code-review`, not `reviewer`). Rule
prefixes: two or three letters, unique across the pack (`CR`, `D`, `RB`).

## Seeds versus rules

Seeds ship in `SKILL.md`; rules live in the store.

- Seeds are unverified hypotheses, copied to the store as **Probation** on the
  first run.
- A seed should be short, testable, and plausibly universal.
- Do not ship "learned" rules in the pack. Evidence from your work does not
  belong in everyone else's store.

Changing a rule in your store needs no PR here.

## Changing the protocol

`protocol/` is the source of truth for the loop, the format, the store contract,
and harness support. Because skills must work standalone, the short loop is
inlined in every `SKILL.md`. If you change it, change all of them in the same PR.
A mismatch between the protocol and a skill is a bug.

## Changing harness support

Update `protocol/harnesses.md` and `install.md` together. Include:

- the harness version you tested;
- where it looks for skills or instructions;
- whether symlinks work or a copy is required;
- how it reaches the store, and what to do if it cannot write.

Do not document a path you have not verified.

## Testing a change

There is no test runner by design. Verify by using the skill:

1. Point your harness at the folder.
2. Give it a real task that matches the skill.
3. Confirm it loads the store document (or seeds one), follows it, and writes
   exactly one change back.
4. Check that the stored diff is one you would accept from a teammate.
5. Confirm `git status` shows **no** rule file in the pack.

CI checks structure only: every skill folder has `SKILL.md` and `EVAL.md`, valid
frontmatter, and no committed rule document. Behavior is tested by use.

## Commit messages

Conventional Commits. One logical change per commit.

## Code of conduct

Be decent. Disagree with the rule, not the person.
