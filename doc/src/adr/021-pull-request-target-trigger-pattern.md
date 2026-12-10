# ADR-021: No pull_request_target Triggers

## Status

Accepted (2025-10-01). Revised 2026-11-09: the trigger is removed from every workflow.

## Context

A filter-mode `fork_upstream` carries no `.github/` directory (ADR-038), and a sync branch carries that same tree. Because a `pull_request` event reads workflows from the PR tree, it fires on a sync PR and nothing runs. Three template workflows used `pull_request_target` (which reads workflows from the default branch) to react anyway:

- `cascade-monitor.yml` on a sync PR closed into `fork_upstream`
- `validate.yml` on a sync PR opened or updated, building the PR head
- `integration-cleanup.yml` on a PR closed into `main`

GitHub blocks `pull_request_target` by default on public repositories without an explicit event policy. The Azure organization began enforcing this restriction on 2026-11-09, and runs of all three workflows failed at startup.

Allowlisting requires a repository admin for each fork through JIT elevation. In addition, the `validate.yml` lane requires a security review because it checks out PR code in a context holding a write token.

## Decision

**No workflow in the template or its forks declares `pull_request_target`. `dev-ci.yml` enforces this invariant across `.github/workflows/` and `.github/template-workflows/`.**

### Replacement triggers

| Workflow | Before | After |
|---|---|---|
| `cascade-monitor.yml` | Sync PR closed into `fork_upstream`, plus every 6 hours | Hourly schedule and `workflow_dispatch`. The PR trigger only cut latency: the job ignored the event payload and compared `fork_upstream` to `fork_integration` either way. |
| `integration-cleanup.yml` | PR closed into `main` | `push` to `main`. The job locates the merged PR via `GET /repos/{repo}/commits/{sha}/pulls` and applies the same match: the `upstream-sync` label, a `fork_integration` head, or a `release/upstream-*` head. `workflow_dispatch` resets `fork_integration` to `main` for recovery. |
| `validate.yml` (filter-mode sync PRs) | `pull_request_target` lane building the PR head | The `Sync Build` job in `sync.yml` builds the newly pushed sync commit with the `core` profile and posts a `Sync Build` commit status on the sync PR. |

### Sync build trust boundary

- `sync.yml` runs on a schedule or `workflow_dispatch`, so no PR author controls what it checks out.
- Because the tree still contains unreviewed upstream code, `Sync Build` holds `contents: read` only, with no secrets and no persisted checkout credential.
- The sync job sets the `Sync Build` status to pending, and a separate `report-sync` job (which never checks out the tree) posts the final result.
- Keeping `statuses: write` out of the build job prevents upstream build code from forging any status in the repository, including required checks on `main`.

### Runner cache and container isolation

A scheduled run inherits `main`'s Actions cache scope. Code on the runner can write that cache regardless of job permissions because the runner holds its own cache token, and `validate.yml` restores `~/.m2` from that scope before shipping the JAR it builds.

To block cache poisoning, `Sync Build` runs Maven through `sandbox-build.sh`:

- Executes `docker run` on a digest-pinned base image, mounting the workspace plus the read-only JDK and Maven installations.
- Strips the runner environment, host `~/.m2`, and all Linux capabilities.
- Mounts host `/etc/ssl/certs` read-only: the runner's apt-installed Temurin replaces its bundled truststore with a link to `/etc/ssl/certs/adoptium/cacerts`, and without it Java trusts no server and cannot download artifacts.
- Mounts `.git` read-only so build code cannot plant git config executed by `actions/checkout`'s post-job git commands.

No step runs after `sandbox-build.sh`, and the job saves no cache.

### Mirror-mode forks

A mirror-mode `fork_upstream` carries the parent's workflows (ADR-039), so its sync PRs use the normal `pull_request` trigger in `validate.yml`. The routing that previously diverted same-repository `sync/` PRs away from that trigger is removed.

## Consequences

- A merged sync PR starts its cascade within one hour unless someone runs Cascade Integration first. The safety net skips tracking issues labeled `cascade-blocked` or `cascade-failed` (which wait on a human), so the hourly schedule does not repost "Auto-Cascade Initiated" on a blocked cascade.
- `fork_upstream` has no required checks, so `Sync Build` informs the merge without gating it.
- `docker-push` keeps its `pull_request_target` guard (ADR-036) as a backstop if the trigger is ever added back.

## Alternatives Considered

- **Allowlist the three workflows by workflow file targeting.** Preserves existing triggers, but requires JIT admin elevation in every existing and future fork. In addition, `validate.yml` fails the untrusted-checkout CodeQL checks required for an exception.
- **Allowlist only `cascade-monitor.yml`.** Never checks out PR code so it would pass review, but rejected because per-fork JIT admin buys only a faster cascade start.
- **Copy workflows onto `fork_upstream`.** Enables normal `pull_request` triggers on filter-mode sync PRs, but rejected because it pollutes the generated tree and conflicts with `main`'s copies on every cascade.
- **Dispatch `validate.yml` from `sync.yml`.** Reuses existing validation jobs, but `workflow_dispatch` reports checks against `main` instead of the sync PR. It still needs status posting and runs the full validate graph for a `core` build.

## Related Decisions

- [ADR-019: Cascade Monitor Pattern](019-cascade-monitor-pattern.md)
- [ADR-036: Workflow Trust Boundaries](036-workflow-trust-boundaries.md)
- [ADR-038: Upstream Filter Transform](038-upstream-filter-transform.md)
- [ADR-039: Customer-Tier Forks and Mirror-Mode Sync](039-customer-tier-mirror-sync.md)

## References

- [Workflow execution protections in GitHub Actions generally available](https://github.blog/changelog/2026-09-17-workflow-execution-protections-in-github-actions-generally-available/)
- [pull_request_target blocked by default December 2](https://github.blog/changelog/2026-11-02-pull_request_target-blocked-by-default-december-2/)

---

[← ADR-020](020-human-required-label-strategy.md) | :material-arrow-up: [Catalog](index.md) | [ADR-022 →](022-issue-lifecycle-tracking-pattern.md)
