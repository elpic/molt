## What changed

<!-- One sentence a reviewer could repeat. -->

## Why

<!-- The problem or need. Link the issue. -->

## How to verify

```bash
python3 -m py_compile scripts/*.py
bash -n install.sh
```

## Checklist

- [ ] The `Validate skills` workflow passes
- [ ] New or changed skills keep the seed rules and the after-run step
- [ ] No `RULES.md`, tokens, or private data are added
- [ ] If this is a findability draft, the claims, sources, and links were reviewed
- [ ] Generated pages are at `/{slug}/` and the sitemap and guides index are updated
- [ ] Docs and `spec` still match the behavior

## Notes for the reviewer

<!-- Trade-offs, follow-ups, anything deliberately left out. -->
