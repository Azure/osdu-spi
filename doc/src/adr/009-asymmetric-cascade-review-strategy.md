# ADR-009: Asymmetric Cascade Review Strategy

## Status

Accepted (revised Apr 2026, see "Revision: Merge Method Enforcement" below)

## Context

The cascade workflow moves upstream changes through a three-branch hierarchy (ADR-001):

1. `fork_upstream` → `fork_integration`
2. `fork_integration` → `main`

With human-centric cascade triggering (ADR-019) and issue lifecycle tracking (ADR-022), upstream changes must be vetted before reaching production without adding manual gates where automation suffices.

- Upstream changes are external and can break the fork.
- `fork_integration` serves as the testing ground, while `main` is production and must stay stable.
- Manual cascade triggering gives explicit human control, conflict resolution requires human judgment, and issue tracking records review state.

A second constraint surfaced during production use: collapsing the human review gate and the merge-method choice into a single GitHub UI click created a structural failure mode. On the first cascade release PR on `osdu-spi-partition`, a reviewer clicked the UI's default Squash button. Squashing collapsed upstream commits into one new commit on `main` without git ancestry to `fork_upstream`, causing two failures:

1. `fork_upstream` was no longer an ancestor of `main`. Cascade Monitor's `git rev-list fork_integration..fork_upstream` graph check returned non-zero, so the monitor auto-dispatched cascade on every cron tick and created duplicate "Upstream Integration to Main" PRs for the same upstream SHA.
2. Subsequent cascades hit phantom merge conflicts on every file collapsed by the squash. Git could not reconcile `main`'s squash blob with `fork_upstream`'s individual commits because the merge-base reverted to before the squash.

A contributing factor was `required_linear_history` in the template's `.github/rulesets/default-branch.json`. That rule forbade merge commits in the GitHub UI regardless of repository settings, hid the merge-commit option, and left "Squash" as the sticky default.

## Decision

**Cascade uses an asymmetric two-stage review strategy: humans initiate integration and validate on `fork_integration`, while production merges to `main` require human PR approval paired with workflow-enforced merge-commit auto-merge.**

### Stage 1: Integration (`fork_upstream` → `fork_integration`)

Humans trigger integration after reviewing the upstream sync PR. Conflicts occur primarily at this boundary and require human judgment.

In `cascade.yml`, job `cascade-to-integration`:

1. Moves the tracking issue from `human-required` to `cascade-active`.
2. Merges `fork_upstream` into `fork_integration` with conflict detection (ADR-005).
3. Runs build, test, and lint on `fork_integration`.
4. On conflicts or validation failure, moves the issue to `cascade-blocked`, opens a failure issue with logs, and stops.

### Stage 2: Production (`fork_integration` → `main`)

In `cascade.yml`, job `cascade-to-main` runs only after integration succeeds with no conflicts:

- **Deduplication:** If an open `release/upstream-*` PR already carries `fork_integration`'s head, the job comments that PR on the tracking issue and stops.
- **PR creation:** Otherwise, it creates branch `release/upstream-<timestamp>` from `fork_integration` and opens a PR to `main` titled `⬆️ Upstream Integration to Main <sha>` with labels `upstream-sync,human-required`.
- **Auto-merge arming:** It arms auto-merge using the merge-commit method and comments on the tracking issue with the PR link. If arming auto-merge fails, the job logs a warning and continues so a human can merge manually.
- **Human gate:** A human approves the PR before merge; approval releases auto-merge.

### Revision: Merge Method Enforcement (Apr 2026)

This revision separates the human review gate from the merge-method choice and removes `required_linear_history` from `.github/rulesets/default-branch.json`.

- **Human gate:** Approving the PR, enforced by `required_approving_review_count: 1` (or higher) on `main`.
- **Merge method:** Workflow-enforced via `gh pr merge --auto --merge`, armed by `cascade-to-main` immediately after PR creation.

Auto-merge waits for the required approval and required status checks before firing. When it fires, it uses the merge-commit method armed by the workflow instead of the reviewer's sticky UI default. Approval has no dropdown of conflicting choices, eliminating the merge-method footgun while preserving human gating on production.

**Prerequisites:**

- `allow_auto_merge=true` and `allow_merge_commit=true` on the repository (set during init by `setup-fork-repo.sh`, set by `adopt-fork.yml` for adopted repositories, and maintained by the weekly Settings Apply run for older forks).
- `required_approving_review_count: 1` (or higher) on `main` via `.github/rulesets/default-branch.json`.
- No `required_linear_history` rule on `main` (it forbids merge commits and blocks auto-merge).

**Reversibility:** A human can disable auto-merge in the PR UI at any time and merge manually. The workflow sets the default path while humans retain override control.

## Consequences

- Every production change waits on human approval, slowing routine upstream updates and requiring review of both the sync PR and the production PR.
- External changes receive human review at entry and again before production, backed by validation logs and issue history.
- Workflow-armed auto-merge prevents accidental squash-merges and their downstream duplicate PRs and phantom conflicts without restricting feature-branch workflows.

## Alternatives Considered

- **Fully automated cascade (auto-merge both stages when clean).** Moves routine updates faster, but rejected as too risky for external changes reaching production.
- **Conditional auto-merge (auto-merge stage 2 based on diff size or scope).** Cuts review volume on small updates, but rejected because even clean changes require human oversight before production.
- **Reversed asymmetry (auto-merge stage 1, manual stage 2).** Rejected as backwards from a safety perspective.
- **Disable squash-merge repo-wide (Apr 2026 revision).** Blocks squash mistakes on release PRs, but rejected because it penalizes feature-branch development where squash-merge is appropriate.
- **Harden `cascade-monitor` to detect squash-merged release PRs (Apr 2026 revision).** Catches history breaks after the fact, but adds complexity to a stable safety-net workflow instead of preventing the mistake at the source. Re-evaluate only if recurrence proves prevention insufficient.

## Related

- [ADR-001: Three-Branch Fork Management Strategy](001-three-branch-strategy.md)
- [ADR-005: Automated Conflict Management Strategy](005-conflict-management.md)
- [ADR-019: Cascade Monitor Pattern](019-cascade-monitor-pattern.md) (Human-centric cascade triggering)
- [ADR-022: Issue Lifecycle Tracking Pattern](022-issue-lifecycle-tracking-pattern.md) (Integration with issue tracking)
- [Cascade Workflow](../workflows/cascade.md)

---

[← ADR-008](008-centralized-label-management.md) | :material-arrow-up: [Catalog](index.md) | [ADR-010 →](010-yaml-safe-shell-scripting.md)
