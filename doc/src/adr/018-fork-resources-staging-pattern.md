# ADR-018: Fork-Resources Staging Pattern for Specialized Template Deployment

## Status

Accepted

## Context

Direct file sync (ADR-011, ADR-012) copies files to identical paths in template and fork, and `template-workflows/` deploys workflows to `.github/workflows/`. Neither mechanism handles path remapping, conditional creation, placeholder substitution, or staging directories that must not remain in forks.

Four resource groups require specialized deployment:

- **Issue templates:** Exist in forks without being overwritten by unrelated direct template syncs.
- **Copilot configuration:** Instructions and firewall settings deploy to `.github/`, and the firewall file also populates a repository variable.
- **Prompt files:** Copy into `.github/prompts/`.
- **Service-specific configuration:** `dependabot.yml`, `upstream-filter.yml`, and `CODEOWNERS` carry a `<service>` placeholder substituted at deployment, and `NOTICE-OSDU-SPI` is rendered from the fork's upstream URL and source headers.

## Decision

**`.github/fork-resources/` serves as a template-only staging directory for resources that require specialized deployment, placeholder substitution, or create-if-missing ownership.**

### Directory layout

```
Template Repository:
├── .github/
│   ├── fork-resources/              # Staging area (template only)
│   │   ├── CODEOWNERS               # → substituted to .github/CODEOWNERS
│   │   ├── CONTRIBUTING.md          # → copied to CONTRIBUTING.md
│   │   ├── ISSUE_TEMPLATE/          # → copied to .github/ISSUE_TEMPLATE/
│   │   ├── NOTICE-OSDU-SPI          # → rendered to NOTICE-OSDU-SPI (ADR-043)
│   │   ├── README.md                # → copied to README.md at initialization
│   │   ├── copilot-instructions.md  # → copied to .github/copilot-instructions.md
│   │   ├── copilot-firewall-config.json # → copied to .github/ + repository variable
│   │   ├── dependabot.yml           # → substituted to .github/dependabot.yml
│   │   ├── triage.prompt.md         # → copied to .github/prompts/
│   │   └── upstream-filter.yml      # → substituted to .github/upstream-filter.yml
│   └── sync-config.json             # Includes fork-resources in sync rules

Fork Repository (after deployment):
├── .github/
│   ├── ISSUE_TEMPLATE/              # Final location
│   ├── copilot-instructions.md     # Final location
│   ├── prompts/                     # Final location
│   └── (no fork-resources/)        # Staging area removed
```

### Deployment lifecycle

- **Sync detection:** `.github/fork-resources` is listed in `sync_rules.directories` with `sync_all: true`, so changes flow through normal template sync.
- **Initialization (`init-complete.yml`):** `init-helpers/deploy-fork-resources.sh` deploys each resource to its final location, sets the Copilot firewall repository variable from `copilot-firewall-config.json`, and deletes `.github/fork-resources/`.
- **Updates (`sync-template.yml`):** When `fork-resources` changes in the template, sync re-copies template-tracked resources (issue templates, Copilot instructions, Copilot firewall configuration, `dependabot.yml`, and `triage.prompt.md`) and deletes `.github/fork-resources/` again. Fork-owned resources follow the ownership rules below.
- **Staging invariant:** `.github/fork-resources/` exists only in the template repository, never in forks. Each resource type can define its own deployment step, and every deployment path removes the staging directory after processing.

### Placeholder substitution

Resources may include placeholders resolved during deployment:

| Resource | Substitution / rendering rule |
|---|---|
| `dependabot.yml` | Replaces `<service>` with the service slug derived from `UPSTREAM_REPO_URL` (the URL basename). |
| `upstream-filter.yml` | Sets `service` from the upstream `provider/<prefix>-azure` module at initialization, falling back to the `UPSTREAM_REPO_URL` basename because the module prefix can differ from the slug. |
| `CODEOWNERS` | Reads the `<service>` prefix from the fork's `provider/<prefix>-azure` tree (falling back to the filter's `service` key) and replaces `<owners>` from the `CODEOWNERS` repository variable. |
| `NOTICE-OSDU-SPI` | Rendered from `UPSTREAM_REPO_URL` and upstream source headers (ADR-043). |

`CODEOWNERS` has no default owner value: a single person as sole owner could not approve their own pull requests, so an unset `CODEOWNERS` repository variable leaves the file unplanted and `settings-apply.yml` reports the missing variable.

### Fork-owned resources

- **Create-if-missing planting:** `upstream-filter.yml`, `CODEOWNERS`, `CONTRIBUTING.md`, and `NOTICE-OSDU-SPI` deploy only when absent. Once planted, they belong to the fork and template sync never overwrites them.
- **Initialization replacements:** `CONTRIBUTING.md` is the exception at initialization, replacing the template's own contributing guide. `README.md` deploys only at initialization, replacing the template's README with a skeleton the fork fills in; the upstream filter strips upstream's README, leaving the fork as sole owner.
- **Backfill on sync:** A fork missing `CODEOWNERS` (with the `CODEOWNERS` variable set) or missing `NOTICE-OSDU-SPI` (with `UPSTREAM_REPO_URL` set) receives the file on the next sync run, even if the template did not change.

## Consequences

- Resources are maintained in `.github/fork-resources/` rather than at their final paths, adding indirection in the template repository.
- Each resource type requires its own deployment step, so logic for similar resources can diverge over time.
- A missed cleanup leaves `.github/fork-resources/` inside a fork.
- In exchange, template sync handles target remapping, service substitution, and create-if-missing fork ownership cleanly without leaking template files into forks.

## Alternatives Considered

- **Direct sync.** Needs no deployment script, but rejected because it overwrites issue templates on every sync and cannot remap target paths or substitute values.
- **Hardcoded deployment in workflows.** Avoids a staging directory convention, but rejected because every new resource type requires workflow changes.

## Related ADRs

- **ADR-011**: Configuration-Driven Template Synchronization (adds `fork-resources` to the sync rules)
- **ADR-012**: Template Update Propagation Strategy (redeploys resources during template sync)
- **ADR-038**: Upstream Filter Transform (consumer of `upstream-filter.yml`)
- **ADR-043**: Fork Source Attribution Notice (`NOTICE-OSDU-SPI`)

---

[← ADR-016](016-initialization-security-handling.md) | :material-arrow-up: [Catalog](index.md) | [ADR-019 →](019-cascade-monitor-pattern.md)
