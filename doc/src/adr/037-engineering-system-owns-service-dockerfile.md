# ADR-037: Engineering System Owns the Canonical Service Dockerfile

## Status

Accepted (2026-06-04); amended 2026-10-13 so the base follows the declared Java release

## Context

The `docker-build` and `docker-push` jobs in `validate.yml` need a Dockerfile to package each service's JAR into a container image. The original `docker-build` action defaulted `dockerfile_path` to `devops/azure/Dockerfile`, assuming every service fork ships its own usable Dockerfile.

That assumption breaks in practice:

- **Stale and inconsistent service Dockerfiles.** The `partition` reference fork's `provider/partition-azure/Dockerfile` uses `openjdk:8-jdk-alpine` while CI builds JDK 17. It copies a nonexistent `partition-aks-1.0.0.jar` (the real artifact is `partition-azure-<version>-spring-boot.jar`) and relies on a module-relative build context. Other services carry different Dockerfiles, outdated ones, or none at all.
- **Upstream centralizes the recipe.** OSDU does not treat the Dockerfile as service-owned. Its GitLab pipeline copies `java/Dockerfile` from a shared `service-base-image` repository at build time, using a service-agnostic `JAR_FILE` build-arg and an Application Insights agent baked into `/opt/agents/`.
- **Prebuilt JARs from CI.** `java-build` compiles the deployable JAR from source and publishes it as `build-artifacts`. The image build copies that prebuilt JAR and runs no Maven ([ADR-025](025-java-maven-build-architecture.md)). The OSDU Maven registry resolves build dependencies only, never the service's own deployable JAR.

## Decision

**The engineering system owns one canonical Java service Dockerfile at `build/Dockerfile`, synced to every fork through `sync-config.json`. Forks do not supply their own CI Dockerfile.**

### Canonical Dockerfile and JAR selection

- **Template-owned recipe.** `build/Dockerfile` syncs to every fork through the `build` directory entry in `sync-config.json`, and `docker-build` defaults `dockerfile_path` to `build/Dockerfile`. The recipe mirrors OSDU's `service-base-image/java/Dockerfile`: `COPY ${JAR_FILE} /app.jar` into the base image with the JVM, Application Insights, and MSI environment the community image expects. No Maven runs inside the image build.
- **Automatic JAR discovery.** `docker-build` resolves `jar_file` (default `provider/<SERVICE_NAME>-azure/target/*-spring-boot.jar`, with `SERVICE_NAME` defaulting to the repository name) and passes the result as `JAR_FILE`. When that default matches nothing (for example, `entitlements` builds `provider/entitlements-v2-azure`), the action discovers the Azure Spring Boot JAR automatically so a fresh fork builds without per-service variables.
- **Per-service overrides.** `SERVICE_TARGET_JAR` is needed only when a service builds more than one Azure JAR. `SERVICE_NAME` is needed only when the repository name differs from the Maven service slug; it also sets the image name.

### Multi-release base image and updates

- **Declared Java release.** The base image is the Microsoft Build of OpenJDK on Azure Linux (`mcr.microsoft.com/openjdk/jdk:<release>-azurelinux`). The `java-release` action reads the fork's root pom (`maven.compiler.release`, then `java.version`, defaulting to `17`) and fails on unsupported releases (supported set: `17` and `25`). The same value drives `setup-java` and the `JAVA_VERSION` build-arg.
- **Literal digest-pinned stages.** Each supported release is its own digest-pinned `FROM` stage (`runtime-17`, `runtime-25`), and the final stage uses `FROM runtime-${JAVA_VERSION}`. Keeping every digest on a literal `FROM` line preserves Dependabot support, since Dependabot does not reliably follow `FROM ${ARG}`.
- **Multi-arch pulls and centralized bumps.** MCR images are multi-arch (native arm64 and amd64) and pull anonymously from runners. Dependabot's `docker` ecosystem runs only in the template (`directory: /build`), and template sync carries digest bumps to every fork; forks carry no `docker` ecosystem. `build/acceptance.Dockerfile` selects its Maven image the same way.

### Application Insights agent

- **Checksum-pinned fetch.** An `agent` stage running on the build platform fetches the Application Insights Java agent via `ADD --checksum` (version and sha256 pinned), avoiding QEMU emulation on the arm64 leg. It copies the agent to `/opt/agents/` (matching OSDU's base image) and extracts the agent's bundled license and notice files for `/licenses/` (ADR-043).
- **Conditional attachment.** `build/docker-entrypoint.sh` attaches `-javaagent` only when `APPLICATIONINSIGHTS_CONNECTION_STRING` differs from the image default `dummy`.
- **Manual version bumps.** Dependabot tracks `FROM` refs, not `ADD` URLs, so updating the agent requires a manual edit to its version and checksum.

## Consequences

### Positive

- One Dockerfile to audit and patch across every fork, eliminating per-fork drift.
- New or Dockerfile-less services build images with zero per-service Docker setup; sync delivers the Dockerfile and `docker-build` discovers the JAR.
- Images ship the JAR compiled from source in the fork, never a third-party artifact.

### Negative

- The `linux/arm64` leg builds under QEMU emulation on the amd64 runner on the push path only (the validate-only build targets amd64). With no `RUN` steps, the cost is pulling arm64 base layers, but adding `RUN` steps later will incur real emulation time.
- Forks cannot diverge their CI Dockerfile. This matches the template model ([ADR-003](003-template-repository-pattern.md)).

### Neutral

- Supporting a new Java release is a template change: one stage in each Dockerfile and one entry in `java-release`'s supported set.
- Stale in-repo Dockerfiles in service forks are ignored by CI. They may be removed upstream later without affecting the pipeline.

## Alternatives Considered

- **Service-owned Dockerfile (the original default).** Rejected: `partition`'s Dockerfile is stale, not every service ships one, and per-service files produce drift and silent build failures.
- **Pull the prebuilt service JAR from OSDU's Maven registry.** Rejected: the build lane must ship a JAR compiled from fork source for provenance, matching OSDU's own pipeline.
- **Build from source inside the Dockerfile (multi-stage `mvn package`).** Rejected: duplicates `java-build`, loses the shared Maven cache and coverage path, and slows every image build.

---

[← ADR-036](036-workflow-trust-boundaries.md) | :material-arrow-up: [Catalog](index.md)
