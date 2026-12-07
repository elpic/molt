# Harness memory (fallback)

The canonical store is the [shared gist](artifact.md). Harness memory is the
**offline fallback**, not a second source of truth. It exists so a skill can keep
working when `gh` is unavailable, and so the next gist-capable run can merge the
change back.

It is also where the pointer lives: the `STORE:` line naming the gist.

## The block

One managed block per skill, with an explicit sync state:

```markdown
<!-- molt:debugging:start -->
unsynced: true
updated: 2026-12-05
skill: debugging
prefix: D
rules:
  - id: D1
    status: active
    confidence: 0.9
    rule: Reproduce the failure before changing anything.
    applies_to: [debugging]
    scope: all
    evidence:
      - date: 2026-12-05
        note: confirmed on a flaky integration test
  - id: D7
    status: probation
    confidence: 0.5
    rule: Log the failing run's seed before bisecting a flaky test.
    applies_to: [debugging, flaky-test]
    scope: all
    evidence:
      - date: 2026-12-05
        note: the bisect was inconclusive without the seed
<!-- molt:debugging:end -->
```

`unsynced: true` means: this block contains a change the gist does not have.
`unsynced: false` means the block mirrors the gist and can be ignored.

The block is YAML and is loaded every session. Keep it compact: only the rules
that changed, with short evidence notes. The gist file may be longer.

## Where the memory lives

| Harness | Slot | Loaded by |
|---|---|---|
| Claude Code | `~/.claude/CLAUDE.md` or `./CLAUDE.md` | every session |
| OpenCode | `~/.config/opencode/AGENTS.md` or `./AGENTS.md` | every session |
| Codex | `~/.codex/AGENTS.md` or `./AGENTS.md` | every session |
| Pi | `./AGENTS.md` or `~/.pi/AGENTS.md` | every session |
| Gemini CLI | `~/.gemini/GEMINI.md` or `./GEMINI.md` | every session; `save_memory` writes it |
| Cursor | `.cursor/rules/molt.mdc` or `./AGENTS.md` | as a project rule |
| Claude.ai | an artifact or project doc | within that conversation/project only |

Claude.ai is different: an artifact is conversation-scoped and not writable
through a public API. It can hold rules for that chat, but it cannot be the
shared artifact. If Claude.ai can reach GitHub through a connector, use the gist;
otherwise treat its artifact as a Claude-only fallback.

## Reading the fallback

The harness has already loaded memory. Look for `molt:<skill>` in context. If it
is not there, open the slot and read the block, or search memory for
`molt:<skill>`.

If the block is absent, there is nothing to reconcile; read the gist instead.

## Writing the fallback

Only when the gist is unreachable:

1. take the document you would have written to the gist;
2. compress it into the block format;
3. set `unsynced: true` and the current `updated:` date;
4. replace only the content between the markers;
5. read it back;
6. tell the user the change is local and unsynced.

Never create a separate rules file. The block is the only fallback.

Topic learning is **deferred** while the gist is unreachable. Do not write topic
files into harness memory; note the gap and research/update on the next
reachable run.

## Reconciling

At the start of the next run where the gist is reachable, before the task:

1. read `rules-<skill>.yml` from the gist;
2. read the `unsynced` block from memory;
3. merge by rule id, keeping all evidence and the later confirmation dates;
4. write the merged document to the gist;
5. read the gist file back;
6. set `unsynced: false` in the block (or remove the block entirely);
7. say that the local change is now in the shared artifact.

If the merge is ambiguous, ask the user. Do not silently pick a side.

## Size and privacy

- Keep the Active block within its soft budget (~2,000 tokens); prune by
  evidence, not by count.
- One line per rule; retire to one line.
- Memory is loaded every session, so length is a real cost.
- No secrets, tokens, transcripts, or customer data. Memory may sync across
  devices or be shared by the harness.

## Failure modes

| Failure | Response |
|---|---|
| Gist reachable | do not use the fallback; write the gist |
| Memory file read-only | report; propose the change in chat |
| No memory and no gist | the skill works from seeds but cannot learn; say so |
| Block missing after a write | report the failed persistence |
| `unsynced` never cleared | reconcile at the start of the next reachable run; report if it persists |
