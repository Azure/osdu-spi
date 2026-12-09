# ADR-026: Dependabot Security Update Strategy

## Status

**Accepted** - 2025-10-01
**Updated** - 2025-10-24 (Separation of Concerns Architecture)
**Updated** - 2025-10-28 (Removed pip/doc from template to prevent fork caching issues)
**Updated** - 2025-12-19 (Changed Maven schedule from weekly to daily for faster rebasing)
**Updated** - 2026-09-11 (Initialization closes PRs from the inherited template configuration; docker limited to digest and patch updates)
**Updated** - 2026-09-15 (Maven directories restricted to fork-owned Azure paths; shared code arrives through the upstream sync, per ADR-038)
**Updated** - 2026-09-15 (A bump that edits an upstream-owned pom is closed by the validation workflow; groups removed; weekly schedule; no issue on a failed build)

## Context

Forks of OSDU services need prompt, validated dependency updates that preserve compatibility with upstream. The engineering system (workflows, actions, and the service Dockerfile) lives in the template (`azure/osdu-spi`) and reaches forks through template sync (`sync-template.yml`). Letting a fork's own Dependabot scan `.github` produced duplicate PRs and an initialization race while a new fork briefly inherited the template's `.github/dependabot.yml` before `deploy-fork-resources.sh` replaced it.

## Decision

**Dependabot scanning is split by ownership: the template scans `.github` and `build/` and propagates platform updates via `sync-template.yml`, while forks scan only fork-owned Azure Maven POMs for ungrouped patch updates validated by `dependabot-validation.yml`.**

### Ownership split

- **Template owns the engineering system.** `.github/dependabot.yml` in `azure/osdu-spi` scans GitHub Actions under `/.github` and base images in `/build`.
- **Forks own application dependencies.** `.github/fork-resources/dependabot.yml` (deployed to `.github/dependabot.yml`) scans Maven only.
- **Template sync carries platform updates.** Action and Dockerfile bumps merged in the template reach forks through `sync-template.yml`, never through a fork's Dependabot.
- **Conservative fork policy.** Fork Maven updates are patch-only and ungrouped; build tooling is pinned by hand.

### Template configuration

`.github/dependabot.yml` defines two ecosystems, both targeting `main` with the `dependencies` label and a limit of 5 open PRs:

| Ecosystem | Directory | Schedule | Update scope | Grouping / Cooldown |
|---|---|---|---|---|
| `github-actions` | `/.github` | Daily at 08:00 | Minor and patch | All actions grouped; 7-day cooldown |
| `docker` | `/build` | Daily at 08:30 | Digest and patch | Grouped |

- **Dockerfile scope ([ADR-037](037-engineering-system-owns-service-dockerfile.md)).** The `docker` ecosystem updates base images in template-owned Dockerfiles. Major and minor base-image changes (the Java release) and the App Insights agent (an `ADD` with a checksum rather than `FROM`) stay manual.
- **No `pip` ecosystem for `doc/`.** A new fork inherits `.github/dependabot.yml` until `deploy-fork-resources.sh` replaces it, and Dependabot caches the ecosystem list. A `doc/` entry caused forks to fail on a directory they do not have.
- **Initialization cleanup.** Dependabot evaluates the inherited template file starting with the initial commit and can open PRs against `build/` or `.github` that it never revisits after the swap. Once the fork configuration lands, `init-complete.yml` closes every open Dependabot PR outside the fork's `maven` ecosystem.

### Fork configuration

`.github/fork-resources/dependabot.yml` (deployed to `.github/dependabot.yml`) defines one `maven` ecosystem targeting `main` with the `dependencies` label, running weekly on Monday at 09:00:

- **Directories:** `/provider/*-azure` and `/testing/*-test-azure`. Shared code (`/`, `/*-core`, `/*-acceptance-test`, `/testing`, `/testing/*-test-core`) is upstream-owned and arrives through upstream sync ([ADR-038](038-upstream-filter-transform.md)).
- **Version scope:** Minor and major updates are ignored for every dependency.
- **Ignored build tooling:** JaCoCo, git-commit-id, Lombok, Maven plugins, and the Spring Boot Maven plugin.
- **No groups:** A grouped PR that reaches an upstream-owned POM is closed whole, which would discard its fork-owned bumps as well.

