# Findability report

A scheduled GitHub Action checks where `https://elpic.github.io/molt/` ranks for
the keywords in [`keywords.txt`](keywords.txt), writes a small report plus a ready-to-paste Lovable prompt, and
comments both on a single `findability` issue.

## Cost

It uses DataForSEO's **Live** Google Organic endpoint for a short list:

- depth 20 is 2 SERP pages per keyword
- Live mode is $0.002 per page
- 10 keywords per run costs about **$0.04**
- every other day is about **$0.60/month**

The $50 DataForSEO minimum top-up lasts years at this scale.

## Secrets

Set these repository secrets:

- `DATAFORSEO_LOGIN`
- `DATAFORSEO_PASSWORD`
- `OPENCODE_CLIENT_ID` (the OIDC client created by OpenCode for this repo)
- `AUTOMATION_TOKEN` (fine-grained PAT with Contents and Pull requests read/write)

`AUTOMATION_TOKEN` is required for automatic drafts. Pull requests created with
the default `GITHUB_TOKEN` do not trigger workflows, so the required
`Validate skills` check never runs and branch protection blocks the merge. A
fine-grained PAT scoped to this repository fixes that. The act job skips with a
warning when the token is absent.

Use the credentials from **API Access** in the DataForSEO dashboard, not the
account email and password.

## Run it locally

```bash
export DATAFORSEO_LOGIN='...'
export DATAFORSEO_PASSWORD='...'

# plan only
python3 scripts/findability_report.py --dry-run

# real run
python3 scripts/findability_report.py
```

The report lands in `findability/reports/YYYY-MM-DD.md`, the latest snapshot in
`findability/latest.json`, and the issue body in `findability/issue.md`. Those three are
generated and gitignored.

## The build handoff

The `act` job turns the brief into a page with OpenCode and opens a PR. It runs
on Mondays, only when no open `findability` PR exists. The brief also works as a
Lovable prompt if you prefer to design the page there.

Manual run: dispatch with `dry_run=false` and `act=true`.

The report issue can stay closed and still receive comments; set the `FINDABILITY_ISSUE` repository variable so the workflow keeps using it.

The report ends with **Build this next**: the first query where the site does not
rank, a suggested URL, the top three results to beat, and a Lovable prompt.
Paste that prompt into the Lovable project, export the new page, and commit it.
The next report measures the move.

## Changing the keyword list

Edit [`keywords.txt`](keywords.txt), one query per line. Keep the list short:
every line is a paid SERP request on every run.

## Notes

- The endpoint returns Google redirect URLs in 2026, so the report reads the
  `breadcrumb` and `website_name` fields to identify the ranking site.
- Live mode is used for simplicity. If the list grows past a few dozen
  keywords, switch to the Standard queue: same data, about 3x cheaper, but it
  needs task polling.
- The Action never commits to `main`. It uploads an artifact and comments on the
  issue, so branch protection stays intact.
