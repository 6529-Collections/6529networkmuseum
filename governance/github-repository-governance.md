# GitHub repository governance

Record ID: `6529NM-OPS-GH-001`
Status: active operating control
Observed/configured: 2026-12-20 UTC

## Policy

All changes to the default branch are made through pull requests and are subject to repository CI.

- Members of `@6529-Collections/6529-maintainers` review and merge Museum pull requests.
- A maintainer may merge their own pull request once the required checks pass and review conversations are resolved.
- A maintainer must review and approve an outside contribution before merging it. GitHub records the maintainer who merges the change. The rules require no separate approval event.
- Review the current commit again after material changes. Governed records and releases still require the separate constructor and reviewer roles in the record standards.
- Administrators follow the same rules.

Repository-wide ownership is declared in `.github/CODEOWNERS`.

Every pull request opened by a trusted maintainer is enrolled in the repository-aware `6529bot` review profile at `.github/6529bot.yml`. The automatic production-compatible baseline is exactly `general`, `security`, `privacy-evidence`, advisory `glm-swarm`, and advisory `language`; `followup` is expected after synchronization when the deployed service supports it. `media-external` and `deploy-actions` are separate maintainer-requested specialists, while Stream-equivalent contract review is manually dispatched through the central head-bound `review-job.yml` workflow until the deployed catalog upgrade admits `stream-contracts`. These specialists are not automatic baseline coverage. Untrusted public contributors cannot consume model budget automatically; a maintainer triggers the configured review before approval. The configuration contains budget ceilings and no secrets. GitHub Copilot review is requested independently through a repository ruleset on every draft and non-draft pull request.

## Configured access

The existing organization team `6529-maintainers` has `maintain` access to `6529-Collections/6529networkmuseum`. This permits team members to manage pull requests and merge eligible changes without granting repository administration.

Repository merge settings are configured for squash merge only, with merged branches deleted automatically. Merge commits and rebase merges are disabled. GitHub reported auto-merge as unavailable under the current configuration.

Team membership remains governed in GitHub. The repository does not duplicate the member roster as authority.

## Enforcement availability

Before public authorization, the repository was private and the `6529-Collections` organization was on GitHub Free. GitHub returned HTTP 403 for both branch protection and repository rulesets with the message that the repository must become public or the organization must upgrade. The repository owner subsequently authorized public visibility on the condition that the maintainer rule be activated. The repository is now public and the rules described below are active.

Three rulesets apply to the default branch.

- `20188741` restricts branch updates to the maintainer team through pull requests. GitHub calls that permission a bypass. It covers only the update rule.
- `20188742` requires a pull request, a squash merge, resolved review conversations and a passing `Museum validation` check on a branch up to date with `main`. It dismisses stale approvals and blocks force pushes and deletion. Nobody can bypass this rule.
- `20188743` requests Copilot review on every push, including draft pull requests.

Verify the live rules again after changes to the team, visibility, GitHub plan or branch policy.
