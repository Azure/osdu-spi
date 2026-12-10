# ADR-012: Template Update Propagation Strategy

## Status

**Accepted** - 2025-10-01

## Context

Configuration-driven synchronization (ADR-011) defines *what* syncs from the template. Forks still need a propagation mechanism defining *how* and *when* template updates arrive.

The mechanism must satisfy five requirements:

- Template improvements reach forks without manual intervention.
- Updates touch only template infrastructure, never project-specific content.
- Teams see the exact changed files and template commits behind each update.
- Updates pass pull request review before being applied.
- Each fork records the template commit it matches.

Three problems shape the design: bootstrapping existing forks into sync, detecting relevant template changes, and scheduling delivery.

## Decision

**Every fork pulls template updates through `sync-template.yml`, a dedicated workflow copied from `.github/template-workflows/` that opens or updates one pull request against `main`.**

### Two-repository ownership

- **Template repository:** Source of truth for infrastructure improvements and template management.
- **Fork repositories:** Receive production automation and pull updates through `sync-template.yml`.

### Triggers, PR format, and issue creation

- **Triggers:** Daily at 08:00 UTC (`cron: '0 8 * * *'`) and `workflow_dispatch`.
- **Scope:** Only paths defined in the template's `.github/sync-config.json` (ADR-011).
- **Pull request output:** Opens or updates a PR against `main` titled `chore(template-sync): sync template updates <date>` with label `template-sync`. The conventional prefix satisfies validation PR title gates. The PR body is computed from git, listing changed files and the template commit range (ADR-023 removed generated descriptions).
- **Issues:** Routine template updates open no tracking issue. The workflow creates an issue only when `labels.json` changes (labeled `human-required,template-sync`, because labels do not sync automatically per ADR-008) or when a run fails (labeled `template-sync-failed`).

### Change detection and propagation

1. Fetches the template's `main` branch, reads `.github/.template-sync-commit` for the last synced commit, and loads the template's `sync-config.json`.
2. Diffs configured directories, files, and `template_workflows` between the last synced commit and template `main`.
3. Replaces changed directories from the template, copies changed files, writes changed `template-workflows/*.yml` files to `.github/workflows/`, and redeploys `fork-resources` to their final locations (ADR-018).
4. Updates `.github/.template-sync-commit` to the new template commit in the same commit.

### Bootstrap strategy

Because `sync-template.yml` is listed in `template_workflows`, initialization copies it into every new fork and subsequent runs can update the workflow itself.

For repositories that predate `.github/.template-sync-commit`, the "Check for template updates" step in `sync-template.yml` auto-bootstraps. When `.github/.template-sync-commit` is missing or empty, it selects the earliest template commit touching `.github/` as baseline (falling back to the first template commit). It writes the tracking file immediately and opens a first PR covering every template change since that baseline.

### Duplicate prevention

Following the upstream sync pattern (ADR-024), `sync-template.yml` keeps at most one open template-sync PR (details in ADR-031). It looks for an open PR labeled `template-sync` targeting `main`. If one exists and the template has advanced, it force-pushes the existing branch, retitles the PR with `(updated <date>)`, and comments with the new commit range.

| Existing PR | Template changed | Action |
|---|---|---|
| No | Yes | Create new PR |
| Yes | No | No action |
| Yes | Yes | Update existing branch/PR |
| No | No | No action |

## Consequences

- Forks receive a PR whenever configured template paths change, creating ongoing review load.
- Template changes can conflict with local modifications to synced paths; the PR surfaces conflicts before merge.
- Forks depend on the template repository remaining reachable.
- Daily scheduling adds up to 24 hours of propagation delay unless triggered manually via `workflow_dispatch`.

## Alternatives Considered

- **Push-based updates from the template.** Delivers updates immediately on merge, but rejected because it requires write access to every fork.
- **Manual update process.** Needs no sync workflow, but rejected because it relies on teams remembering to apply updates.
- **Webhook-based real-time updates.** Removes schedule delay, but rejected due to setup complexity and PR spam risk; a daily schedule is predictable.
- **Git submodule for template infrastructure.** Pins template revisions natively, but rejected because submodules cannot sync selectively.

## Related ADRs

- **ADR-011**: Configuration-Driven Template Synchronization (provides the foundation for this strategy)
- **ADR-015**: Template-Workflows Separation Pattern (defines where fork workflows live)
- **ADR-018**: Fork-Resources Staging Pattern (specialized deployment during sync)
- **ADR-023**: Meta-Commit Strategy (PR bodies computed from git)
- **ADR-031**: Template Sync Duplicate Prevention Pattern (prevents duplicate template-sync PRs)
- **ADR-024**: Sync Workflow Duplicate Prevention Architecture (upstream sync pattern that inspired ADR-031)
- **ADR-003**: Template Repository Pattern (original template architecture, extended by this decision)

---

[← ADR-011](011-configuration-driven-template-sync.md) | :material-arrow-up: [Catalog](index.md) | [ADR-013 →](013-reusable-github-actions-pattern.md)
