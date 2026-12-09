# ADR-046: Fleet Release and Bill of Materials

## Status

Accepted (2026-11-04), amended 2026-12-01

## Context

Each service fork releases independently through `release-please`, and nothing records which fork versions shipped together. ADME needs that record as a bill of materials (BOM).

Tags and correlation metadata do not reliably identify release contents. Version tags can be moved; before the release retag read the release commit, a release created on a later push could pair a version tag with images built from another commit. The correlation tag on a fork release reads the live upstream head at release time, so it cannot establish which upstream commit the release contains. Dates and commits alone also give operators no single version number to name a tested set.

## Decision

**A fleet release is a `fleet-YYYY.MM.DD` release in `osdu-spi` with `bom.json` attached, built by the dispatched `fleet-release.yml` workflow from each fork's latest release. Service versions stay whatever `release-please` gave each fork, except at a milestone, where every repository takes the same new major version.**

### Bill of materials contents

- **Forks.** Read from the `forks:` list in `osdu-spi-stack` (ADR-045). A fork with no release or not ready is recorded with null fields and an `excluded` reason, so one fork never holds the marker back.
- **Readiness.** Checked against a template target frozen at dispatch. The effective target is the newest `osdu-spi` commit at or before it touching a path `sync-config.json` syncs, because docs-only template commits never produce a sync. A fork is ready when `.github/.template-sync-commit` at its release tag contains the effective target.
- **Images.** Recorded by digest for the service image and, when present, its `-acceptance` and `-load` images, read at the version tag. A fork whose version tag does not point at the image built from its release commit is excluded.
- **`upstreamSha`.** Read from the nearest generated commit on the release tag's first-parent history carrying an `Upstream-Sha` trailer. If that nearest step brings in generated commits with more than one distinct value, the run fails.
- **`toolchain`.** A neutral map of the pins found in the build files at the tag, so other archetypes (ADR-044) add keys rather than schema fields.
- **Scope boundary.** The BOM records what was released and which stack version was current. It does not record what any environment runs, because the stack deploys each fork's `main-snapshot` digest rather than its release tag.

### Milestone versioning and SBOMs

- **Milestone cut.** Follows an OSDU release freeze. The forks, `osdu-spi`, and `osdu-spi-stack` release `X.0.0`, where `X` is one more than the highest major any of them has released. A fleet release then records the set, and a release notes page describes it.
- **Setting the shared version.** Each repository sets the version with a `Release-As` footer on one commit, never in synced config. The footer is not synced and stops applying once that release is cut. `osdu-spi-stack` uses its own `release-as` config key and removes it after the release.
- **Between milestones.** Each repository releases independently, so versions diverge. A breaking change moves that service alone to its next major.
- **Late-joining forks.** A fork joining between milestones releases at the current milestone's major, set with the same `Release-As` footer.
- **SBOMs.** Milestone SBOMs are generated from the released images by digest, list components only, and carry no vulnerability findings. They live beside the release notes page until `fleet-release.yml` can attach them when creating the release.

### Publishing

- **Build before publish.** `fleet-release.yml` builds the entire BOM before publishing.
- **Idempotency and immutability.** A release that already exists with an identical `bom.json` is a no-op; any difference fails the run. A fleet release is never edited, deleted, or marked latest.

## Consequences

### Positive

- A fork added to `osdu-spi-stack`'s `forks:` list appears in the next BOM with no edit.
- ADME reads one immutable file per fleet release.

### Negative

- `upstreamRepository` requires the release app to read each fork's `UPSTREAM_REPO_URL` variable; without that it is null.
- `stack` records the stack's latest release when the BOM is built, so a backdated BOM records the stack version current at build time.
- A private `-acceptance` or `-load` package reads as absent and is not recorded.
- A milestone's major bump does not by itself mark a breaking change in a given service; its release notes carry that.
- Each milestone requires a pull request and a release pull request, each approved, in every repository.
- Breaking changes between milestones consume major numbers, so milestone numbers can skip.

## Alternatives Considered

- **`release-as` through template sync.** Rejected: forces the template's own release, stays until removed, misses forks onboarded later, and the next scheduled sync can overtake the cleanup.
- **Independent versions only, with the date as the milestone name.** Rejected: the date is recorded either way, but it is not a version anyone can request.
- **Keep every service on one version at all times.** Rejected: a fix to one service would release all of them.
- **Require the exact template head.** Rejected: readiness never clears after a docs-only template commit.
- **Record version tags instead of digests.** Rejected: tags can be moved.

---
