# ADR-038: Upstream Filter Transform and One-Time Azure Seeding

## Status

Accepted (2026-08-25); amended 2026-10-13 with the optional `fork_owned` list

## Context

Upstream OSDU service repositories carry shared service code alongside implementations for several cloud providers. Azure forks need the shared code and the Azure implementation, not the AWS, Google Cloud, or IBM providers, `<svc>-core-plus`, upstream's `devops/` pipelines, or other providers' test suites.

On the `osdu-spi-partition` reference fork, a working prototype against the upstream tip measured that surplus at 274 of 421 files (65%). Azure SPI never builds or ships that code, yet Dependabot opens CVE PRs against it, CodeQL and Trivy scan it, and every cascade PR forces reviewers through diffs for unowned providers. `-P core,azure` (ADR-035) stops building those modules, but leaves them in the tree.

Upstream also plans to remove its Azure implementations (`provider/<svc>-azure` and `testing/<svc>-test-azure`), transferring ownership to us. A verbatim mirror would faithfully propagate that deletion into our forks.

Deleting unwanted paths while continuing to merge does not work. `git merge -X theirs` leaves modify/delete conflicts unresolved whenever upstream edits a deleted path, repeating the failure on every future sync as the merge base advances. Running `git add -A` to clear the conflict silently restores the deleted upstream files.

One property of the branch model makes a clean replacement safe. In the unmodified three-branch setup, `fork_upstream` is a byte-for-byte upstream mirror written only by `sync.yml` and read only by `cascade.yml`, so nothing depends on how its commits are produced.

## Decision

**Keep receiving upstream changes to shared OSDU code, strip other cloud providers' code from `fork_upstream`, and take permanent ownership of the Azure implementation before upstream deletes it.**

The three-branch topology (ADR-001) divides that work:

```text
Upstream OSDU repository
        |
        |  sync: copy shared code, drop provider implementations,
        |        inject references to the fork-owned Azure modules
        v
fork_upstream        (shared code, Azure references, no Azure source)
        |
        |  cascade: merge with fork-owned Azure source,
        |           stamp Azure parent versions
        v
fork_integration     (shared code + Azure source)
        |
        |  normal release PR
        v
main                 (shared code + Azure source)
```

The branch topology and release flow stay unchanged. Sync generates `fork_upstream`, and cascade adds one step to stamp Azure parent versions after merging.

### Three ownership categories

| Category | Source of truth | Contents |
| --- | --- | --- |
| Upstream-owned | Regenerated into `fork_upstream` from the upstream tip on every sync | `<svc>-core`, `<svc>-acceptance-test`, `testing/<svc>-test-core`, `pom.xml`, `testing/pom.xml`, `docs`, `NOTICE`, `LICENSE`, `.mvn` |
| Removed | Excluded from the generated branch, never on `fork_upstream` | Non-Azure providers, `<svc>-core-plus`, all of `devops/`, non-Azure `testing/` modules, `.gitlab-ci.yml` |
| Fork-owned | Seeded once at init, then maintained through normal PRs on `fork_integration` and `main` | `provider/<svc>-azure`, `testing/<svc>-test-azure`, `.github/`, `build/` |

- **Custom layouts via `fork_owned`.** By default, the Azure trees derive from the config's `service` key. A service with a different layout (such as a non-Maven test suite under `testing/` or top-level Azure modules) lists its trees in the optional `fork_owned` key. Seeding, stamping, survival assertions, Dependabot Maven directories, `CODEOWNERS` ownership lines, and the `CONTRIBUTING.md` ownership row all follow that list; the engine README defines the contract.
- **No new merge machinery.** Fork ownership works the same way `.github/` and `build/` survive every cascade. A three-way merge touches only paths that differ between the merge base and either side, so any path absent from both the merge base and `fork_upstream` stays untouched. New forks get this from day one, existing forks get it from the first post-cutover merge base onward, and upstream's eventual Azure deletion becomes a non-event.

### Generate `fork_upstream` instead of merging into it

Each sync builds the reduced tree directly rather than merging the full upstream tree. Core-only forks of these same upstream services already prove this generated-branch pattern in production; this ADR adapts it to preserve fork-owned Azure implementations.

Sync extracts the verbatim upstream tip to a scratch directory, runs the filter, and writes a commit on `fork_upstream` through a scratch index. The workflow checkout never leaves `main` (where the engine and per-service config live), and the branch advances by ref update:

```
GIT_INDEX_FILE=$SCRATCH git read-tree upstream/$DEFAULT_BRANCH
GIT_INDEX_FILE=$SCRATCH git checkout-index -a -f --prefix=$GEN/
upstream-filter --config .github/upstream-filter.yml --checkout $GEN   # exit 2 = halt
GIT_INDEX_FILE=$SCRATCH git -C $GEN --git-dir=$REPO/.git add -A --force
TREE=$(GIT_INDEX_FILE=$SCRATCH git write-tree)
git commit-tree $TREE -p fork_upstream -p $UPSTREAM_SHA
```

