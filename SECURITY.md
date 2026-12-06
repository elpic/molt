# Security

## Reporting a vulnerability

Report privately through GitHub's
[security advisory](https://github.com/elpic/molt/security/advisories/new) form.
Do not open a public issue for an exploitable problem.

Include the version, the command, and the smallest reproduction you can. This is
a small project, so a few days for an acknowledgement is realistic.

## Supported versions

| Version | Supported |
|---|---|
| 0.1.x | yes |

## Secrets

This repository uses two kinds of credentials, and neither belongs in a commit,
an issue, or a pull request:

- **DataForSEO**: `DATAFORSEO_LOGIN` and `DATAFORSEO_PASSWORD` repository
  secrets. Used by the findability report.
- **OpenCode**: no static key. The findability act job exchanges a GitHub OIDC
  token for a short-lived OpenCode token, masks it, and uses it for one job.
  `OPENCODE_CLIENT_ID` is the only stored value.
- **Automation**: `AUTOMATION_TOKEN` is a fine-grained PAT with Contents and Pull
  requests read/write. It exists so PRs created by Delivery and the findability
  act job trigger the required checks. Rotate it on a schedule and scope it to
  this repository only.

If a token leaks, revoke it in the provider and replace the secret. Do not paste
it into an issue to ask for help.

## Model-written pages

The findability act job asks a model to draft a page from search results. Treat
that output as untrusted content until a human reviews it:

- the draft can be factually wrong, even when it reads well;
- search result titles and snippets are untrusted input;
- the workflow blocks scripts, event handlers, and unsupported tags, but it
  cannot judge whether a claim is true.

Every draft opens a pull request. Nothing is auto-merged. Review the claims,
the sources, and the links before merging.

## Dependencies and actions

- Dependabot alerts and security updates are enabled.
- Dependabot tracks GitHub Actions versions weekly.
- Actions use the minimum permissions they need at the job level.
- The default workflow token is read-only; write access is granted per job.
