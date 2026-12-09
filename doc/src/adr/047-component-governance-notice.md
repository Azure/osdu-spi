# ADR-047: Component Governance Registration and Generated NOTICE

## Status

Accepted (2026-11-04)

## Context

Microsoft's open source compliance review of the service forks (ADO Feature 84645) identified two gaps:

1. **No Component Governance (CG) registration (P1).** None of the forks is registered with CG, so nothing tracks shipped components or raises license and security alerts.
2. **Stale dependency notices (B2, B3).** The `NOTICE` files in the forks are upstream's FOSSA output rather than an inventory of what our images contain. ADR-043 left `NOTICE` tracking upstream and reserved the filename for a generated notice.

Two platform constraints shape the design:

- **Azure DevOps and 1ES isolation.** CG detection does not run in GitHub Actions. Pipelines run in the OpenEnergyPlatform `OSDU-SPI` project via the Azure Pipelines GitHub App and extend the 1ES Official pipeline template. Under 1ES, a job's own steps run behind network isolation that blocks Maven Central and `ghcr.io`; the CG step injected by the template runs after isolation stops, after every other step in the job, and always registers a snapshot.
- **Repository contents differ from shipped images.** Each image ships one Spring Boot module (`core,azure` profiles), the Application Insights agent (added outside Maven), and an Azure Linux base. Meanwhile, the repository also contains other providers' modules, Python test suites, and upstream history. Module layouts, profiles, and test directories vary by fork, and CG cannot read GitHub repository variables, so per-fork inputs must live inside each repository.

## Decision

**Every service fork runs one template-owned Azure DevOps pipeline that registers what its image ships with Component Governance and generates `NOTICE` from that registration. Per-fork inputs live in a `componentGovernance` section of the fork-owned `.spi/service.yaml`, and the generated `NOTICE` becomes fork-owned.**

### One synced pipeline, per-fork inputs in the descriptor

- **Synced pipeline and scripts.** `.azuredevops/component-governance.yml` is synced to every fork through `sync-config.json` (identical across forks), backed by scripts in `.github/actions/component-governance/`. Each fork has its own pipeline definition in `OSDU-SPI` pointing at that file and linked to the ADME Service Tree ID so alerts route to the service's owners.
- **Descriptor schema (ADR-040).** Each fork configures registration in `.spi/service.yaml` under `componentGovernance`:

| Key | Required | Default / behavior |
|---|---|---|
| `upstream` | Yes | OSDU community project URL under `community.opengroup.org/osdu`. |
| `image` | No | Repository name (matching `Validation` when `SERVICE_NAME` is unset, since Azure DevOps cannot read GitHub variables). |
| `module` | No | Spring Boot module under `provider/*-azure`. |
| `profiles` | No | `core,azure` (ADR-035). |
| `ignoreDirectories` | No | Additional paths excluded from scanning. |

The acceptance resolver validates this section with the rest of the closed contract. Unknown keys, URLs outside `community.opengroup.org/osdu`, non-repository-relative paths, or an ignored directory containing the shipped module fail the run before registration.

### What is registered and when

The pipeline's steps only prepare inputs; nothing is built under 1ES network isolation.

