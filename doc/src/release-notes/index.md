# Release Notes

A milestone release records exactly which service versions, images and community commits were released together.

| Release | Date (UTC) | Community baseline | Services |
|:--|:--|:--|--:|
| [2.0.0](2.0.0.md) | 1 December 2026 | `master` after `release/0.30` | 13 |

## Versions

- **At a milestone**, every service takes the same new major version. A milestone follows a community release: when OSDU freezes a release, the services are cut from that code.
- **Between milestones**, each service releases on its own. Fixes and features are releases within the milestone's major, so versions move apart again. A breaking change moves that service alone to its next major version, so the next milestone's number can skip.
- **A service that joins** between milestones starts on the current milestone's major version.

## What a release page holds

Every page has the same sections in the same order.

| Section | Source |
|:--|:--|
| Summary, Highlights | Written |
| Platform baseline | Read from the released images |
| Services | `bom.json` and the test runs on `main` |
| What changed, Before you upgrade, Known limitations | Written, checked at the release tags |
| Community baseline | `bom.json` and the community repositories |
| Bill of materials | `bom.json`, image digests and one SBOM per service |

A change belongs under What changed only if it reaches an Azure image. Changes to community providers, community charts and tests stay in each service's changelog.

`bom.json` is attached to the milestone's [fleet release](../adr/046-fleet-release-bom.md).
