# ADR-030: CodeQL Summary Job Pattern for Required Status Checks

## Status

**Accepted** - 2025-10-29

## Context

Fork repositories hit permanent PR blocks when combining the CodeQL workflow with GitHub repository rulesets due to two mismatches:

- **Required status check name mismatch.** Initialization rulesets require a status check named `"CodeQL"`:

```json
{
  "type": "required_status_checks",
  "parameters": {
    "required_status_checks": [
      {"context": "CodeQL"}
    ]
  }
}
```

  The CodeQL workflow exposed different job names: `"Check if Code Changes Present"` (always runs), `"Detect Project Languages"` (conditional), and `"Analyze Code"` (conditional). When PRs modified only configuration files (such as `dependabot.yml` or workflows), CodeQL skipped analysis, no `"CodeQL"` check reported, and the PR stayed `BLOCKED` indefinitely.

- **`code_scanning` ruleset rule blocking config-only PRs.** The default branch protection ruleset included a `code_scanning` rule:

```json
{
  "type": "code_scanning",
  "parameters": {
    "code_scanning_tools": [{
      "tool": "CodeQL",
      "security_alerts_threshold": "high_or_higher",
      "alerts_threshold": "errors"
    }]
  }
}
```

  This rule requires a SARIF upload on every PR. When analysis skipped config-only or Markdown-only PRs, no SARIF uploaded and even admin override (`gh pr merge --admin`) failed:

```
Code scanning is waiting for results from CodeQL for the commits...
```

Template sync PRs (Dependabot and workflow updates) and `.github/` Dependabot PRs could not merge without manual ruleset edits, leaving forks with inconsistent branch protection.

## Decision

**`.github/template-workflows/codeql.yml` reports through an always-running `CodeQL` summary job, `.github/rulesets/default-branch.json` removes the `code_scanning` rule while retaining the `"CodeQL"` required status check, and both language detection and analysis exclude generated build directories.**

### CodeQL summary job

GitHub Actions cannot rename jobs dynamically, and rulesets match job check contexts rather than whole workflows. Adding a summary job named `CodeQL` consolidates the conditional jobs (`needs: [check-paths, detect-languages, analyze]`) with `if: always()` so it runs even when analysis is skipped. Future checks can be folded into this summary without changing fork rulesets.

- Fails if `check-paths` did not succeed.
- Reports success when `needs.check-paths.outputs.should-run` is `"false"` (Markdown-only changes).
- Fails if `analyze` fails, is cancelled, or did not run despite non-Markdown changes.

```yaml
CodeQL:
  name: CodeQL  # Job name becomes the check context
  runs-on: ubuntu-latest
  needs: [check-paths, detect-languages, analyze]
  if: always()  # Executes even when analysis skips
  steps:
    - name: Report CodeQL Status
      run: |
        # Validate check-paths succeeded
        if [ "${{ needs.check-paths.result }}" != "success" ]; then
          exit 1
        fi

        # Markdown-only changes: Report success
        if [ "${{ needs.check-paths.outputs.should-run }}" = "false" ]; then
          echo "✅ CodeQL skipped - only Markdown files changed"
          exit 0
        fi

        # Code changes: Validate analysis completed
        if [ "${{ needs.analyze.result }}" = "failure" ] ||
           [ "${{ needs.analyze.result }}" = "cancelled" ]; then
          exit 1
        fi

        echo "✅ CodeQL checks completed successfully"
```

### Removal of the `code_scanning` ruleset rule

`.github/rulesets/default-branch.json` removes `code_scanning` and keeps `required_status_checks` with context `"CodeQL"`. Markdown is not an analyzed language, so `code_scanning` cannot be satisfied conditionally on Markdown-only PRs. The required status check verifies analysis ran on every non-Markdown change, while findings still appear in the Security tab for triage.

### Reuse across conditional workflows and template self-analysis

