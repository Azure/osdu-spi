# ADR-024: Sync Workflow Duplicate Prevention Architecture

## Status

Accepted

## Context

The daily upstream sync workflow in the Fork Management Template lacked state management between runs. When humans delayed reviewing a sync PR, repeated runs created three failure modes:

- **Duplicate PRs and issues.** The next day's sync created an identical PR and tracking issue for the same upstream state, generating notification fatigue.
- **Competing open PRs.** When upstream advanced while an earlier sync PR (for example, 3 commits) remained open, the workflow opened a second PR (for example, 4 commits). Reviewers lost workflow continuity and could not tell which PR was current.
- **Abandoned sync branches.** Failed workflow runs left stale sync branches behind, cluttering the repository.

## Decision

**The upstream sync workflow prevents duplicate PRs and issues using a dedicated `sync-state-manager` GitHub Action (`.github/actions/sync-state-manager/action.yml`), two-tier state persistence, in-place branch reuse, and fail-closed cleanup of abandoned branches.**

### Action scope and decision matrix

`sync-state-manager` encapsulates duplicate detection, state management, and branch cleanup so other workflows can reuse it. On each run, the action discovers active sync PRs, tracking issues, and branches by the `upstream-sync` label, compares the current upstream SHA with stored state, cleans up abandoned branches, and selects the next step:

| Existing PR | Upstream Changed | Action |
|---|---|---|
| No | Yes | Create new PR and issue |
| Yes | No | Keep existing artifacts unchanged |
| Yes | Yes | Update existing branch |
| No | No | No action needed |

The historical `add_reminder` decision value remains for compatibility. It produces workflow logging only and does not mutate the PR or issue.

### Two-tier state persistence

State lives in two tiers, read in strict precedence order: active tracking issue metadata first, repository variable second.

- **Active cycle (issue and PR metadata).** A hidden `<!-- upstream-sha: <40-character SHA> -->` marker in the tracking issue stores the full upstream source commit while the human-facing **Upstream Version** remains a tag or short SHA. The `upstream-sync` label identifies the active tracking issue and sync PR, the PR head branch identifies the reusable sync branch, and issue `updatedAt` records the latest mutation. This state persists until the issue closes and the PR merges. Legacy issues without a marker compare as changed and backfill the marker on update, requiring no migration step.
- **Between cycles (`SYNC_LAST_EVALUATED_SHA`).** When no tracking issue is open, the action reads the repository variable `SYNC_LAST_EVALUATED_SHA`, formatted as `<upstream sha>:<generation revision>` (`<sha>:<generation-rev>`). It persists indefinitely, is overwritten in place, and records the last upstream commit whose filtered tree matched `fork_upstream` with no fork-visible change. Repository variables were originally rejected because they required additional tokens; GitHub App authentication ([ADR-029](029-github-app-authentication-strategy.md)) removed that cost, and the App already writes `UPSTREAM_REPO_URL` and `SYNC_MODE` during initialization and adoption.
- **Precedence rule.** An open tracking issue always outranks `SYNC_LAST_EVALUATED_SHA`. Reading the variable during an active cycle would report an advanced upstream as handled and leave the open sync PR stranded at an older tree.
- **Write conditions.** `SYNC_LAST_EVALUATED_SHA` is written only when three conditions hold together:
  1. The generated tree matched `fork_upstream`, so the run is already complete.
  2. No sync PR is open. An open PR carries a tree the comparison never saw; an upstream commit reverting it would generate a no-op while the stale branch stays queued for merge.
  3. The SHA is a full 40-character lowercase hash.

  Recording state alongside a generated branch is avoided. A later PR-creation failure would claim the SHA was handled with no PR created, causing the next run to take no action.
- **Generation revision cache key.** The cached fact is `filter(upstream_sha) == tree(fork_upstream)`, so the key covers every input to that comparison. `generation-rev.sh` hashes `.github/upstream-filter.yml`, the filter engine, and `generate-branch.sh` (which controls tree extraction, serialization, and comparison), and short-circuits to the sentinel `mirror` when `SYNC_MODE` selects the customer tier. Without this revision, editing a filter rule after a recorded no-op would block `fork_upstream` from receiving the new tree until upstream advanced.
- **Exclusion of `fork_upstream` tip.** The key omits the `fork_upstream` tip. Only a sync PR merge advances `fork_upstream`, and a sync PR exists only after upstream moves past the stored SHA, so the merge arrives with an upstream commit that already invalidates the cache. The residual edge case is a manual force-push to `fork_upstream`, recovered by deleting `SYNC_LAST_EVALUATED_SHA`, which is cheaper than resolving the branch on every state read.

### Branch reuse, cleanup, and workflow integration