- **Exact file extraction.** `checkout-index` materializes every tracked file byte for byte. Unlike `git archive`, it ignores upstream `export-ignore` and `export-subst` attributes that could drop or rewrite files before filtering.
- **Conflict-free serialization.** Nothing is textually merged, so modify/delete conflicts cannot occur. The scratch index starts from the upstream tip's tree, and `add -A` reconciles it to the filtered directory, deletions included. Staging everything is safe because no merge is in progress (unlike `git add -A` during a conflicted merge).
- **Merge-shaped provenance.** Each generated commit has the previous `fork_upstream` tip as its first parent and the upstream tip as its second, preserving `git log`, `git blame`, contributor attribution, the changelog, and the meta commit (ADR-023). Every commit carries `Upstream-Sha` and `Filter-Rev` trailers (encoding engine version and effective per-service config) so any generated tree is exactly reproducible.

### The filter halts rather than guesses

- **Wholesale exclusions.** The entire `provider/` tree is excluded from `fork_upstream`: the configured Azure provider is fork-owned and seeded separately, while every other provider is discarded automatically. All of `devops/` is excluded the same way.
- **Entry-by-entry classification.** Everything else is classified in `.github/upstream-filter.yml`: top-level entries, each `testing/` module, each root pom `<profile>`, and each module under `.fossa.yml`'s `analyze.modules` key. The Azure module entry in `.fossa.yml` is dropped rather than injected because forks strip `.gitlab-ci.yml` and run no FOSSA analysis, avoiding an unused fork-maintained block.
- **Fail-closed on unknowns.** Any entry not named in the config causes **exit 2**, failing the sync and opening a `sync-failed,human-required` issue so a new shared module is never silently deleted.
- **Three-way verification.** Every run executes three checks. A **negative** check ensures no stripped provider, profile, or FOSSA module survives. A **positive** check verifies `expected_kept` paths still exist, failing loud on upstream renames instead of producing an empty diff. A non-mutating classification re-run acts as a new-module alarm.

### Maven adjustments during sync and cascade

Removing directories and splitting ownership leave dangling pom references. Three adjustments repair them where the affected files live.

**During sync**, in upstream-owned poms of the generated tree:

- **Derived `<module>` pruning.** Any `<module>` whose target path does not exist after the file pass is removed (such as `partition-core-plus` inside the kept `core` profile). Because the file pass halts on unknowns, a missing path can only result from a configured strip.
- **Unconditional Azure injection.** The filter strips upstream's root pom `azure` profile and `testing/pom.xml` azure `<module>` and injects the fork's stored blocks from `.github/upstream-filter.yml`. Behavior is identical before and after upstream deletes its Azure provider, requiring no scheduled cutover.
- **Exempted dangling check.** Verification confirms every surviving `<module>` resolves, exempting the injected azure entries. Those entries dangle on `fork_upstream` by design and resolve after the cascade merge.

**During cascade**, in fork-owned poms on `fork_integration`:

- **Why stamping runs at cascade.** Fork-owned poms carry upstream-derived versions from independent sources, including `<parent><version>` and pins such as the Azure test module's dependency on `testing/<svc>-test-core`. Sync cannot edit them because they do not exist on `fork_upstream`; `fork_integration` is the first branch where the upstream bump and fork-owned poms meet.
- **Post-condition stamping.** After merging `fork_upstream` into `fork_integration`, `cascade.yml` runs the engine's stamp mode. Stamping enforces a post-condition rather than a fixed site list: no pre-bump upstream version string may survive anywhere in the fork-owned poms, or the cascade fails.
- **No partial stamps.** A fixed site list does not generalize across services, and a partial stamp is worse than a failed build. Maven accepts a child whose version differs from its parent, shipping an Azure JAR with stale coordinates inside a bumped reactor. The stamped bump then rides the normal release PR to `main`.

### Validation builds core-only on `fork_upstream`

`validate.yml` runs `java-build` with `-P core,azure` (ADR-035). Against the generated `fork_upstream` tree, that fails because Maven aborts the reactor when an explicitly activated profile names a `<module>` with no pom.

Validation targeting `fork_upstream` therefore drops `azure` and builds `core` only, matching the provider-less tree. Azure compilation runs where the Azure trees exist. Cascade compiles `fork_integration` with the Azure profiles (closing a gap where no workflow compiled Azure modules post-sync before), and `main` builds them on every PR.

### Where the machinery lives

- **Engine.** `.github/actions/upstream-filter/`, owned by the engineering system and synced to every fork like `docker-build` (ADR-013, ADR-028, ADR-037). `sync.yml` invokes it to generate the tree, `cascade.yml` to stamp fork-owned pom versions, and initialization to seed Azure trees. Git plumbing scripts sit beside the engine in the action directory for local testing, and no caller checks out a branch lacking `.github/`.
- **Per-service config.** `.github/upstream-filter.yml`, seeded at init from `.github/fork-resources/` with `<service>` substitution (ADR-018), then fork-owned. Classifying a new upstream module is a normal PR in the repository whose team knows the module.
- **Halt path.** Uses the existing `Handle Failure` step and `sync-failed,human-required` issue (ADR-020, ADR-022); a halt supplies a more specific issue body.
- **Proof.** Fixture tests exercise every halt path alongside idempotence and determinism gates in `dev-ci.yml` ahead of the sync stage.

