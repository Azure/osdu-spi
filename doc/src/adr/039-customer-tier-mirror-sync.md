# ADR-039: Customer-Tier Forks and Mirror-Mode Sync

## Status

Accepted (2026-08-27)

## Context

ADR-038 defines how a service fork receives upstream changes: sync generates a filtered `fork_upstream` from the upstream tip, cascade merges it with fork-owned Azure trees, and `main` becomes the finished product. Shared code, the Azure implementation, workflows, and filter configuration all live together on `main`.

A consumer organization outside the fork's organization needs a full developer loop on that product. They need a live-syncing fork of the service repository in their own org, built and deployed with their own credentials, with a contribution path back.

Three structural constraints shape the design:

- **Contribution requires the GitHub fork network.** A pull request's head branch must live in the target repository's fork network, so the consumer repository must be a true GitHub fork (a template instantiation can never open a PR against the service repository). A fork inherits every deployed workflow from the parent's `main`, but not the initialization workflows, which the parent's initialization deleted.
- **The parent's `main` is already the finished product.** Running the ADR-038 filter against it destroys what the consumer needs: the engine halts on unclassified top-level entries (`.github/`, `build/`, `CHANGELOG.md`, `doc/`, `Dockerfile`) and strips `provider/` wholesale, discarding the Azure code.
- **The tree cannot identify the tier.** `.github/upstream-filter.yml` exists on both tiers: fork-owned at the first tier, and synced verbatim to the second. Deleting it at the second tier creates permanent divergence against the upstream that ships it.

## Decision

**A second tier of forks mirrors the first tier verbatim. A repository variable selects the tier, adoption replaces initialization, and every filter-dependent step turns off at the mirror tier.**

```text
Upstream project repository
        |
        |  sync, filter mode: classify, strip, inject (ADR-038)
        v
Service repository main        (the finished product)
        |
        |  sync, mirror mode: verbatim tip, same plumbing
        v
Customer fork main             (the same product, plus local work)
```

Customer forks run the same three-branch model, workflows, and cascade. Only the sync tree source and filter-dependent steps differ.

### The tier is a repository variable

The repository variable `SYNC_MODE` controls sync behavior: `mirror` selects the customer tier, while unset or `filter` keeps first-tier behavior. No first-tier fork or template sets `SYNC_MODE`, leaving every existing repository unaffected.

A variable is the only reliable selector because `.github/upstream-filter.yml` exists on both tiers and cannot be removed at the mirror tier without permanent upstream divergence. The adoption workflow sets `SYNC_MODE` once, and `sync.yml`, `cascade.yml`, `sync-template.yml`, and `validate.yml` read it.

### Mirror generation reuses the generate-not-merge plumbing

- **Tree source only.** Mirror mode changes one thing in `generate-branch.sh`: instead of extracting, filtering, and re-serializing, the generated tree is the upstream tip's own tree object. The filter engine never runs, no report is produced, and the config argument is accepted without being read.
- **Shared commit and provenance plumbing.** Mirror mode reuses no-op detection by tree equality, the merge-shaped commit (first parent: previous `fork_upstream` tip; second parent: upstream tip), the first-generation single-parent case, and the `Upstream-Sha` trailer. The `Filter-Rev` trailer records the literal sentinel `mirror`, stating how each commit was built.
- **Identical downstream flow.** Sync branches, PRs into `fork_upstream`, duplicate detection, meta commits, cascade triggers, and release PRs behave identically at both tiers because every downstream step operates only on commits and trees.

### Filter-dependent steps are off, not vacuous

- **Cascade guards disabled.** Two cascade steps defend the first tier's ownership split: the survival assertion for fork-owned Azure trees, and version stamping on fork-owned poms. At the mirror tier, Azure trees arrive as upstream-owned content, making the assertion vacuous and version stamping a liability (rewriting upstream-owned pom lines would create permanent divergence and merge conflicts on every upstream version bump). Both steps turn off when `SYNC_MODE` is `mirror`, regardless of whether `.github/upstream-filter.yml` exists.
- **Template sync disabled.** Workflow and configuration updates reach the customer fork through the mirror of the parent's `main`, where the parent's own template sync delivers them. Running template sync at the mirror tier would fight the mirror, overwrite mirrored files, and plant a filter config derived from the wrong repository name. One delivery channel carries everything.
- **Full validation on sync PRs.** First-tier sync PRs build `core` only in `sync.yml` because the filtered tree lacks `provider/` and workflows (ADR-021). At the mirror tier, `fork_upstream` carries the full product and parent workflows, so sync PRs trigger `validate.yml` on `pull_request`, build the full profile set and images, and catch broken Azure modules before cascade.

