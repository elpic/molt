# Contributing

The best contribution is a skill that learned something in real work — but the
learning belongs in your harness memory, not in this repository.

## Adding a skill

1. Copy `skills/_template/` to `skills/<name>/`.
2. Write `SKILL.md`: when to use it, the procedure, the **Seed rules**, and the
   after-run step. Keep it under ~90 lines. The loop text should match the other
   skills.
3. Write `EVAL.md`: three checks that decide whether a run succeeded.
4. Do **not** add a `RULES.md`, a store URL, or a config file. The harness memory
   holds the rules.
5. Test it in at least one real harness: seed the block, write one change, then
   start a new session and confirm the change was retrieved.
6. Open a PR. Say which harness, which task, and which memory slot.

Naming: lowercase, hyphenated, verb-ish (`code-review`, not `reviewer`). Rule
prefixes: two or three letters, unique across the pack (`CR`, `D`, `RB`).

## Seeds versus rules

Seeds ship in `SKILL.md`; rules live in harness memory.

- Seeds are unverified hypotheses, written into the memory block as **Probation**
  on the first run.
- A seed should be short, testable, and plausibly universal.
- Do not ship "learned" rules in the pack. Evidence from your work does not
  belong in everyone else's memory.

Changing a rule in your memory needs no PR here.

## Changing the protocol

`protocol/` is the source of truth for the loop, the block format, harness
memory, and the per-harness slots. Because skills must work standalone, the short
loop is inlined in every `SKILL.md`. If you change it, change all of them in the
same PR. A mismatch between the protocol and a skill is a bug.

## Changing harness support

Update `protocol/harnesses.md` and `install.md` together. Include:

- the harness version you tested;
- where it looks for skills or instructions;
- which file it loads as persistent memory, and whether the agent can write it;
- whether symlinks work or a copy is required.

Do not document a path you have not verified.

## Testing a change

There is no test runner by design. Verify by using the skill:

1. Point your harness at the folder.
2. Give it a real task that matches the skill.
3. Confirm it wrote the `molt:<name>` block and read it back.
4. Start a **new session** and confirm it retrieves the block.
5. Check that `git status` shows **no** rules file in the pack.

CI checks structure only: every skill folder has `SKILL.md` and `EVAL.md`, valid
frontmatter, a seed section, memory-block instructions, and no committed rule
file. Behavior and persistence are tested by use.

## Commit messages

Conventional Commits. One logical change per commit.

## Code of conduct

Be decent. Disagree with the rule, not the person.
