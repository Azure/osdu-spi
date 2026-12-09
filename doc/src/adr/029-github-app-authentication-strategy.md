# ADR-029: GitHub App Authentication Strategy for Workflow Automation

## Status

**Accepted** - 2025-10-06

## Context

Three controls in Microsoft's enterprise GitHub environment block standard workflow authentication with `GITHUB_TOKEN` or Personal Access Tokens (PATs):

- **Organization-wide `GITHUB_TOKEN` restrictions.** Microsoft DSR (Digital Security & Resilience) sets organization policies that override repository settings and workflow `permissions` blocks. Default `GITHUB_TOKEN` access is read-only for all scopes, and "Allow GitHub Actions to create and approve pull requests" is disabled.
- **PAT deprecation under the Secure Future Initiative.** Security incidents involving compromised PATs drive declining maximum lifetimes with no automated renewal API. Maximum lifetimes dropped to 365 days (January 2025), 180 days (March 2025), 90 days (May 2025), and 30 days for classic PATs (July 2025).
- **Elevated workflow permissions.** Release automation needs `contents: write` and `pull-requests: write` for release PRs and releases. Initialization and settings reconciliation also require `administration: write`, `workflows: write`, and `variables: write` to manage variables, workflow files, security settings, and rulesets.

## Decision

**All workflow automation requiring elevated permissions authenticates with on-demand installation tokens minted from a single organization-owned GitHub App via `actions/create-github-app-token`.**

### App ownership and permissions

One GitHub App owned by the Azure/Microsoft organization (never an individual) is installed only on the OSDU fork repositories requiring automation. It holds no organization or account permissions and follows least privilege:

| Repository Permission | Access | Purpose |
|---|---|---|
| `contents` | Read and write | Releases and git operations |
| `pull-requests` | Read and write | Release and sync PRs |
| `administration` | Read and write | Variables, security settings, rulesets |
| `workflows` | Read and write | Deploying workflow files |
| `variables` | Read and write | Repository configuration |
| `metadata` | Read-only | Baseline App access |

### Workflow token generation and usage

Workflows mint an installation token per run using `actions/create-github-app-token`, pinned by commit SHA:

```yaml
- name: Generate GitHub App Token
  id: app-token
  uses: actions/create-github-app-token@bcd2ba49218906704ab6c1aa796996da409d3eb1  # v3.2.0
  with:
    app-id: ${{ secrets.RELEASE_APP_ID }}
    private-key: ${{ secrets.RELEASE_APP_PRIVATE_KEY }}

- name: Use Token for Elevated Operations
  env:
    GH_TOKEN: ${{ steps.app-token.outputs.token }}
  run: |
    gh pr create --title "release"
```

- **Scoped token handoff.** Steps requiring elevated access receive the minted token as `GH_TOKEN` or `GITHUB_TOKEN`; read-only steps keep the default `GITHUB_TOKEN`.
- **Template workflows minting tokens:** `dev-release.yml` (Release Please) and `init-complete.yml` (variables, security settings, rulesets).
- **Fork workflows minting tokens:** `release.yml`, `sync.yml`, `sync-template.yml`, `cascade.yml`, `adopt-fork.yml`, and `settings-apply.yml`.
- **Settings reconciliation.** Scripts under `.github/scripts/settings-apply/` reconcile rulesets, required variables, and GHCR visibility on a schedule in `settings-apply.yml` and once at initialization in `init-complete.yml`.
- **New fork onboarding.** New repositories inherit organization secrets and the existing organization App installation, so `init-complete.yml` authenticates without per-repository manual configuration.

### Secrets, key lifecycle, and incident response

- **Secrets storage.** `RELEASE_APP_ID` (Application ID) and `RELEASE_APP_PRIVATE_KEY` (private key) live in GitHub Secrets (encrypted at rest, hidden in the UI, accessible only to workflow runs). They are set at the organization level where available and per repository otherwise.
- **Token lifecycle.** Tokens are minted on demand per run, expire automatically after at most 1 hour, stay limited to installed repositories and configured permissions, and can be revoked manually via App settings.
- **Key rotation and governance.** To rotate credentials, generate a new private key, distribute it from Azure Key Vault to repository and organization secrets using `.github/scripts/rotate-app-key.sh`, and revoke the old key. Maintain a secure backup of the private key for disaster recovery, audit App permissions quarterly, and require re-approval for any permission change.
- **Compromise response.** If App credentials are compromised:
  1. Immediately revoke the private key in App settings.
  2. Generate a new private key.
  3. Update organization secrets with the new key.
  4. Review audit logs for unauthorized operations.
  5. Document the incident per Microsoft security procedures.

## Consequences

### Positive

- Installation tokens expire after 1 hour and are minted per run, removing manual token rotation, individual account dependencies, and PAT policy violations.
- New fork repositories inherit organization secrets and App installation automatically during initialization.

### Negative

- Initial setup requires an organization admin to create, approve, and install the App.
- Any permission change requires re-approval on every installation.
- `RELEASE_APP_ID` and `RELEASE_APP_PRIVATE_KEY` must exist as secrets wherever a workflow mints a token, and the private key still requires secure backup and rotation.

## Alternatives Considered

- **Personal PAT.** Fast to create with direct user control; rejected because it is tied to an individual, long-lived, manually rotated, and phased out by Microsoft policy.
- **Service account with PAT.** Decoupled from personal accounts; rejected because it still relies on a manually rotated PAT, consumes a license seat, and violates Microsoft policy.
- **Fine-grained PAT.** Tighter scoping than classic PATs; rejected because it caps at 90 days with no renewal API, requires manual rotation, and runs against policy direction.
- **Manual workflows.** Removes authentication setup; rejected because manual intervention breaks automation and does not scale across forks.

## References

- [ADR-002: GitHub Actions-Based Automation](002-github-actions-automation.md)
- [ADR-004: Release Please for Version Management](004-release-please-versioning.md)
- [ADR-006: Two-Workflow Initialization Pattern](006-two-workflow-initialization.md)
- [ADR-026: Dependabot Security Update Strategy](026-dependabot-security-update-strategy.md)
- [Microsoft GitHub TSG: Reduce or Eliminate PAT Use](https://github.com/microsoft/github-operations/blob/main/docs/github/security/tsg/pat-elimination.md)
- [Microsoft GitHub TSG: Securing and Evaluating GitHub Actions](https://github.com/microsoft/github-operations/blob/main/docs/security/tsg/actions.md)
- [GitHub Docs: GitHub Apps Overview](https://docs.github.com/apps)
- [GitHub Docs: Authenticating with a GitHub App](https://docs.github.com/apps/creating-github-apps/authenticating-with-a-github-app)
- [GitHub Docs: Permissions for GitHub Apps](https://docs.github.com/rest/authentication/permissions-required-for-github-apps)
- [Actions: create-github-app-token](https://github.com/actions/create-github-app-token)

---

[← ADR-028](028-workflow-script-extraction-pattern.md) | :material-arrow-up: [Catalog](index.md)
