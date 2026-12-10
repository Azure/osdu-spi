# ADR-036: Workflow Trust Boundaries for CI/CD

## Status

Accepted (2026-06-04)

## Context

Two jobs in `validate.yml` hold credentials with write reach: `docker-push` holds `packages: write` on GHCR, and `deploy-test` uses the fork's Azure federated identity for the attached stack (ADR-041). This ADR fixes the trust boundary both jobs inherit.

The validate-only `docker-build` job runs with `permissions: contents: read` only (no GHCR write, no Azure login) and sits outside this boundary. It never sets a checkout ref: CodeQL reports a PR-head ref in a read-only job of a `workflow_dispatch` workflow as cache poisoning in every fork (#164), and the job has no need for one.

GitHub event contexts are not equally trusted. `pull_request_target`, external-fork PRs, and Dependabot PRs can run attacker-controlled code alongside repository secrets. Running a credential-bearing job in those contexts hands the credential to the PR author.

## Decision

**Credential-bearing jobs (`docker-push` and `deploy-test`) run only in trusted repository contexts, enforced directly on every sensitive job rather than by reviewer convention or job-skip propagation.**

### Trusted contexts

The "Credential-bearing job runs?" column applies to both `docker-push` and `deploy-test`. `deploy-test` also skips when the fork is not onboarded or declares no suite.

| Event | Code source | Secret access | Credential-bearing job runs? |
|---|---|---|---|
| `push` to `main` or `fork_integration` | Repo HEAD (post-merge) | Yes | Yes |
| `push` to `fork_upstream` | Repo HEAD | Yes | No; a filter-mode tree has no Azure JAR to package, and the cascade PR validates the image |
| `pull_request` from an internal branch (head repo equals base repo) | PR HEAD | Yes | Yes |
| `pull_request` from an external fork | PR HEAD | No (GitHub default) | No; explicitly skipped rather than left to fail |
| `pull_request_target` | Not declared by any workflow (ADR-021) | n/a | No; the guard stays as a backstop, since a PR in that context could exfiltrate the credential |
| `dependabot[bot]` PR | PR HEAD | Dependabot secrets scope only | No; `dependabot-validation.yml` is the dependency-update path |
| `workflow_dispatch` | Repo HEAD at chosen ref | Yes | No. The clause reserves a `force_full_pipeline` operator override, but `validate.yml` does not declare that input, so the override cannot match |
| Tag push (release-please) | Tagged commit already on `main` | Yes | Not via `validate.yml`. `release.yml` re-tags the existing image with the semver through `GITHUB_TOKEN` and does not rebuild or deploy |
| Cascade push to `fork_integration` | Cascade-resolved tree | Yes | Yes |

### Gate clause and enforcement

The gate on `docker-push`:

```yaml
if: |
  (
    needs.java-build.outputs.build_result == 'success' &&
    github.actor != 'dependabot[bot]' &&
    github.event_name != 'pull_request_target' &&
    github.event_name != 'workflow_dispatch' &&
    github.ref_name != 'fork_upstream' &&
    (github.event_name != 'pull_request' ||
     github.event.pull_request.head.repo.full_name == github.repository)
  ) || (
    github.event_name == 'workflow_dispatch' &&
    inputs.force_full_pipeline == true
  )
```

- **Build preconditions.** The clause needs no separate `check-initialization` or `check-repo-state` guard because `java-build` reports `build_result == 'success'` only after both pass.
- **Manual dispatch guard.** `github.event_name != 'workflow_dispatch'` prevents routine manual runs, such as post-init validation, from pushing images. The second branch reserves a planned `force_full_pipeline` operator override and stays inert until `validate.yml` declares that input.
- **No skip-propagation.** Every credential-bearing job carries this clause itself instead of relying on skip-propagation from `docker-push`. None of the event guards may be dropped.
- **Explicit refusal and CI assertion.** `deploy-gate` restates each guard as a named refusal (event, head repository, actor, branch) so the deploy lane's absence is explained rather than inferred. `dev-ci.yml` asserts that the guards stay present.

## Consequences

### Positive

- Registry and cluster credentials are never exposed to attacker-controlled PR execution contexts.
- Trust assumptions are explicit and identical across service forks.
- Cascade pushes keep image signal for upstream-integration risk.

### Negative

- External-fork PRs get no image push and no deploy signal. A maintainer who wants to prove such a change pushes it to a branch in the repository, placing the reviewed code behind the trust boundary. `CONTRIBUTING.md` limits contributors to Microsoft employees, so no external-fork review process is documented.
- The `if:` clause is easy to weaken when adding a new sensitive job; code review must verify new jobs against this ADR.

### Neutral

- `docker-build` runs on every event except a filter-mode `fork_upstream`. Filter-mode sync PRs build Java only in `sync.yml` (ADR-021) and validate their image on the cascade PR. Mirror-mode sync PRs validate the image on the PR itself.
- Dependabot keeps its own validation path outside credential-bearing workflows.

## Alternatives Considered

- **Allow `pull_request_target` for credential-bearing jobs.** Rejected: direct credential-exfiltration risk.
- **Allow external-fork PRs.** Rejected: crosses the untrusted-code boundary.
- **Enforce trust checks by reviewer convention only.** Rejected: policy belongs in the workflow `if:` guard, not reviewer vigilance.

---

[← ADR-035](035-azure-only-maven-profile.md) | :material-arrow-up: [Catalog](index.md)