- **Maven dependencies:** `MAVEN_ARGS` (`-P <profiles> -pl <module> -am` with the fork's Maven settings) scopes the CG Maven detector to the shipped module and its parents.
- **Container images:** `dockerImagesToScan` lists the images `Validation` published for the commit: the service image and, for forks with shared schemas, the loader image (ADR-042). Acceptance images are test tooling and are excluded.
- **Manually declared components (`cgmanifest.json`):** Registers everything no automated detector sees: the upstream commit of the newest generated upstream tree (ADR-038, where `Upstream-Sha` equals its last parent), every `Seeded-From` commit, and the Application Insights agent.
- **Triggers:** Runs on `v*` release tags and weekly on `main` (no CI or PR trigger; compliance is evaluated on `main`). Weekly runs also open or update the `NOTICE` refresh PR automatically.

### Nothing is registered without the published image

If Component Governance cannot pull an image, it only emits a warning and registers the snapshot without it, which falsely marks that image's alerts as fixed. To prevent this, a gate step verifies image publication before scanning and fails the job otherwise:

- **What counts as published:** A successful `Docker Push` from a push-triggered `Validation` run for that commit. Pull request runs do not count because they publish the merge commit.
- **How the gate checks GitHub:** Because the Azure Pipelines App cannot read the GitHub Actions API, the gate inspects check suites on `main` and refuses to run if there is an open PR whose source branch is `main`.
- **Commits that publish no image (e.g., template syncs):** A commit touching only files in `Validation`'s `paths-ignore` publishes no image and cannot change one. Once that push has settled, the gate scans its first parent's images instead.
- **When a push is settled:** It is older than a grace period (measured from the commit's first check suite on `main`, not the commit timestamp) and has no workflows still running. Checking active workflows matters because `Docker Push` often starts more than 10 minutes after a push, and one push can carry code commits beneath a documentation-only tip (causing `Validation` to publish the tip).
- **Token hygiene and escape hatch:** The gate uses the persisted App token and removes it before the scan step. Explicitly supplied images bypass the gate with a warning.

### Generating NOTICE from the same registration

A second job downloads the `NOTICE` generated by CG for the scan job's snapshot, lists every registered component lacking a notice entry, and fails if the scan could not process an image.

- **Why a second job is required:** The 1ES-injected CG step runs after all user steps in the scan job finish, so only a downstream job can read the new snapshot. CG is disabled on this second job through a 1ES per-job justification; otherwise its own scan would register an empty snapshot as the branch's production snapshot.
- **Automated refresh PRs:** Weekly runs on `main` (and manual runs with `openNoticePr`) commit the generated `NOTICE` to `chore/notice-refresh/<branch>` and open or update a draft pull request.
- **Safe, idempotent updates:** The job replaces only its own earlier refresh from an older commit or build (tracked via `Source-Commit` and `Build-Id` trailers) and pushes with a lease. If the branch already holds the identical `NOTICE` for the same commit, it pushes nothing so an unchanged `main` does not retrigger PR checks every week.
- **Full validation on merge:** The refresh commit skips no checks, and `NOTICE` is no longer in `Validation`'s push `paths-ignore`, so merging a refresh publishes a new image containing the updated file.

### NOTICE becomes fork-owned

Because the upstream filter preserves upstream's `NOTICE` (ADR-038), a future sync would overwrite the generated file. The first refresh PR in each fork therefore changes `NOTICE: keep` to `strip` in `.github/upstream-filter.yml`.

- That first PR touches an upstream-owned file and requires the `port` label.
- The next upstream sync drops `NOTICE` from `fork_upstream`, raising one modify/delete conflict during cascade, resolved by keeping the fork's file.
- From then on, the merge base lacks `NOTICE` and syncs never touch it (matching the fork-owned Azure trees).
- Silent deletion is impossible because service images copy `NOTICE` by name (ADR-043), so a missing file fails the image build.

## Consequences

### Positive

- Every fork registers using shared template code with fork-local inputs reviewed beside the code they describe.
- Registration reflects what actually ships: the module's Maven graph, container OS packages, the Application Insights agent, and upstream source commits.
- A missing image fails the pipeline instead of silently clearing alerts.
- `NOTICE` is generated directly from the compliance registration, and every missing entry is surfaced in the refresh PR.

### Negative

- The initial `NOTICE` is incomplete. On `osdu-spi-partition`, 46 of 231 shipped JARs have no entry (38 lack a ClearlyDefined definition; 6 are treated by CG as non-public, including OSDU libraries), the agent and 117 OS packages have no entries, and 15 entries are test-only components. A fork-owned supplement and completeness check against the built JAR remain follow-up work.
- Disabling CG on the `NOTICE` download job requires a 1ES policy exception.
- Forks are classified Non-Production in the 1ES Product Catalog, so alerts do not route to S360, and CG documents `NOTICE` generation for Non-Production repositories as unsupported (though it functions).
- Because the gate infers image publication from check suites, explicit image overrides or a registry pull failure after the gate can still register without verified image coverage (the `NOTICE` job reports the latter).
- Each fork requires a one-time setup outside the template: an Azure DevOps pipeline definition, queue authorization, and the initial `NOTICE` cutover PR.

### Neutral

- `NOTICE-OSDU-SPI` (ADR-043) is unchanged and continues to list the upstream project and copyright holders.
- `osdu-spi-core-lib-azure` ships no container image and is out of scope.

## Alternatives Considered

- **GitHub Actions only.** Rejected: the CG detection task and `NOTICE` API require Azure DevOps.
- **A pipeline outside 1ES.** Rejected: 1ES Official is the organization standard for production pipelines and supplies network isolation and SDL scanning; the post-isolation CG injection makes it workable without a proxy feed.
- **A CFS or Azure Artifacts feed for Maven under isolation.** Rejected: custom upstreams are npm-only, so the OSDU GitLab Maven registry cannot be proxied, and nothing needs Maven resolution under isolation.
- **Download `NOTICE` inside the scan job.** Rejected: the injected CG step runs after all user steps, so that job would read the previous snapshot.
- **Extend a pipeline template directly from `osdu-spi` instead of syncing a file.** Rejected: adds cross-repository pipeline authorization and version pinning to every fork; a synced file fits the existing template model (ADR-011).
- **Scan without the image-publication gate.** Rejected: proven to register snapshots without the container image (277 registrations and zero OS packages).
- **Use the `notice@0` Azure DevOps task.** Rejected: calls the same API and is not installed in the organization.
- **Strip `NOTICE` during template sync.** Rejected: would delete the dependency notice from every fork before a generated replacement exists.

---

[← ADR-046](046-fleet-release-bom.md) | :material-arrow-up: [Catalog](index.md)
