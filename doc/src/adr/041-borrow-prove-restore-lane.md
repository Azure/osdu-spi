# ADR-041: Borrow, Prove, Restore Lane

## Status

Accepted (2026-09-10)

## Context

`docker-push` publishes a digest-addressed service image per trusted commit, and ADR-040 provides a per-fork descriptor and template resolver that turn stack facts into each suite's environment. The stack side ships the surfaces the lane borrows: an ephemeral pin with ownership-checked reset and `spi status --json` as the deployability gate. `spi onboard` writes one federated credential per fork against the deploy identity, and `spi token` supplies that same identity for laptop runs.

The [Borrow, Prove, Restore design](../architecture/deploy_test.md) fixed the transaction shape. A prototype on the `partition` fork resolved the remaining CI lane questions:

- When the lane runs and who may trigger it.
- How a run explains the lane's absence.
- Which CLI release proves an environment.
- How a fork with multiple suites packages them.
- Which check becomes required once the lane exists.

## Decision

**One credentialed job (`deploy-test`) borrows the attached stack for the image published by `docker-push`, proves it with every suite declared in `.spi/service.yaml`, and restores the canonical image regardless of outcome. It runs on pushes to `main` and `fork_integration` and on same-repository pull requests, behind an always-reporting gate job (`deploy-gate`) and a single required summary check (`validation-summary`).**

### Pull requests are proven before they merge

- **Pre-merge and post-merge runs.** The lane runs on same-repository pull requests and again on the push after merge. The two runs are not redundant: the merge produces a new build and image digest, and the push run proves the digest that becomes canonical.
- **Trust boundary and environment gate.** Write access to the fork is the trust boundary. Cross-repository pull requests receive no OIDC token and cannot mint the deploy identity regardless of workflow settings, so the gate emits a named refusal instead of letting the job fail. The `spi-stack` GitHub environment admits every branch because a branch restriction would block same-repository PRs. Maintainers who want a manual pause add required reviewers to the environment, holding the job before its first credentialed step with no workflow changes.
- **ADR-036 enforcement.** `deploy-gate` carries the full ADR-036 clause and reports named refusals for event, head repository, actor, and branch.

### Absence is explained

- **One-line summary.** `deploy-gate` runs after `docker-push` on every run and writes one summary line: either the cluster to borrow or the reason it declined. `deploy-test` runs only when the gate decides to borrow.
- **Decline reasons.** Named reasons cover ADR-036 trust refusals, an unonboarded fork (missing any of `AZURE_CLIENT_ID`, `AZURE_TENANT_ID`, `AZURE_SUBSCRIPTION_ID`, `SPI_STACK_RESOURCE_GROUP`, `SPI_STACK_CLUSTER`), a missing `.spi/service.yaml`, a resolver-rejected descriptor, no pushed image, or a descriptor declaring no suite.
- **Canonical service name.** The gate also publishes the descriptor's `service.name`, which `deploy-test` uses to pin, verify, and restore. Image names use `SERVICE_NAME` (or the repository name when unset), so prefixed repository names (`osdu-spi-<service>`) would otherwise attempt to pin a service unknown to the stack.

### The CLI is the environment's release

The lane installs the latest `spi` release to reach the environment, reads `environment.stackVersion` from `spi status --json`, and reinstalls that exact release when one is named. Environments tracking a branch (such as a personal stack on `main`) keep the latest release. No fork stores a stack version.

### One image carries every suite

- **Suite map and deploy-only mode.** `tests` in the descriptor is a map of named suites of one shape, with `acceptance` required as the run-time default. An empty map selects a deploy-only lane: no acceptance image is built, and the lane borrows, verifies rollout, and restores without running a suite, letting a fork onboard before its suite is ready.
- **Shared acceptance image.** The acceptance image packages every declared suite path, prewarms each suite's dependencies, and installs multi-module suites first so sibling modules resolve. At run time, `SUITE_DIR` picks the suite directory and the resolver's `--suite` flag selects its bindings.
- **Execution and verdict.** The lane runs one `docker run` per suite under each suite's timeout and fails if any suite fails. Verdicts come from Surefire and Failsafe reports copied out of the container, never from exit codes or console logs alone. A suite passes only with exit code 0, at least one non-skipped test, and zero failures or errors.

### The summary is the required check

`validation-summary` replaces the Docker Build reporter job as the always-reporting required check. It fails when any build, push, or deploy job fails or is cancelled, passes on skips, and prints a table of every job, its result, and the gate's reason. Code quality stays advisory. One ruleset fits every fork: non-onboarded forks skip the lane while keeping the summary green, eliminating per-fork ruleset filtering.

