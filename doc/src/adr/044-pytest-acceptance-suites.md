# ADR-044: Pytest Acceptance Suites

## Status

Accepted (2026-11-02)

## Context

The acceptance descriptor (ADR-040) admits only one suite type, `maven`, and the acceptance image prewarms and runs Maven. Three services (`unit`, `crs-catalog`, and `crs-conversion`) ship acceptance suites as pytest against a swagger-generated Python client. Because none of the three can declare a suite, their lanes run deploy only. Upstream runs these suites on Azure inside a Maven image with Python added.

Python packages cannot be fetched from the public index on the networks where these suites run. Packages arrive through the Microsoft package feed proxy, a pull-through cache where the first fetch of an uncached file can fail and a retry succeeds.

The suites also take the gateway host without its scheme (`VIRTUAL_SERVICE_HOST_NAME`) and build the URL themselves. No existing binding source yields that value.

## Decision

**A suite may declare `type: pytest`. Its requirements install into a per-suite virtual environment at acceptance image build time from the Microsoft package feed proxy, and the entrypoint runs pytest from that environment.**

![Pytest acceptance suites at a glance](../images/pytest-acceptance-suites.png)

### Descriptor

- **Pytest keys.** A pytest suite names its `requirements` files relative to the suite path (default `requirements.txt`) and optional `pytestArguments` (argv tokens matching `mavenArguments`). Each suite type's keys are refused on the other type.
- **Maven-only CA forwarding.** `forwards` stays Maven-only because forwarded CAs reach the suite through a JVM trust store.
- **Gateway host fact source.** A new fact source, `gatewayHost`, exposes the host and port of `base_url`.
- **Resolver and report outputs.** The resolver publishes `arguments` for either suite type and keeps `maven_arguments` (empty for pytest suites) so Maven consumers stay unchanged. The contract report carries `suite_specs` (each suite's path, type, and requirements) for the image build.

### Image

- **Single image per fork.** One acceptance image per fork still carries every declared suite.
- **Conditional Python installation.** When the descriptor declares a pytest suite, the build installs the distribution's `python3` and `python3-venv` on the Maven base image.
- **Per-suite virtual environments.** Each pytest suite gets a virtual environment under `/opt/spi-venv/`, named by its path with `/` replaced by `+`. Its requirements and pytest install with `PIP_INDEX_URL` defaulting to the proxy.
- **Whole-install retry.** The install retries as a whole because pip does not retry HTTP error statuses from an uncached proxy fetch.
- **Maven parity.** Maven suites build as before, and the Maven prewarm skips pytest suites.
- **Entrypoint dispatch.** The image carries no `CMD`. The entrypoint selects the runner by suite: pytest writes JUnit XML to `target/pytest-reports/TEST-pytest.xml`, and a Maven suite invoked with no argv defaults to `verify`.

### Verdict

`suite-verdict.py` reads `pytest-reports` beside the Surefire and Failsafe directories and sums every `<testsuite>` element, which pytest nests under `<testsuites>`. The pass rule is unchanged: zero exit status, at least one test run, and no failures or errors.

## Consequences

### Positive

- The three Python-suite services (`unit`, `crs-catalog`, and `crs-conversion`) can declare acceptance suites and gain a proving lane.
- Runs require no package index; a laptop pulls the image from GHCR only.
- Maven-only forks build the same image as before.

### Negative

- The Python version tracks the base image's distribution Python (3.12), not a fork-chosen pin.
- Suites with steps outside pytest, such as `crs-catalog`'s fixture cleanup in its runner script, must express those steps another way before declaring a suite.
- `spi test` in the stack cannot run pytest suites until it reads `arguments` and the suite type, and its report reader learns the pytest report location.

## Alternatives Considered

- **Wrap pytest in a Maven module in each fork.** Rejected: hides a Python suite behind a fake `pom.xml`, repeated in three forks.
- **A separate Python image per fork.** Rejected: adds a second image line for the stack to pair and the release workflow to tag, with no isolation beyond per-suite virtual environments.
- **Run the suite's own `run-acceptance-tests.sh`.** Rejected: creates a virtual environment and installs from the public index at run time.
- **Install requirements at run time.** Rejected: every run depends on the proxy, turning a cold cache into a test failure instead of an image build failure.

---

[← ADR-043](043-fork-source-attribution-notice.md) | :material-arrow-up: [Catalog](index.md)