### Adoption replaces initialization

A fork of an initialized repository already has the parent's `main` content (engine, rulesets, label definitions, and settings scripts), but lacks repository state. The shipped `Adopt Fork` workflow (`workflow_dispatch`) configures that state:

- **Branches at merge base.** Creates `fork_upstream` and `fork_integration` at the merge base with the upstream default branch (the tip for a fresh fork, or the fork point if `main` was customized before adoption). Pre-adoption local commits never enter the `fork_upstream` lineage, preventing the first mirror sync's three-way merge from reverting them off `main`.
- **Labels, rulesets, and settings.** Applies system labels from `.github/labels.json`, configures branch rulesets with the same idempotent script used by settings sync, and enables cascade-required repository settings (auto-merge, merge commits).
- **Repository variables.** Sets `UPSTREAM_REPO_URL` (auto-detected from the GitHub parent, overridable by input), `SYNC_MODE=mirror`, and `INITIALIZATION_COMPLETE` last.

`Adopt Fork` refuses to run if `INITIALIZATION_COMPLETE` is already `true`, protecting every first-tier fork that inherits it. Placing `INITIALIZATION_COMPLETE` last makes adoption idempotent: re-dispatching after a partial failure skips or reconciles completed steps. Authentication uses the consumer organization's own GitHub App, via the same two secrets every other write path requires.

## Consequences

### Positive

- A consumer organization runs a full developer loop without access to the parent organization: live sync in, local builds and releases, and contribution PRs back through the fork network.
- Both tiers share one engine, one sync workflow, and one cascade. Mirror mode is a tree-source switch plus three gates, not parallel machinery.
- Filtering runs once per change at the first tier, and the mirror tier inherits its output verbatim without duplicating classification decisions.
- Existing first-tier repositories stay untouched because `SYNC_MODE` defaults to filter mode when unset.

### Negative

- Releases on both tiers edit `CHANGELOG.md` and the release manifest. Syncing after releases on both sides can raise shallow, mechanical conflicts (keep both changelog entries, keep the local manifest value) handled through the standard cascade conflict flow. Making those files fork-owned at the mirror tier would require editing mirrored config, recreating permanent divergence.
- Customer changes to `main` outside feature work remain a standing diff against the mirror and reappear on sync until contributed upstream or reverted. Because `main` receives the mirror via merges rather than resets, the model tolerates this diff.
- Mirror-tier sync PR validation builds the full profile set, requiring the consumer's build secrets before the first sync merges (earlier than at the first tier).
- Disabling the fork-owned path assertion means an upstream deletion of Azure trees mirrors through silently. At this tier, the parent repository is authoritative on its own product.

### Neutral

- The `Filter-Rev: mirror` sentinel preserves the trailer contract so provenance tooling needs no special case.
- `Adopt Fork` ships to every fork as an inert workflow on first-tier repositories, blocked by the `INITIALIZATION_COMPLETE` guard.
- Required checks stay identical across tiers. The deploy lane (ADR-041) skips with a visible reason on non-onboarded forks, keeping the summary check green without per-fork ruleset filtering.

## Alternatives Considered

- **Template instantiation pointing at the service repository as upstream.** Rejected: breaks the fork network (eliminating PR contributions back) and runs the filter against the finished product, which halts by design.
- **Permissive per-tier filter configuration instead of a mode.** Rejected: wholesale `provider/` stripping is hardcoded ahead of config, and classifying the whole product tree adds a maintenance surface solely to make the filter a no-op.
- **Inferring the mode from the tree or config file.** Rejected: `.github/upstream-filter.yml` exists on both tiers and arrives via sync at the mirror tier, causing misclassification mid-transition.
- **Plain merge sync at the mirror tier.** Rejected: the generate-not-merge plumbing is already proven, delivers identical no-op and provenance semantics across tiers, and avoids special-casing duplicate-prevention and meta-commit logic for a second sync mechanism.
- **Disabling release automation at the mirror tier to avoid changelog conflicts.** Rejected: consumers need an independent release line for their own deployments, making occasional shallow conflicts an acceptable cost.

---

[← ADR-038](038-upstream-filter-transform.md) | :material-arrow-up: [Catalog](index.md)
