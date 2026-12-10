# ADR-043: Fork Source Attribution Notice

## Status

Accepted (2026-10-27)

## Context

Each service repository is a fork of an OSDU community project and carries its history, yet nothing in the repository declares that provenance. The root `NOTICE` is upstream's FOSSA output listing third-party dependencies. Because the filter classifies `NOTICE` as `keep` (ADR-038), any edit to it is overwritten by the next upstream sync. Stripping `NOTICE` would stop dependency notices from following upstream.

Attribution must reach every existing fork through template sync and every new fork through initialization. It must also survive into the container image, where upstream's `.dockerignore` excludes `**/*.md` and dotfiles.

## Decision

**Each fork carries a fork-owned `NOTICE-OSDU-SPI` at its root naming the upstream project, its URL, its license, and the copyright holders from its source headers. It is planted once (create-if-missing), and the fork owns it from then on.**

### Template and rendering

- **Template and generator.** `.github/fork-resources/NOTICE-OSDU-SPI` is the template. `fork_resources.py notice` fills the project name and source from `UPSTREAM_REPO_URL`.
- **Copyright extraction.** Holders come from `Copyright` lines in the first 20 lines of each tracked Java file outside `.github/` (which holds template fixtures during initialization).
- **Normalization and ordering.** Known spellings of one holder collapse to one name (Schlumberger and SLB print as SLB). Unrecognized holders stay as written and emit a warning. Holders print one per line, most files first, because several names contain commas.
- **Filename and placement.** The filename has no extension so upstream's `.dockerignore` admits it. It sits at the root beside `NOTICE` and `LICENSE`, pointing to them for dependency notices and the license text.

### Planting

- **New forks.** Initialization renders and plants `NOTICE-OSDU-SPI` alongside the other fork resources (ADR-018).
- **Existing forks.** Template sync plants the file when missing. A missing, plantable file counts as an update by itself, so a fork receives it on the next sync run whether or not the template changed.
- **Unrenderable forks.** A fork whose notice cannot be rendered (missing upstream URL, non-http/https URL, or no Java file with a copyright header) is left without it. Each sync run warns while the sync continues.
- **Fork ownership.** After planting, template sync never rewrites `NOTICE-OSDU-SPI`. Updating holders requires a pull request to the fork.

### In the image

- **Required license files.** The service, acceptance, and load images copy `LICENSE`, `NOTICE`, and `NOTICE-OSDU-SPI` to `/licenses/` by name. A fork missing any of the three fails its image build instead of publishing without it.
- **Agent notices.** The service image also copies the Application Insights agent's bundled license and notice files to `/licenses/applicationinsights-agent/`, extracted from the same checksummed JAR it runs (ADR-037).
- **Load image context.** The load image's sidecar `.dockerignore` admits `LICENSE`, `NOTICE`, and `NOTICE-OSDU-SPI`.

## Consequences

### Positive

- `NOTICE` keeps following upstream unchanged, and a later generated dependency notice can take that name without touching `NOTICE-OSDU-SPI`.
- New forks receive attribution at initialization with no manual step.
- Published images carry their notices, so an image consumer sees the source, license, and dependency notices directly.

### Negative

- The holder list is a snapshot from planting. Holders added upstream later reach the file only by manual edit.
- The plant rule lives in each fork's copy of `sync-template.yml`, so an existing fork plants the file one sync after the rule arrives.
- A fork whose notice could not be rendered cannot build images until the file is written by hand.

## Alternatives Considered

- **Append to `NOTICE`.** Rejected: the filter keeps upstream's file, so the next upstream sync drops the addition.
- **Strip `NOTICE` and own it in the fork.** Rejected: stops FOSSA dependency notices from following upstream.
- **Name the file `NOTICE-OSDU-SPI.md`.** Rejected: upstream's `.dockerignore` excludes `**/*.md`, preventing the image from copying it.
- **A fixed holder list in the template.** Rejected: holders differ per service (partition names The Open Group, storage names BP, and indexer-queue names two).
- **Regenerate on every sync.** Rejected: overwrites manual review edits in the fork, repeating the overwrite problem of `NOTICE`.

---

[← ADR-042](042-paired-loader-image.md) | :material-arrow-up: [Catalog](index.md)
