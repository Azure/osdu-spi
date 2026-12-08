# Service Descriptor

`.spi/service.yaml` tells the engineering system which test suites a service repository has and what each suite needs from a stack environment. The acceptance image includes every suite the file declares, and the deploy lane runs each one against the stack environment. Developers resolve the same file against their own stack. The repository owns the file: template sync never changes it, and changes to it are reviewed with the code.

This page covers writing a descriptor, checking it, and running its suites. The resolver's README beside `.github/actions/acceptance-resolver/resolve.py` is the contract the resolver checks, and [ADR-040](../adr/040-descriptor-acceptance-contract.md) records the decision behind it.

## Prerequisites

- A local clone of the service repository. Run every command on this page from its root. Template sync delivers the resolver at `.github/actions/acceptance-resolver/resolve.py`.
- Python 3. The resolver uses only the standard library.
- `jq`.
- From step 5 on, the `spi` CLI connected to a stack environment: run `spi connect --resource-group <rg> --cluster <cluster>`, then `spi status`.
- For [running suites locally](#run-suites-locally), Docker. The acceptance image is built for `linux/amd64` only; on an Apple silicon Mac it runs under emulation.

## Descriptor format

```yaml
schemaVersion: 3
service:
  name: <service>
  archetype: java-maven-azure
tests:
  acceptance:
    type: maven
    path: <service>-acceptance-test
    mavenArguments: [test]
    timeoutMinutes: 15
    bindings:
      HOST: { source: gateway }
      DATA_PARTITION_ID: { source: partition }
      PRIVILEGED_USER_TOKEN: { source: token }
  integration:
    type: maven
    path: testing
    mavenArguments: [-pl, <service>-test-azure, -am, test]
    timeoutMinutes: 20
    bindings:
      ENVIRONMENT: { source: static, value: dev }
      SERVICE_BASE_URL: { source: gateway, suffix: / }
      MY_TENANT: { source: partition }
      INTEGRATION_TESTER_ACCESS_TOKEN: { source: token }
```

`<service>` stands for the service's name; the suite paths, module names, and variable names come from the suites in the repository, not from the descriptor. The sources are the part that's fixed.

`service.name` is the name the stack uses for the service: the `<service>` argument given to `spi onboard`, such as `partition`. The deploy lane pins, verifies, and restores under this name. It is independent of the image and GHCR package name, which is the `SERVICE_NAME` repository variable when set and the repository name otherwise, so `Azure/osdu-spi-partition` and `danielscholl-osdu/partition` both declare `partition`. `archetype` is always `java-maven-azure`.

`tests` is a map of suites. `acceptance` is required, and it's the suite the image runs when no other is selected. A fork whose suite isn't ready yet can declare `tests: {}`: the lane is then deploy only. It builds no acceptance image and mints no test callers, borrows the environment with the pushed image, waits for the rollout to verify and restores, and the summary reads "deploy only". Add `acceptance` when the suite can run. Suite names are lowercase slugs. Every suite has the same fields:

| Field | Meaning |
|---|---|
| `type` | `maven`, or `pytest` for a Python suite (see [Pytest suites](#pytest-suites)) |
| `path` | The directory holding the suite, relative to the repository root: its `pom.xml` for Maven, its test files for pytest. The image includes only the directories the suites name |
| `mavenArguments` | Maven suites: Maven arguments as an array of tokens, never as one shell string. Default `[verify]` |
| `pytestArguments` | Pytest suites: pytest arguments as an array of tokens, such as the test files to run. Default none |
| `requirements` | Pytest suites: requirements files relative to `path`, installed when the image is built. Default `[requirements.txt]` |
| `timeoutMinutes` | The lane stops the suite after this many minutes. Default 25, maximum 180 |
| `bindings` | The environment variables the suite reads, each bound to a source from the table below |
| `keyVaultBindings` | Variable name to Key Vault secret name, for values that must never be in the file. The lane reads each named secret from the environment's vault |
| `forwards` | Maven suites: in-cluster services the suite reaches directly, today only `elasticsearch`. The lane port-forwards to the target the stack publishes and runs the suite with host networking. Bind the service's host and port with `forward:<target>:host` and `forward:<target>:port`. The suite JVM trusts the service's CA through `JAVA_TOOL_OPTIONS`, so leave that variable unbound |
| `requires`, `dependencies` | Seeded data loads, entitlement groups, and other services the suite depends on. The resolver validates them, but the gate doesn't enforce them yet |

## Single-module and reactor suites

**A single module** has its `pom.xml` at the path and runs with `[test]` or `[verify]`. Upstream's `<service>-acceptance-test` is laid out this way.

**A reactor** has a parent `pom.xml` at the path, with the Azure module beneath it. Set the path to the parent directory and select the module in the arguments: `[-pl, <service>-test-azure, -am, test]`. The image installs the reactor before it downloads dependencies, so the modules the Azure module depends on resolve from the image's local Maven repository. Upstream's `testing/` tree is laid out this way.

## Pytest suites

A suite written in Python declares `type: pytest`:

```yaml
  acceptance:
    type: pytest
    path: <service>-acceptance-test
    requirements: [requirements.txt, v3/requirements.txt]
    pytestArguments: [test_<service>_v3.py]
    bindings:
      VIRTUAL_SERVICE_HOST_NAME: { source: gatewayHost }
      BASE_URL: { source: static, value: /api/<service> }
      MY_TENANT: { source: partition }
      PRIVILEGED_USER_TOKEN: { source: token }
```

The image builds a virtual environment for the suite and installs every listed requirements file, plus pytest, from the Microsoft package feed proxy; the run itself installs nothing. List every file the upstream runner script installs, such as a swagger client's `v3/requirements.txt`. The suite runs with `python -m pytest` from its path, so its `pytest.ini` applies, and the lane reads the JUnit report pytest writes to `target/pytest-reports/`.

A pytest suite can't declare `forwards`, and steps upstream's runner script performs around pytest, such as a fixture cleanup, don't run. [ADR-044](../adr/044-pytest-acceptance-suites.md) records the decision.

## Bindings

A binding maps an environment variable the suite reads to a source that supplies its value. Name the variable whatever the suite reads; the stack never sees these names. Two suites can bind the same source under different names, as the example does for the token.

| Source | Value | Use it for |
|---|---|---|
| `gateway` | The stack's base URL, with `suffix` appended if given | Service URLs. Add `suffix: /` when the suite appends paths to it |
| `gatewayHost` | The host of the stack's base URL, without scheme or path | Suites that build the URL themselves from a host, such as `VIRTUAL_SERVICE_HOST_NAME` |
| `partition` | The primary data partition's name | Data partition ids and tenant names |
| `openid` | The OIDC issuer the stack publishes | Suites that discover the token endpoint |
| `tenant` | The Entra tenant id | Suites that build authority URLs themselves |
| `legalTag` | The primary data partition's seeded legal tag | Storage and legal suites |
| `domain` | The entitlements domain the stack deployed (`entitlements_domain`) | Entitlements suites |
| `token` | The bearer token the caller supplies as `RESOLVER_TOKEN`: minted per run by the lane, or from `spi token` on a laptop | Access-token variables. No default allowed |
| `memberToken` | The bearer for the stack's member identity, a plain user seeded into `users` and each service's user group with no admin rights, supplied as `RESOLVER_MEMBER_TOKEN`: minted per run by the lane, or from `spi token --member` on a laptop | A caller with user-level entitlements only, such as `NO_ACCESS_USER_TOKEN` for the `NO_ACCESS_USER` in a suite's `required-roles.json`. No default allowed |
| `noAccessToken` | The bearer for the stack's no-access identity, which holds no entitlements, supplied as `RESOLVER_NO_ACCESS_TOKEN`: minted per run by the lane, or from `spi token --no-access` on a laptop | A caller with no entitlements at all, one the service should refuse outright. No default allowed |
| `role:<ROLE>:token` | The bearer for the identity the stack assigns to `ROLE` for this service, supplied as `RESOLVER_ROLE_<ROLE>_TOKEN`: minted per run by the lane, or from `spi token --role <service>:<ROLE>` on a laptop | A caller the suite's `required-roles.json` names that the deploy, member, and no-access identities can't play, such as `ADMIN`. `ROLE` is uppercase letters, digits, and underscores. No default allowed |
| `role:<ROLE>:id` | The client id of that identity, from `test_roles.<service>.<ROLE>` in the stack's facts | A suite that needs the caller's id as well as its bearer. No default allowed |
| `static` | The literal `value` | Fixed settings such as an environment label |
| `template` | The `value` with `${OTHER}` references to the suite's other bindings, rendered last; never to another `template` or a `keyvault:` binding | A URL built from the gateway and a fixed path |
| `user` | Nothing from the stack; the caller's shell supplies it, or the declared `default` | A setting only a developer changes |
| `keyvault:<name>` | The named secret, from a secrets file the caller passes to the resolver; the lane fetches it from the environment's vault | Secrets other than access tokens, such as Elasticsearch credentials. For an access token, use `token` |
| `forward:<target>:host` | Where the forward answers: `localhost` in the lane, or the host the caller passes with `--forward-host` | The host of a service the suite declares in `forwards`, such as `ELASTIC_HOST` |
| `forward:<target>:port` | The port the stack publishes for the target | The matching port, such as `ELASTIC_PORT` |

### Values and defaults

- Values from the stack, the caller, or a vault never appear in the file.
- `static` and `template` bindings carry a `value`.
- `user` and the seven sources the stack publishes (`gateway`, `gatewayHost`, `partition`, `openid`, `tenant`, `legalTag`, `domain`) accept a `default`, used when nothing else supplies a value. `token`, `memberToken`, `noAccessToken`, `role:<ROLE>:token`, `role:<ROLE>:id`, `keyvault:<name>`, `forward:<target>:host`, `forward:<target>:port`, `static`, and `template` don't.

A nonempty value in the caller's environment takes precedence over the descriptor; an empty value counts as unset. That's how a developer points a suite at a service running on their laptop without editing the descriptor.

### System properties

Bindings reach the suite as environment variables, and `mavenArguments` reach Maven unchanged, so `${env.NAME}` in an argument is never expanded. A suite that reads a value only with `System.getProperty` needs the property mapped from the environment in its `pom.xml`:

```xml
<plugin>
  <groupId>org.apache.maven.plugins</groupId>
  <artifactId>maven-surefire-plugin</artifactId>
  <configuration>
    <systemPropertyVariables>
      <NAME>${env.NAME}</NAME>
    </systemPropertyVariables>
  </configuration>
</plugin>
```

A suite that runs its tests through Failsafe takes the same `systemPropertyVariables` block under `maven-failsafe-plugin`. Upstream owns the `<service>-acceptance-test` module, so a mapping it lacks belongs in an upstream merge request, not in the fork.

## Create and validate a descriptor

1. Find the variables each suite reads. Upstream suites read them with `System.getenv` or `System.getProperty`; search the suite's `src/test` for both. The Azure module's README under `testing/` usually lists them. A variable read with `System.getProperty` also needs the mapping in [System properties](#system-properties).
2. Bind each variable. Use `gateway` for the stack base URL, `partition` for the primary data partition name, `token` for access tokens, `memberToken` for a caller with user-level entitlements only, and `noAccessToken` for a caller with none; the [table](#bindings) covers the rest. If no source fits, the suite needs something the stack doesn't publish. Open an issue on the stack instead of adding a `user` binding with a default, because a default stays in the file after the reason for it is gone.
3. Set `timeoutMinutes` from a real run's duration, plus margin.
4. Check the contract:

    ```bash
    python3 .github/actions/acceptance-resolver/resolve.py --contract-only \
      --descriptor .spi/service.yaml --report /dev/stdout
    ```

    Exit 0 prints the suites the image will include. Exit 2 names the problem.

5. Resolve the descriptor against a stack environment:

    ```bash
    spi info --json > facts.json
    export RESOLVER_TOKEN=$(spi token)
    export RESOLVER_MEMBER_TOKEN=$(spi token --member)         # only if a suite binds memberToken
    export RESOLVER_NO_ACCESS_TOKEN=$(spi token --no-access)   # only if a suite binds noAccessToken
    export RESOLVER_ROLE_ADMIN_TOKEN=$(spi token --role secret:ADMIN)   # one per role:<ROLE>:token a suite binds
    (
      set -euo pipefail
      python3 .github/actions/acceptance-resolver/resolve.py --contract-only \
        --descriptor .spi/service.yaml --report suites.json > /dev/null
      for suite in $(jq -r '.contract.suites | keys[]' suites.json); do
        python3 .github/actions/acceptance-resolver/resolve.py --mode run --suite "$suite" \
          --descriptor .spi/service.yaml --facts facts.json \
          --env-file "$suite.env" --report "$suite-report.json"
      done
    )
    ```

    The suite names come from the contract report, the same source the lane uses. Each suite gets an env file, `<suite>.env`, and a report, `<suite>-report.json`. The subshell stops at the first resolver failure and returns its exit code without closing your terminal. A descriptor with `keyvault:<name>` or `keyVaultBindings` also needs `--secrets <file>`, a JSON object of secret name to value that you fetch from the vault yourself; without it, run mode exits 3 for those bindings. A suite that declares `forwards` resolves its host to `localhost`; when the suite runs in Docker Desktop or Podman, which can't reach the laptop's `localhost`, add `--forward-host host.docker.internal` or `--forward-host host.containers.internal`.

    Run mode is what the lane uses: when a binding has no value, it exits 3 and names every such binding. While iterating against a personal stack, `--mode bind` warns instead.

    An env file can contain a token. Pass it to `docker run --env-file` and never `source` it, which would run the token as shell.

6. Commit the descriptor and open a pull request.

    A pull request that changes only the descriptor runs the full build, because Check Paths treats `.spi/` as build-relevant. The acceptance image is built on that pull request.

    **Expected result:** in that build, the Docker Build job's "Acceptance Image" step passes, which confirms every declared path exists. Once the repository is onboarded, the Deploy and Test job runs each suite, and the Validation Summary comment reports one result line per suite.

## Run suites locally

Run the suites through the acceptance image, the same way the lane does. You need:

- An acceptance image built from a commit that includes the descriptor and every suite you want to run. The Docker Push job publishes one for pushes and same-repository pull requests that trigger a build, and prints its tag: `sha-` followed by the first twelve characters of the commit hash. The digest from the same job works too.
- The env files and reports from step 5, resolved from the same descriptor.

```bash
image="ghcr.io/<org>/<service>-acceptance:sha-<short-sha>"
for suite in $(jq -r '.contract.suites | keys[]' suites.json); do
  suite_args=()
  while IFS= read -r arg; do suite_args+=("$arg"); done < <(jq -r '.contract.arguments[]' "$suite-report.json")
  docker run --rm --env-file "$suite.env" -e SUITE_DIR="$(jq -r .contract.test_dir "$suite-report.json")" \
    "$image" ${suite_args[@]+"${suite_args[@]}"} || { echo "suite $suite failed"; break; }
done
```

Each suite runs from its declared path with its declared arguments, both read from its report; the image runs Maven or pytest by the suite's type. The arguments go through an array, as they do in the lane, so an argument such as `-Dtest=*Test` reaches the runner as one token instead of being expanded by the shell. The loop stops at the first failing suite, as the lane fails when any suite fails, and runs in Bash 3.2 and zsh alike.

## Component Governance inputs

The descriptor also carries the inputs of the Component Governance pipeline, in an optional `componentGovernance` section: the fork's OSDU community `upstream` URL, and where the defaults do not fit, the published `image` name, the shipped `module`, its Maven `profiles` and `ignoreDirectories`. The resolver checks the section with the rest of the file but does not use it to run suites. The [Component Governance runbook](component-governance.md) explains each key.

## Common mistakes

- **A `user` binding with a default token.** A default is stored in the repository, so a default token is a secret committed to the file. Use `token`.
- **`mavenArguments` or `pytestArguments` as one string.** The resolver refuses `"-pl x -am test"`, since an argument may not contain whitespace. Write the array.
- **A path outside the suites.** The image contains only the declared directories plus `.mvn` and `.spi`. A suite that reads `../shared` passes on a laptop and fails in the image.
- **A suite name with capitals or underscores.** Names must match `^[a-z][a-z0-9-]{0,31}$`.