- **General required-check pattern.** The engineering system reuses the summary-job pattern for any required status check whose workflow is path-filtered or has conditional jobs. In `validate.yml`, the `Validation Summary` required check (`validation-summary` job) follows this design: `check-initialization` routes each PR to one of two PR triggers while the other stands down. The summary job repeats that routing because `always()` would otherwise let the standing-down lane report green for no build. Neither trigger carries `paths-ignore`, so the owning lane always starts and reports.
- **Template workflow scanning (#164).** Because the CodeQL actions extractor reads only `.github/workflows/`, the template previously missed analyzing `.github/template-workflows/*.yml` until a fork ran them. The template's own CodeQL workflow feeds a second job (`template-workflows`) into the same `CodeQL` summary. That job stages `.github/template-workflows/*.yml` where forks keep them, runs the forks' `security-extended` suite without uploading SARIF, and fails on any finding so template regressions fail before reaching a fork's required `CodeQL` check. Diff-informed analysis is disabled for `template-workflows` because staged paths never appear in a PR diff, which would otherwise restrict PR runs to non-dataflow findings.

### Build artifact exclusion

CodeQL language detection discovered generated Python files inside build directories (such as `build-aws/build-info.py`), tried to analyze them, and failed on malformed auto-generated code:

```
[ERROR] Failed to extract file /home/runner/work/partition/partition/provider/partition-aws/build-aws/build-info.py: 'name'
CodeQL detected code written in Python but could not process any of it.
```

Both `detect-languages` and `analyze` exclude build and generated directories.

**Language detection (`detect-languages` job):**

```yaml
# Check for Python (exclude build directories and common generated code paths)
if [ -f "setup.py" ] || [ -f "pyproject.toml" ] || [ -f "requirements.txt" ] || \
   find . -name "*.py" \
     -not -path "./.*" \
     -not -path "*/build/*" \
     -not -path "*/build-*/*" \
     -not -path "*/target/*" \
     -not -path "*/dist/*" \
     -not -path "*/__pycache__/*" \
     -not -path "*/.venv/*" \
     -not -path "*/venv/*" \
     -not -path "*/node_modules/*" | grep -q .; then
  LANGUAGES=$(echo "$LANGUAGES" | jq -c '. + ["python"]')
fi
```

**CodeQL configuration (`analyze` job):**

```yaml
- name: Initialize CodeQL
  uses: github/codeql-action/init@v4
  with:
    languages: ${{ matrix.language }}
    queries: security-extended
    build-mode: none
    config: |
      paths-ignore:
        - '**/build/**'
        - '**/build-*/**'
        - '**/target/**'
        - '**/dist/**'
        - '**/__pycache__/**'
        - '**/.venv/**'
        - '**/venv/**'
        - '**/node_modules/**'
        - '**/.pytest_cache/**'
        - '**/.mypy_cache/**'
```

### Rollout to existing forks

Rulesets are synced rather than edited by hand. `.github/rulesets/default-branch.json`, `integration-branch.json`, and `copilot-code-review.json` sync to every fork, and `settings-apply.yml` reconciles live rulesets on schedule and dispatch. Forks created with `code_scanning` lose that rule on the next reconciliation while template sync delivers the updated `.github/template-workflows/codeql.yml`.

## Consequences

### Positive

- Config-only and Markdown-only PRs merge without manual intervention while CodeQL analyzes code changes and reports findings to the Security tab.
- Template workflow changes are scanned with `security-extended` before reaching forks.
- Build and cache directories no longer trigger false Python extraction failures.

### Negative

- Threshold blocking is lost: a fork cannot block merge on high-severity alerts through the ruleset, so teams triage findings during review. The summary job can check alert severity later if needed.
- Any real Python code stored under excluded directory names (`build`, `build-*`, `target`, `dist`, `__pycache__`, `.venv`, `venv`, `node_modules`, `.pytest_cache`, `.mypy_cache`) is skipped by detection and analysis.

## Alternatives Considered

- **Upload an empty SARIF file when analysis skips.** Running `github/codeql-action/upload-sarif@v4` with `sarif_file: empty.sarif` when `needs.check-paths.outputs.should-run == 'false'` satisfies `code_scanning` and keeps alert-threshold blocking. Rejected for adding maintenance overhead and uploading misleading empty scan data without real security gain over status checks.
- **Rename `check-paths` to `CodeQL`.** Avoids adding a new job; rejected because it hides what `check-paths` does, reports green even when analysis never ran, and leaves the `code_scanning` block unresolved.
- **Workflow-level required checks.** Would avoid job-level check wiring; rejected because GitHub rulesets support only job check contexts, not whole workflows.
- **Keep `code_scanning` and override config-only PRs manually.** Preserves strict alert-threshold enforcement; rejected because it breaks Dependabot and template sync automation, fails even under `gh pr merge --admin`, and adds no coverage for non-code config files.

## References

- [ADR-010: YAML-Safe Shell Scripting Pattern](010-yaml-safe-shell-scripting.md) (used in summary job)
- [ADR-028: Workflow Script Extraction Pattern](028-workflow-script-extraction-pattern.md) (influenced job structure)
- GitHub Issue: PR blocking on template sync (2025-10-29); template workflow scanning (#164)
- Production testing: `danielscholl-osdu/partition`, `danielscholl-osdu/entitlements`
- [GitHub Docs: Repository rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets)
- [GitHub Docs: CodeQL code scanning](https://docs.github.com/en/code-security/code-scanning/introduction-to-code-scanning/about-code-scanning-with-codeql)

---

[← ADR-029](029-github-app-authentication-strategy.md) | :material-arrow-up: [Catalog](index.md)
