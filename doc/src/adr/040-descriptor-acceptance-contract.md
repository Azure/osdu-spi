# ADR-040: Descriptor-Owned Acceptance Contract with Runtime Fact Discovery

## Status

Accepted (2026-08-31)

**Amended by [ADR-047](047-component-governance-notice.md)** - 2026-11-04: the descriptor may carry a `componentGovernance` section, the inputs of the Component Governance pipeline. The resolver validates it with the rest of the closed contract and does not read it.

**Amended** - 2026-12-08: a descriptor may name a role of its own service with `role:<ROLE>:token` and `role:<ROLE>:id`. The stack decides which identity plays the role and federates that identity only to the owning service's fork.

## Context

The engineering system builds and pushes a digest-addressed service image per commit, but does not deploy that image or run acceptance suites against a live platform. Every OSDU acceptance test needs the same runtime inputs: where the service is, how to authenticate, and which tenant, partition, and legal tag to use. Upstream stores those values inside four cloud providers' pipelines, which the filter transform (ADR-038) removes, leaving the tests in the repository without the instructions to run them.

Three constraints govern where that configuration can live:

- **Ephemeral environments.** `osdu-spi-stack` is torn down and rebuilt weekly, so environment values copied into a repository go stale.
- **Multi-tier workflow reuse.** Workflows sync from the template to every service fork and on to customer mirror forks (ADR-039) targeting their own stacks, ruling out environment-specific values in workflows.
- **Local execution.** The same suites must run against a personal stack during development with no CI in the path.

The stack repository publishes a versioned discovery contract: `spi info --json` and `spi status --json` expose endpoints, tenant, partitions, and the Key Vault name under `apiVersion: spi.osdu.dev/v1`. Arbitration with prior approaches is recorded in the [Borrow, Prove, Restore design](../architecture/deploy_test.md), whose decisions D2, D3, and D10 this ADR implements.

## Decision

**Each service fork owns a declarative acceptance contract (`.spi/service.yaml`, schema version 3), and the template owns the single resolver that joins it per run with the stack's facts envelope and Key Vault secret values. Nothing environment-shaped is ever stored in a repository.**

### The descriptor is fork-owned and symbolic

- **Suite declarations.** `.spi/service.yaml` declares what each suite needs, never where anything lives. `tests` is a map of named suites sharing one shape (`acceptance` required, additional suites such as `integration` optional, or an empty map for a deploy-only lane). Each suite declares its Maven module, environment bindings, Key Vault secret names (never values), required data loads and entitlement groups (`requires.loads` and `requires.groups`), sibling-service dependencies, and a timeout. Because the contract is branch-versioned, test changes and declarations are reviewed in the same PR, and running tests for a past release remains a one-command operation.
- **Closed source vocabulary.** Environment bindings draw exclusively from: `gateway | partition | openid | tenant | legalTag | domain | keyvault:<name> | static | template | user | token | memberToken | noAccessToken | role:<ROLE>:token | role:<ROLE>:id`.
- **Fail-closed validation and injection guards.** Any unknown source kind, unknown key, or reserved environment name (exact names such as `AZURE_CLIENT_ID`, and the prefixes `ACTIONS_`, `GITHUB_`, `RESOLVER_`, `RUNNER_`, `SPI_STACK_`) fails hard and names the offending key. Like the upstream filter (ADR-038), the resolver refuses to guess. Maven arguments are an argv token array passed directly to Maven, never a shell string. The descriptor cannot select an identity, cluster, namespace, or workflow behavior, and secret-bearing bindings (`keyvault:`, `token`, `memberToken`, `noAccessToken`, `role:`) accept neither defaults nor literals.
- **Service-scoped roles.** A descriptor may request a role of its own service (such as an `ADMIN` caller). A role is not an identity: the stack chooses which identity plays it, publishes the mapping under `test_roles.<service>` in its facts, and federates that identity only to the owning service's fork. The resolver reads roles exclusively under the descriptor's `service.name`, preventing a fork from accessing another service's role identities.
- **Ownership and schema delivery.** `.spi/` is excluded in `sync-config.json` alongside other fork-owned paths so template sync never delivers or overwrites it. The JSON Schema (`service-descriptor.schema.json`) ships with the resolver action.

