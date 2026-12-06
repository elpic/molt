# Rules — debugging

updated: 2026-12-06

## Active

- **D1** · 0.9 · If the failure disappears when you observe it, suspect timing or state, not a logic error.
  - 2026-12-12 · a race only reproduced under a debugger
  - 2026-12-18 · confirmed on a flaky integration test

## Probation

- **D2** · 0.5 · When the stack trace points into a library, check the caller's contract before the library's code.
  - 2026-12-06 · seed: unverified baseline
- **D3** · 0.5 · A wrapped rule that continues
  on the next line.
  - 2026-12-07 · evidence that also wraps
    onto a second line.

## Retired

- ~~D4~~ — replaced by D3 (2026-11-20)