### The test caller

`spi onboard` federates three identities per fork, each minted for the audience `spi info --json` publishes as `azure.token_audience`:

| Identity | Access level | Resolver env var | Descriptor source | Local equivalent |
|---|---|---|---|---|
| Deploy identity | Positive-path caller (same principal as lane login) | `RESOLVER_TOKEN` | `source: token` | `spi token` |
| Member identity | Plain user, no admin rights | `RESOLVER_MEMBER_TOKEN` | `source: memberToken` | `spi token --member` |
| No-access identity | No entitlements | `RESOLVER_NO_ACCESS_TOKEN` | `source: noAccessToken` | `spi token --no-access` |

- **Session preservation.** The lane mints member and no-access bearers by exchanging the run's OIDC token directly with Entra, keeping the deploy identity session intact for Restore.
- **Unpublished identities.** If an environment does not publish an identity, its variable stays unset and only a suite binding that source reports env-not-ready.

### Secrets and in-cluster services

- **Scoped Key Vault reads.** Before Prove, the lane reads only the secret names declared by the suites from `azure.keyvault` (from `spi info --json`), using a vault bearer minted by the deploy identity from a fresh OIDC token. Values are masked and written to an owner-only file passed via `--secrets`; Prove deletes the file on exit.
- **Port-forwarded in-cluster targets.** For suites declaring `forwards`, the lane opens `kubectl port-forward` to each pod published under `forwards` and runs the suite with host networking so targets answer on `localhost` at their published ports. The stack grants the deploy identity port-forward permission to those pods only. Suites bind `forward:<target>:host` and `forward:<target>:port` rather than static values so VM-backed container engines (where host networking cannot reach the laptop) can supply the host alias via `--forward-host`.
- **Private CA trust.** Because in-cluster services sign with a private CA, the lane reads each CA certificate through the forward, adds it to a copy of the suite image's JDK `cacerts`, and passes that store via `JAVA_TOOL_OPTIONS`. Clients that trust only the JVM store then complete TLS handshakes without trust-all flags.
- **Forward failure modes.** An unpublished target fails as env-not-ready; a forward that fails to open or whose CA cannot be imported marks the suite not run.

### Unwired preconditions

`requires.loads`, `requires.groups`, and `dependencies` are validated and reported by the resolver, but not compared against status facts before Borrow because the stack does not publish seeded loads ([osdu-spi-stack#133](https://github.com/Azure/osdu-spi-stack/issues/133), [#176](https://github.com/Azure/osdu-spi/issues/176)). No shipped descriptor uses them.

## Consequences

### Positive

- Broken changes are caught on pull requests against the real stack before reaching `main`.
- Runs that skip deployment state the reason in one line on the run and in the summary table.
- One workflow, ruleset, and image layout serve single-suite forks, multi-suite forks, personal stacks, and the shared stack.
- Pinning the CLI to `environment.stackVersion` keeps proofs reproducible against the release the environment actually runs.

### Negative

- Same-repository pull requests queue for the shared environment via the per-service concurrency group; gate refusals and suite timeouts keep waits explainable.
- Lanes for different services cannot share a GitHub concurrency group across forks. A lane finding the environment borrowed by another service polls deployability for up to ten minutes before failing with the status reason. A pin refused because another lane borrowed between gate and Borrow retries on the same terms.
- Renaming the required check updates every fork's ruleset on `settings-apply`'s cadence. In the interim, the old check name still reports on `main` via the build job (a skipped build passes; a failed build fails as before).

### Neutral

- `fork_upstream` never enters the lane because filter-mode builds carry no Azure image.
- Suites run on the runner against the gateway per design decision D6; an in-cluster developer path remains a stack-side concern.

## Alternatives Considered

- **Maintainer-authorized gate for outside pull requests** (used by an earlier prototype with `pull_request_target`). Rejected: executes untrusted code with the deploy identity and leaves a label as the sole barrier to the cluster. Maintainers prove outside changes by pushing them to a repository branch.
- **Running the lane on pushes only.** Rejected: catches breakage after landing on `main`, defeating the lane's primary goal.
- **One acceptance image per suite.** Rejected: multiplies image tagging, retention, and commit matching for no gain; the select stage already packages only declared suites.
- **Repository variable naming the stack version.** Rejected: goes stale across every fork whenever the environment upgrades.
- **Removing the deploy check from rulesets on non-onboarded forks.** Rejected: the gate keeps skips visible and the summary green, allowing one uniform ruleset across all forks.

---

[← ADR-040](040-descriptor-acceptance-contract.md) | :material-arrow-up: [Catalog](index.md)