### Validation, upstream-owned POM guard, and auto-rebase

- **Validation workflow (`.github/template-workflows/dependabot-validation.yml`).** Runs on PRs from `dependabot[bot]` against `main`, `fork_integration`, and `fork_upstream`, skipping `.github` and documentation paths.
- **Only fork-owned bumps merge.** Maven writes an inherited version where it is declared, so a bump seen from an Azure POM can land in the root `pom.xml` or `testing/pom.xml`. Using the same action as the [ADR-038](038-upstream-filter-transform.md) check in `validate.yml`, `dependabot-validation.yml` lists modified upstream-owned files and closes the PR with a comment when any are present. Dependabot does not reopen a closed version; shared-code CVEs stay visible in the Security tab and are fixed upstream.
- **Build checks and human merge.** Remaining PRs run the Java project build and a validate-only Docker build. A failed build reports on the PR checks alongside code-owner review; no issue is opened. There is no auto-approve and no auto-merge; a human merges every Dependabot PR.
- **Auto-rebase.** Dependabot rebases open PRs on the scheduled check, on conflict with the target branch, and when a closed PR is reopened. Commenting `@dependabot rebase` forces an immediate rebase. Because fork PRs touch only Azure POMs and rarely conflict, the fork schedule is weekly.

### Update flow

```
Template (azure/osdu-spi):
  08:00 → Dependabot scans /.github, opens a grouped actions PR
  08:30 → Dependabot scans /build, opens a base-image PR
         → platform team merges
  next sync-template run → PR in every fork with the updated workflows/Dockerfile

Fork (service repository):
  Monday 09:00 → Dependabot scans the Azure poms, opens one patch PR per dependency
         → dependabot-validation closes a PR that edits an upstream-owned pom
         → otherwise builds and validates the image; the result is the PR's check
         → human reviews and merges
```

## Consequences

### Positive

- Eliminates duplicate `.github` and Dockerfile PRs across forks and cleans up inherited template PRs during initialization.
- Keeps upstream-owned POMs untouched by fork Dependabot runs while validating every fork-owned Maven patch with Java and Docker builds.

### Negative

- Forks depend on the template for every workflow, action, and base-image update.
- Automated PRs still require human review time, and a patch update can conflict with a fork's local modifications.
- Minor and major upgrades, Java release changes, App Insights agent bumps, and build-tooling upgrades must be scheduled by hand.
- Shared-code CVEs remain open in the Security tab until fixed upstream and delivered by upstream sync.

## Alternatives Considered

- **Disable Dependabot.** Eliminates PR noise; rejected because it leaves security fixes to manual monitoring.
- **Allow minor and major updates.** Automates larger upgrades; rejected because breaking changes broke compatibility with upstream OSDU too often.
- **Security-only updates.** Minimizes PR volume; rejected because deferring routine patches accumulates technical debt.

## References

- [ADR-002: GitHub Actions-Based Automation Architecture](002-github-actions-automation.md)
- [ADR-016: Initialization Security Handling](016-initialization-security-handling.md)
- [ADR-025: Java/Maven Build Architecture](025-java-maven-build-architecture.md)
- [ADR-037: Engineering System Owns Service Dockerfile](037-engineering-system-owns-service-dockerfile.md)
- [ADR-038: Upstream Filter Transform](038-upstream-filter-transform.md)
- [GitHub Dependabot Documentation](https://docs.github.com/en/code-security/dependabot)
- [GitHub Security Advisories](https://github.com/advisories)
- [Maven Dependency Management](https://maven.apache.org/guides/introduction/introduction-to-dependency-mechanism.html)

---

[← ADR-025](025-java-maven-build-architecture.md) | :material-arrow-up: [Catalog](index.md) | [ADR-027 →](027-documentation-generation-strategy.md)
