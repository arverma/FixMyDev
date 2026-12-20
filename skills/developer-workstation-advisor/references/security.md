# Vulnerability triage and audit coverage

## Match the scanner to the target

| Target | Existing tool or source |
| --- | --- |
| Homebrew formulae | `brew vulns --list-skipped`, if supported |
| Python distributions | `pip-audit` with explicitly selected environment paths |
| Supported project lockfiles | OSV-Scanner or ecosystem-specific auditor |
| Applications / casks | Official security advisories and release notes |
| Containers / images | Approved local image scanner such as Grype or Trivy, with correct scope |
| OS and system configuration | Native macOS status checks and official guidance; report separately |

Do not install these tools automatically or claim one scanner covers all software. Identify scanner version, data source, scan timestamp, target scope and network needs. Obtain consent before external queries that may disclose inventory, even if the tool is open source. Do not upload private package names, file paths, code, SBOMs or credentials to public scanners without explicit authorization. Use a local advisory database or offline scan when available; mark stale or unavailable data as incomplete. Download scanners only from trusted official distribution channels with approval.

[Homebrew vulnerability scanning](https://docs.brew.sh/Homebrew-Vulnerability-Management) documents formula coverage and skipped packages; it does not scan casks. [pip-audit](https://github.com/pypa/pip-audit) supports scoped Python audits; read its security model before auditing requirements that may trigger dependency resolution. [OSV-Scanner](https://google.github.io/osv-scanner/) has version-dependent command options; check installed help.

## Interpret findings accurately

Capture stdout, stderr and exit code separately. Some scanners return non-zero for findings; others also return non-zero for errors or incomplete results. Do not treat an empty output, a failed command or exit status alone as a clean audit. Check warnings for unsupported package identities, rate limits, private packages, stale data and failed resolution. Report known eligible scope, scanned and skipped counts with the actual denominator; if the meaning is unclear, do not calculate a coverage percentage.

Distinguish reported finding instances from distinct advisories, affected packages and independently exploitable vulnerabilities. Deduplicate alias IDs only when their relationship is known; do not add counts from overlapping scans. Compare before/after using the same scanner, target and equivalent scope, noting removed packages and changed databases. Zero findings means none were reported in that scope, not no risk.

For an advisory, verify package identity, version and vendor patch/backport evidence. Consider CVSS when available, relevant attack surface, whether vulnerable code is actually used, exposure, privileges, inputs, known exploitation and impact on the user's workflows. A developer workstation may hold infrastructure credentials; discuss conditional impact without claiming compromise or exposing secrets. Distinguish severity from local remediation priority and confidence. Do not attempt to exploit vulnerabilities to verify them.

## Remediate and verify

Prioritize applicable patched versions, compatible upgrades or maintained replacements, then isolation/removal when justified. Do not override pinned environments or patch vendor-owned files ad hoc. For unresolved findings, document reason, compensating controls, review trigger and relevant vendor update. For deprecation, research replacements (migration.md). For package-manager repair, read the appropriate playbook.

Re-audit after approved remediation and report both the change in findings and residual coverage. If exploitation or compromise is suspected, stop routine cleanup, preserve evidence and direct the user to their incident-response process. Do not destroy logs or rotate shared/production credentials as a maintenance step.