### Seeding and cutover

- **New forks.** A `--seed` mode copies the Azure trees onto `main` at init from the newest upstream commit that contains them. Before upstream deletes the trees, that commit is the upstream tip; afterward, it is the parent of the deletion commit (retained permanently in upstream history), so forks can be initialized at any time. `fork_upstream` is filtered from its first generation.
- **Existing fork cutover (`osdu-spi-partition`).** The one pre-filter fork required a single scripted cutover. Because the first filtered sync deletes the Azure trees on `fork_upstream`, an automated cascade would silently delete untouched files on `main` inside a PR touching hundreds of files. For that sync, `cascade-monitor` was disabled, `fork_integration` was merged manually with `git checkout HEAD -- provider/partition-azure testing/partition-test-azure` restoring the trees before committing, and the monitor was re-enabled so `cascade.yml`'s already-merged check opened the release PR. Every merge base since lacks those paths.

## Consequences

### Positive

- Modify/delete conflicts become structurally impossible. Removed paths are absent from the generated tree, every branch, and every merge base; fork-owned Azure paths exist only on the fork's side of merges, so local Azure changes on `main` merge normally.
- The sync surface on `osdu-spi-partition` drops from 421 files to 88 (21%): 274 files are discarded and 59 Azure files become fork-owned. Reviewers read Azure-relevant diffs, and Dependabot, CodeQL, and Trivy stop scanning unshipped code.
- Upstream's removal of the Azure provider requires no action and causes no incident.
- New providers under `provider/` strip automatically, unrecognized entries halt for review, and renames of kept modules fail loud via `expected_kept`.
- Pull requests to `main` enforce the ownership split: Check Paths fails any PR touching a file present on `origin/fork_upstream` unless the PR carries the `port` label.

### Negative

- Azure trees stop receiving upstream changes after seeding. Any late upstream fix to them must be ported manually.
- The cascade rewrites upstream-derived version strings inside fork-owned poms, making that automation's sole write to fork-owned content (automation owns version wiring, never module content). Halting on mismatch instead would block every fork's cascade on every upstream version bump.
- Sync-PR validation compiles `core` only, so upstream changes that break Azure modules surface during the cascade on `fork_integration` rather than on the sync PR.
- Each fork maintains a classification file, and unclassified upstream modules block sync until classified. This is intentional, but it adds recurring maintenance.
- A filter program replaces a one-line `git merge`. A bug produces a wrong tree rather than a merge failure, requiring the idempotence, determinism, and halt-path gates before sync.
- Removed code stays reachable in `fork_upstream` history. "Provider-free" applies to the generated tree and its artifacts, not historical erasure.

### Neutral

- Customer-tier forks mirror a service repository's already-filtered `main` verbatim (ADR-039); the filter runs once per change, at this tier.
- `<svc>-acceptance-test` is unaffected; it declares no `<parent>` and belongs to no root pom profile.
- `testing/<svc>-test-azure` depends only on `testing/<svc>-test-core` and published artifacts in every surveyed service, keeping the pair self-contained.
- `pom.xml` and `testing/pom.xml` remain upstream-owned. Making them fork-owned would avoid injection, but would cut off upstream `dependencyManagement`, plugin, and Java-version updates.

## Alternatives Considered

- **Merge, then delete unwanted trees.** Rejected: experiments confirmed `-X theirs` leaves modify/delete conflicts unresolved on every sync, and `git add -A` silently restores upstream files.
- **Sparse-checkout or a `.gitattributes` merge driver.** Rejected: unwanted paths remain in the tree, leaving Dependabot, security scans, and review surfaces unchanged.
- **Strip `testing/` wholesale.** Rejected: SPI needs `testing/<svc>-test-azure` as its Azure integration suite, and per-entry classification preserves the new-module alarm.
- **Keep `devops/azure`.** Rejected: `osdu-spi-stack` ships its own charts, and ADR-037 owns the Dockerfile.
- **Keep `<svc>-core-plus`.** Rejected: across all eight services, its only consumers are modules that are themselves removed.
- **Stamp parent versions by emitting Azure poms into the generated tree.** Rejected: puts those poms back on the `fork_upstream` lineage, reopens modify/delete conflicts, makes `main` a third input to tree generation, and reverts fork edits on every sync. Cascade stamping writes version wiring where the files live.
- **Decouple Azure modules with standalone poms depending on `<svc>-core` as a resolved artifact.** Deferred, not rejected: removes version coupling and parent stamping permanently, but requires a per-service pom rewrite and loses inherited `dependencyManagement`. Revisit after upstream's deletion lands.

---

[← ADR-037](037-engineering-system-owns-service-dockerfile.md) | :material-arrow-up: [Catalog](index.md)
