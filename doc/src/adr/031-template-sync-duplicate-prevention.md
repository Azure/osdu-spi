# ADR-031: Template Sync Duplicate Prevention Pattern

## Status

Accepted

## Context

The daily template sync workflow (`sync-template.yml`) opened a new PR every day whenever template changes existed and an earlier PR remained unreviewed. In production forks, this produced 6+ open template-sync PRs simultaneously (for example, PRs #12-18 in `danielscholl-osdu/workflow`), causing stale branch buildup, notification fatigue, and ambiguity over which PR carried the latest changes.

[ADR-024](024-sync-workflow-duplicate-prevention-architecture.md) solved this problem for upstream sync with the `sync-state-manager` action. Template sync needs the same duplicate prevention pattern, but tracks only open PRs targeting `main`, without upstream SHAs, tracking issues, or cascade coordination.

## Decision

**`sync-template.yml` prevents duplicate template-sync PRs through inline label-based detection (`template-sync`), in-place branch reuse, and split create/update `gh` CLI steps, maintaining at most one active template-sync PR per fork.**

### Label tracking and decision matrix

The `template-sync` label is added to `.github/labels.json`:

```json
{
  "name": "template-sync",
  "description": "Template repository synchronization",
  "color": "0e8a16"
}
```

When updates exist, `sync-template.yml` queries GitHub for open PRs carrying the `template-sync` label against `main` and applies the same decision matrix as upstream sync:

| Existing PR | Template Changed | Action |
|---|---|---|
| No | Yes | Create new PR |
| Yes | No | No action needed |
| Yes | Yes | Update existing branch/PR |
| No | No | No action needed |

```yaml
- name: Detect existing template sync PRs
  id: detect-existing
  if: steps.check-updates.outputs.has_updates == 'true'
  env:
    GITHUB_TOKEN: ${{ steps.app-token.outputs.token }}
  run: |
    echo "Detecting existing template sync PRs..."

    # Query for open PRs with template-sync label targeting main branch
    EXISTING_PR=$(gh pr list \
      --state open \
      --label "template-sync" \
      --base main \
      --json number,headRefName \
      --jq '.[0]')

    if [ -n "$EXISTING_PR" ] && [ "$EXISTING_PR" != "null" ]; then
      PR_NUMBER=$(echo "$EXISTING_PR" | jq -r '.number')
      PR_BRANCH=$(echo "$EXISTING_PR" | jq -r '.headRefName')
      echo "has_existing_pr=true" >> $GITHUB_OUTPUT
      echo "existing_pr_number=$PR_NUMBER" >> $GITHUB_OUTPUT
      echo "existing_pr_branch=$PR_BRANCH" >> $GITHUB_OUTPUT
    else
      echo "has_existing_pr=false" >> $GITHUB_OUTPUT
    fi
```

### Branch reuse and PR updates

- **Existing PR found:** fetch `existing_pr_branch`, reset hard to `refs/heads/main`, and force-push the new template changes.
- **No PR found:** create a timestamped branch `template-sync/YYYYMMDD-HHMMSS` from `refs/heads/main`.

```yaml
- name: Create or update template sync branch
  if: steps.check-updates.outputs.has_updates == 'true'
  run: |
    if [ "${{ steps.detect-existing.outputs.has_existing_pr }}" = "true" ]; then
      # Reuse existing branch
      SYNC_BRANCH="${{ steps.detect-existing.outputs.existing_pr_branch }}"
      git fetch origin $SYNC_BRANCH
      git checkout -b $SYNC_BRANCH origin/$SYNC_BRANCH
      git reset --hard refs/heads/main
    else
      # Create new sync branch with timestamp
      DATE_SUFFIX=$(date +%Y%m%d-%H%M%S)
      SYNC_BRANCH="template-sync/${DATE_SUFFIX}"
      git checkout -b $SYNC_BRANCH refs/heads/main
    fi

    echo "SYNC_BRANCH=$SYNC_BRANCH" >> $GITHUB_ENV
```

PR creation originally went through a `create-enhanced-pr` action that also generated an AI-written description; #162 removed that action ([ADR-014](014-ai-enhanced-development-workflow.md)), so both paths call `gh` directly with a body computed from the diff:

```yaml
- name: Create new template sync PR
  if: steps.check-updates.outputs.has_updates == 'true' &&
      env.has_changes == 'true' &&
      steps.detect-existing.outputs.has_existing_pr == 'false'
  id: create-pr
  # gh pr create --body-file with the template-sync label; see sync-template.yml

- name: Update existing template sync PR
  if: steps.check-updates.outputs.has_updates == 'true' &&
      env.has_changes == 'true' &&
      steps.detect-existing.outputs.has_existing_pr == 'true'
  id: update-pr
  # gh pr edit --title/--body-file, then gh pr comment; see sync-template.yml
```

When updating an existing PR, the workflow:

- Force-pushes new commits to the existing branch.
- Updates the PR title to `chore(template-sync): sync template updates (updated YYYY-MM-DD)`; the conventional prefix stays first because the semantic PR check reads the type from it.
- Regenerates the PR description with all current changes.
- Posts a comment recording the new template commit and update time.

### Comparison with ADR-024

| Aspect | Upstream Sync (ADR-024) | Template Sync (ADR-031) |
|---|---|---|
| **Pattern** | Duplicate prevention via state management | Same pattern |
| **Implementation** | Dedicated action (`sync-state-manager`) | Inline detection logic |
| **Label** | `upstream-sync` | `template-sync` |
| **Base Branch** | `fork_upstream` | `main` |
| **State Tracking** | Full-SHA issue marker + PR/issue labels | PR detection only |
| **Complexity** | Higher (cascade coordination) | Lower (PR-only) |
| **Reusability** | Action reusable by other workflows | Workflow-specific logic |

## Consequences

### Positive

- Keeps at most one open `template-sync` PR per fork, preventing stale branch accumulation, duplicate notifications, and reviewer confusion.
- Stays self-contained inside `sync-template.yml` without external scripts or tracking issues.

### Negative

- Inline detection is a simplified copy of what `sync-state-manager` does for upstream sync, so the two implementations can drift apart and each workflow manages its own state.
- Resetting the reused branch to `refs/heads/main` and force-pushing overwrites any manual commits pushed directly to an open template-sync branch.

## Alternatives Considered

- **Reuse `sync-state-manager` ([ADR-024](024-sync-workflow-duplicate-prevention-architecture.md)).** Keeps duplicate-prevention logic in one shared action; rejected because `sync-state-manager` carries upstream SHA tracking, tracking issue lifecycle management, and `fork_upstream` cascade coordination that template sync does not use.

## References

- [ADR-024: Sync Workflow Duplicate Prevention Architecture](024-sync-workflow-duplicate-prevention-architecture.md)
- [ADR-014: AI-Enhanced Development Workflow](014-ai-enhanced-development-workflow.md)
- [ADR-012: Template Update Propagation Strategy](012-template-update-propagation-strategy.md)
- [ADR-011: Configuration-Driven Template Synchronization](011-configuration-driven-template-sync.md)

---

[← ADR-030](030-codeql-summary-job-pattern.md) | :material-arrow-up: [Catalog](index.md)
