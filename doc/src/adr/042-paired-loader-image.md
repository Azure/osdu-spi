# ADR-042: Paired Loader Image from the Service Fork

## Status

Accepted (2026-09-22)

## Context

The stack seeds environment-specific configuration data: partitions, entitlement groups, and legal tags. OSDU shared schemas are different. They are versioned with the schema service source under `deployments/shared-schemas/`, and the stack's `schema-load` Job registers them with upstream's `DeploySharedSchemas.py`, paired to the schema service's commit (stack ADR-017).

Upstream builds that loader image in its Azure-only CI job, which upstream is removing. Stack ADR-033 names a fork-built `ghcr.io/<owner>/schema-load` at the schema commit as the precondition for promoting schema to a fork canonical, yet nothing in the template produces one.

Schema is the only service carrying such a payload. The build mechanism must reach the schema fork through template sync (ADR-037) without adding a workflow, job, secret, variable, or required check to the other forks.

## Decision

**Files versioned with a service that an environment must load ship as a paired image built by the fork's own CI, from the same commit as the service image, with template-owned packaging. The trigger is what the filtered checkout contains, not a descriptor field.**

### The payload arrives through the filter

- **Filter configuration.** The schema fork flips `deployments: strip` to `keep` in its filter config (ADR-038). It lists `deployments/shared-schemas` and `deployments/scripts/DeploySharedSchemas.py` under `expected_kept`, so an upstream rename halts sync instead of producing an empty image.
- **Top-level scope.** The filter classifies top-level entries only, so the entire `deployments/` directory arrives. Unused provider and helper files inside it (`scripts/azure/`, `google/`, `ibm/`, `schema-cleaner/`, and Google Cloud tooling) are not referenced by any SPI-owned file, and upstream deleting them changes nothing here.

### The template owns the packaging

- **Dockerfile and build context.** `build/load.Dockerfile` copies the payload and three neutral loader files (`DeploySharedSchemas.py`, `Utility.py`, `requirements.txt`) onto a digest-pinned Python base, preserving the `deployments/` layout the loader resolves its payload from. Its sidecar `.dockerignore` admits nothing else into the build context.
- **Entrypoint and auth.** `build/load-entrypoint.sh` waits for the service's `/info` endpoint, then takes `BEARER_TOKEN` or exchanges the workload identity token at Entra's v1 endpoint using the Python standard library. Services read `appid`, which v2 tokens omit, matching the deploy lane.
- **Pre-flight authorization check.** When `DATA_PARTITION` names the authorizing partition, the entrypoint waits for consecutive authorized schema reads before running the loader against `/schemas/system`. Because the loader continues past a `401`, a replica rejecting the caller mid-run would otherwise leave schema versions registered out of order.
- **Verdict and idempotency.** The loader's exit status is the verdict. It treats an already `PUBLISHED` schema as loaded, so re-runs pass.
- **Template maintenance.** Both `build/load.Dockerfile` and `build/load-entrypoint.sh` sync with `build/`, and Dependabot bumps the Python base digest in the template.

### One step in the two image jobs

- **Payload resolution.** `.github/actions/load-image` follows the acceptance-image action. Its first step resolves the payload, and every later step is conditional on it:

| Condition | Exit code | Behavior |
|---|---|---|
| No payload present | `0` | Skips build and logs a reason |
| Payload present, loader file missing | `2` | Fails and names the missing file |

- **Naming and publishing.** The image is `ghcr.io/<owner>/<service>-load`. It is named, tagged, and visibility-checked with the service image's scripts, and pushed only from `docker-push` under the ADR-036 gate.
- **Release and retention.** `release.yml` retags it at the semver after the acceptance image. `ghcr-retention.yml` prunes the service, acceptance, and load packages under one policy so images built from one commit age out together.

### The stack pairs by commit

The stack selects the loader at the service's commit by digest and supplies the service URL and workload identity at run time (stack ADR-033). No script is mounted over the image.

## Consequences

### Positive

- The loader outlives upstream's Azure pipeline, and service and loader are paired by construction rather than looked up by tag.
- Ten forks see one added step that resolves a directory and stops.

### Negative

- Adds a third canonical Dockerfile and a Python base image family under Dependabot beside the JDK and Maven ones.
- The schema fork keeps upstream's unused provider files in its tree. A nested `deployments/scripts` classification in the filter is the follow-up if they become a review burden.

### Neutral

- Acceptance and load share the "build beside the service, skip when absent" shape. A shared step is factored when a third instance appears, not before.

## Alternatives Considered

- **Upstream's provider-neutral loader image (`core-plus-bootstrap-schema`).** Rejected: depends on a community pipeline for another distribution, its entrypoint contract changed twice in one summer, and its 17-tag retention is outside our control.
- **Fetch the schemas at run time.** Rejected: separates the payload from the service release and adds a GitLab dependency at deploy time.
- **A stack-owned generic loader.** Rejected: the stack would still need the payload from somewhere, turning environment machinery into a build system.
- **Load the schemas from inside the service at startup.** Rejected: adds a Java feature in fork-owned provider code, introduces replica races at boot, and no CSP upstream does it.
- **A descriptor field as the trigger.** Rejected: the payload is upstream-owned and its presence is already decided by the filter; a second declaration in `.spi/service.yaml` would drift from it.
