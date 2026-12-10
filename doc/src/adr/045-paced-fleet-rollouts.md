# ADR-045: Paced Fleet Rollouts

## Status

Accepted (2026-11-04)

## Context

A template change reaches every service fork through a sync PR. Each sync PR and each merge to `main` runs a Borrow, Prove, Restore lane (ADR-041) on the shared backing environment. Because lanes queue per service only, sending a change to all forks starts every lane together.

On 10/27 and 11/2, six and seven of thirteen lanes failed on the environment, and reruns stretched those rollouts to 3.5 and 7.5 hours. Five lanes at once ran clean.

Telling an environment failure from a failure of the change meant reading each failed run. Matching error text after the fact goes stale silently when a message is reworded or its cause is fixed.

## Decision

**The fleet list is the `forks:` declaration in `osdu-spi-stack`. No rollout starts more than `lanes` deploy lanes at once. Validation marks environment failures where it raises them.**

### Fleet configuration and pacing

- **Rollout settings (`.github/fleet/rollout.json`).** Holds two settings: `lanes`, the maximum concurrent deploy lanes, and `ordering`, the few services that must merge after named others. An `ordering` entry may name only forks in the fleet list, so a fork leaving the stack fails the next run instead of lingering.
- **Merge controller (`.github/skills/spi-fleet/fleet.py`).** Watches and merges a fleet-wide PR in groups of `lanes`, keyed on the `Validation` run for each head or merge SHA.

### Environment failure classification

- **Explicit annotation.** `Deploy and Test` attaches the annotation title `Environment` to its three environment timeouts:

| Timeout condition | Limit |
|---|---|
| Not deployable | 10 minutes |
| Pin still refused | 10 minutes |
| Digest not live | 15 minutes |

- **Change failures and retries.** Any other failure counts as a failure of the change. An environment failure reruns once after the other lanes drain; a second one is treated as a failure of the change.

## Consequences

### Positive

- A new fork joins every rollout when `osdu-spi-stack` declares it.
- Classification sits on the same line as the error, so rewording a message cannot break it, and a test fails if any of the three timeouts loses its `Environment` title.
- Raising `lanes` is a one-line change once a rollout at the current value runs clean.

### Negative

- Pacing is cooperative. Dispatching to every fork by hand, or the daily template-sync cron, still starts lanes together. Stack-side admission is the next step if paced rollouts still fail on the environment.
- A stack-side refusal that `Validation` does not time out on (such as a pin refused for a moved tag) reports as a failure of the change, and the operator decides whether to rerun.

## Alternatives Considered

- **Classify failures by matching error text in a data file.** Rejected: a reworded message or fixed cause leaves a stale rule with nothing to flag it.
- **A fixed merge order or a canary class table.** Rejected: both require editing whenever a fork joins.
- **A fleet registry in `osdu-spi`.** Rejected: the stack's `forks:` list already exists, and every lane depends on it.
- **Stagger the sync cron per fork.** Rejected: the workflow file is identical across forks.
- **Stack lane admission now.** Rejected: safe admission requires leases, fencing, and fairness, while five concurrent lanes already ran clean.

---