### The resolver is template machinery with one authority per answer

- **Portable, offline engine.** The resolver lives at `.github/actions/acceptance-resolver/` as a composite action wrapping a standard-library-only Python engine (ADR-028), so it runs identically in CI, on a laptop, and in the fixture harness. It makes no Azure or cluster calls: callers supply a saved `spi info --json` envelope (validated against `apiVersion: spi.osdu.dev/v1`) and, when secrets are declared, a secret-name-to-value mapping file.
- **Deterministic precedence.** Variable resolution runs in order: explicit process environment, then stack facts, then declared default, with `template` sources rendered last. Explicit environment variables win verbatim so a developer can override one endpoint to localhost without editing the descriptor. Fact paths live in a single table so envelope renames are one-line changes. Unpublished facts resolve as typed env-not-ready (`openid` and the primary partition's `legal_tag` arrived in [osdu-spi-stack#131](https://github.com/Azure/osdu-spi-stack/issues/131)).
- **Agreement checks.** Where both caller and facts can answer the same question (such as expected gateway or partition), one owns the value and the other asserts agreement. A mismatch fails as a typed infra error instead of silently preferring one side.
- **Two modes and typed exit codes.** `bind` mode (developer loop) warns on missing values and still writes the env file. `run` mode (CI lane) refuses execution and lists every unresolved binding. Exit codes separate failure classes so the deploy gate can report "environment not seeded" in seconds rather than failing late inside a test run:

| Exit code | Failure class |
|---|---|
| `2` | Descriptor violation (schema, vocabulary, or reserved name error) |
| `3` | Environment not ready (required fact or identity missing) |
| `4` | Infrastructure contradiction (caller and facts disagree) |

### Consumers

- **Acceptance image build.** The `acceptance-image` action packages every declared suite into one `<service>-acceptance` image alongside the service image in `validate.yml`.
- **Release tagging.** `release.yml` runs the resolver's suite lookup before tagging `<service>-acceptance` with the release version.
- **Deploy lane and fallback.** The deploy lane (ADR-041) resolves each suite via `--suite` and runs it from that image. When no descriptor exists, `acceptance-image` and `release.yml` fall back to the upstream `<service>-acceptance-test` directory (skipping only if that directory is also absent); the deploy lane skips on a missing descriptor and reports why.

## Consequences

### Positive

- Weekly environment rebuilds require no repository updates across forks or mirrors; each repository holds only a pointer and identity while runtime facts are read per run.
- Acceptance requirements are reviewed beside the test code, and stale stored variables can no longer assert a retired environment.
- One contract serves CI, personal stacks, and offline fixture tests with no Azure or cluster dependencies in the harness.
- Customer mirror forks (ADR-039) inherit the resolver unchanged and run against their own stack's facts contract.

### Negative

- The schema is a new maintenance surface. Extending the vocabulary (a new fact kind or archetype) requires a template contract change by design.
- Each service fork must author `.spi/service.yaml` before joining the deploy lane; until then, the lane reports that no descriptor declares suites.

### Neutral

- The resolver validates the descriptor on every invocation. `service-descriptor.schema.json` serves as the published reference for editor tooling, while runtime enforcement lives in the engine.
- Listing `.spi/` in `sync-config.json` exclusions documents ownership; template sync is allow-list based and never delivered `.spi/`.

## Alternatives Considered

- **Acceptance configuration in repository variables** (used by a prior prototype). Rejected: not branch-versioned, not reviewable with test changes, and stale after every environment rebuild. Its sticky `DEPLOY_VALIDATED` boolean kept asserting a canary against an environment that no longer existed.
- **Free-form Maven command string.** Rejected: shell splitting mixes goals, profiles, and exclusions outside a closed data contract and opens shell injection vectors.
- **Folding resolution into the `spi` CLI.** Rejected: couples test semantics to the stack release cadence and introduces version skew between branch declarations and the installed CLI. The CLI remains the authority on facts; the template remains the authority on resolution.
- **GitHub Environments as configuration storage.** Rejected: environments protect identities, not test config; values stored there go stale like repository variables and are invisible to local developer runs.

---

[← ADR-039](039-customer-tier-mirror-sync.md) | :material-arrow-up: [Catalog](index.md)
