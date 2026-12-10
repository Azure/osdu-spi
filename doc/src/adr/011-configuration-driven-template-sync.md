# ADR-011: Configuration-Driven Template Synchronization

## Status

**Accepted** - 2025-10-01

## Context

The template repository pattern (ADR-003) leaves a bootstrap gap. Once forks are created from the template, workflow updates, security patches, and new features have no systematic path to existing repositories without manual edits or recreation.

Under a static template:

- Forks fall behind as the template evolves, with no automated delivery of workflow or security fixes.
- Repositories diverge from the template over time.
- Teams must track and apply template changes by hand.

A sync mechanism must declare exactly which files synchronize, separate template-management files from project-essential files, clean up template-specific content at initialization, and keep its rules inspectable.

## Decision

**`.github/sync-config.json` is the single source of truth declaring which template paths synchronize to forks, which are removed during initialization, and which are excluded.**

### Sync configuration schema

`.github/sync-config.json` contains three top-level sections (`sync_rules`, `exclusions`, and `cleanup_rules`):

| Section / key | Purpose |
|---|---|
| `sync_rules.directories` | Directories synced whole: `.github/actions`, `.github/fork-resources`, `build`, `.github/rulesets`, and `.github/scripts/settings-apply`. |
| `sync_rules.files` | Individual files synced: release-please config, `labels.json`, `security-on.json`, `security-patterns.txt`, and `.azuredevops/component-governance.yml` (ADR-047). A listed file removed from the template is also removed from forks. |
| `sync_rules.workflows.template_workflows` | Lists fork workflows stored under `.github/template-workflows/` and copied to `.github/workflows/` at initialization (ADR-015). `template_only` and `development_only` list template workflows that never reach forks. |
| `sync_rules.tracking_files` | `.github/.template-sync-commit`, which records the last synced template commit and is created automatically when missing. |
| `exclusions` | Paths never synced: `.github/copilot-instructions.md`, `.github/local-actions`, `.spi`, and `CODEOWNERS`. |
| `cleanup_rules` | Directories, files, and workflows removed during initialization, each paired with a `reason`. |

The excluded `CODEOWNERS` is the template's own root file. A fork's `.github/CODEOWNERS` is planted create-if-missing from `fork-resources` and stays fork-owned (ADR-018).

`.github/sync-config.json` itself is authoritative; this ADR does not mirror its full contents.

### Selective synchronization boundaries

Only infrastructure defined in `.github/sync-config.json` synchronizes. Project code, upstream content, and fork-owned files stay untouched. Template-only content (initialization workflows, template documentation, local actions) remains in the template and is removed from forks by `cleanup_rules`.

### Configuration-aware workflows

- `init-complete.yml` applies the configuration through the `sync-config-applier` local action and `init-helpers/deploy-fork-resources.sh`, copying synced content and executing `cleanup_rules`.
- `sync-template.yml` (the fork workflow, ADR-012) reads `.github/sync-config.json` from the template's `main` branch to determine which paths to diff and copy.
- `.github/.template-sync-commit` records the template commit each fork matches.

## Consequences

- `.github/sync-config.json` is an additional file to maintain and must exist before sync can run.
- Because the configuration file itself is synced, forks pick up rule changes automatically.
- Changes to sync scope and cleanup rules are versioned and reviewable in git.

## Alternatives Considered

- **Manual sync documentation.** Requires no sync automation, but rejected because instructions are rarely followed and prone to error.
- **Git subtree or submodule for the template.** Tracks template history natively, but rejected because it cannot sync selectively and adds user-facing git complexity.
- **Hardcoded sync lists in workflows.** Avoids a separate config file, but rejected because there is no single place to document why each path is synced.
- **External sync service.** Decouples sync from repository workflows, but rejected because it adds extra infrastructure and an external dependency.

## Related ADRs

- **ADR-003**: Template Repository Pattern for Self-Configuration (updated by this decision)
- **ADR-006**: Two-Workflow Initialization Pattern (enhanced by sync configuration)
- **ADR-012**: Template Update Propagation Strategy (depends on this configuration system)
- **ADR-015**: Template-Workflows Separation Pattern (defines the `template_workflows` list)
- **ADR-018**: Fork-Resources Staging Pattern (defines the `fork-resources` directory)

---

[← ADR-010](010-yaml-safe-shell-scripting.md) | :material-arrow-up: [Catalog](index.md) | [ADR-012 →](012-template-update-propagation-strategy.md)