- **In-place branch updates.** When upstream advances while a sync PR is open, the workflow force-pushes to the existing sync branch. Updating PR metadata and titles keeps the same PR and issue URLs for human tracking.
- **Fail-closed branch cleanup.** `sync-state-manager` deletes abandoned sync branches older than 24 hours with no associated PR. If PR state or JSON cannot be read reliably, cleanup skips destructive deletion.
- **Integration points in `sync.yml`:**
  - **Pre-Sync Validation Step:** runs `sync-state-manager` after "Configure Git".
  - **Conditional Sync Step:** handles branch updates versus new branch creation.
  - **Smart PR Management:** skips, updates, or creates the PR based on action outputs.
  - **Issue Management:** skips, updates, or creates the tracking issue based on action outputs.

### Error handling

- **GitHub API failures:** state reads fail the workflow rather than guessing.
- **Cleanup lookup failures:** skip destructive branch deletion when PR state or JSON cannot be read.
- **State corruption:** missing or malformed markers and variable values compare as changed and repair on the next write.
- **Durable state writes:** a failed variable write costs one repeated evaluation, never a failed sync run.
- **Durable state reads:** only an absent variable degrades to empty; authentication, rate-limit, or transient failures fail the run instead of reading as first sync.
- **Backwards compatibility:** legacy issue bodies require no migration step.

### Verification

Template CI runs `.github/local-actions/sync-state-manager-tests/run-tests.sh` to validate:

- Failed and malformed PR lookups never delete branches, successful empty lookups delete abandoned branches, and active PR branches are retained.
- Legacy, current, and CRLF issue bodies round-trip the canonical SHA marker.
- Empty SHA values cannot overwrite stored state, and malformed SHAs never reach `SYNC_LAST_EVALUATED_SHA`.
- Equal full SHAs select the `add_reminder` path.
- A no-change evaluation records the evaluated SHA, and an unwritable variable does not fail the run.
- A run with no tracking issue reads the variable, unusable values compare as changed, and an open tracking issue outranks the variable.
- A stale generation revision invalidates the cache, and the revision tracks filter config, filter engine, and sync mode.
- An unreadable variable fails the run instead of reading as first sync.
- Durable state is not recorded while a sync PR is open.
- A re-evaluated no-op SHA reaches `no_action` before branch generation.
- Workflow ordering keeps state exports before the filtered no-change exit.

Production monitoring remains responsible for validating end-to-end PR, issue, and cascade behavior.

## Consequences

### Positive

- Prevents duplicate sync PRs and tracking issues while preserving stable PR and issue URLs across upstream advances.
- Avoids repeated branch generation on filtered no-op upstream commits without polluting git history.
- Removes abandoned sync branches (>24h old) while failing closed when PR lookup state is unreadable.

### Negative

- State lives in two places, and the active issue marker must outrank `SYNC_LAST_EVALUATED_SHA` on every read.
- The durable cache key spans `.github/upstream-filter.yml`, the filter engine, `generate-branch.sh`, and `SYNC_MODE`, so editing any of them invalidates the cache.
- A manual force-push to `fork_upstream` requires manually deleting `SYNC_LAST_EVALUATED_SHA`.
- Decision logic adds branches to `sync.yml` that only the test suite exercises reliably; end-to-end PR, issue, and cascade behavior relies on production monitoring.

## Alternatives Considered

- **Git notes for state persistence.** Keeps state in the repository without extra API calls; rejected for operational complexity and merge conflicts.
- **Git config for state persistence.** Avoids API dependencies; rejected because GitHub-hosted runners do not preserve local config between runs.
- **External storage for state persistence.** Centralizes state outside GitHub; rejected for adding an external dependency and operational complexity.
- **Close old sync PRs and create new ones.** Avoids force-pushing; rejected because rotating PR and issue URLs breaks human workflow continuity.
- **Leave competing sync PRs open.** Avoids mutating existing branches; rejected because multiple open sync PRs create confusion and clutter.
- **Inline logic in `sync.yml`.** Avoids maintaining a separate action; rejected for poor maintainability and lack of reuse across workflows.

## References

- [Issue #121: Fix: Prevent duplicate sync PRs and issues](https://github.com/azure/osdu-spi/issues/121)
- [Issue #127: Fail closed when cleanup cannot read PR state](https://github.com/Azure/osdu-spi/issues/127)
- [Issue #128: Persist the full upstream SHA](https://github.com/Azure/osdu-spi/issues/128)
- [Issue #147: Persist filtered no-op sync state](https://github.com/Azure/osdu-spi/issues/147)
- [ADR-001: Three-Branch Strategy](001-three-branch-strategy.md)
- [ADR-020: Human-Required Labels](020-human-required-label-strategy.md)
- [ADR-023: Meta Commit Strategy](023-meta-commit-strategy-for-release-please.md)
- [ADR-029: GitHub App Authentication Strategy](029-github-app-authentication-strategy.md)

---

[← ADR-023](023-meta-commit-strategy-for-release-please.md) | :material-arrow-up: [Catalog](index.md) | [ADR-025 →](025-java-maven-build-architecture.md)
