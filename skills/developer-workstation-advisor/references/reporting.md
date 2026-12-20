# Findings, change approval and reporting

## Diagnostic response (interactive)

Use this format by default for one step:

- **Finding:** what the previous output actually establishes (and what it does not)
- **Next step:** the smallest focused diagnostic or proposed change
- **Command(s):** exact validated target; no unrelated operations
- **Effect:** read-only vs incidental metadata/log writes vs state-changing; network/privilege requirements
- **Verification:** what output or real workflow proves success; stop for result

Avoid overwhelming the user with an entire maintenance plan during a step-by-step session.

## Change approval card

Present before any meaningful mutation:

| Field | Content |
| --- | --- |
| Finding / evidence | Specific symptom or advisory, source/date, confidence |
| Decision | Retain / repair / upgrade / isolate / replace / remove / defer |
| Target | Exact package, validated file path or app version |
| Impact | Expected benefit, dependencies, downtime, privacy and possible loss |
| Preview | Relevant output, limitations and unexpected changes |
| Recovery | Backup scope/location class, verification, restore limitations |
| Action | Exact command or UI operation, permissions and network needs |
| Success criteria | Targeted smoke test and user-required workflow |
| Approval | Pending / granted for this action / declined |

Do not proceed on a pending approval or silently expand its scope.

## Final audit summary

Include date, host scope (anonymized if shared), OS/architecture, package owners, tools/versions and execution mode. Report:

| Metric | Before | After | Scope / limitations |
| --- | --- | --- | --- |
| Known vulnerability findings | | | Scanner, scanned/skipped, exclusions |
| Dependency conflicts | | | Environment/path |
| Broken runtime or library checks | | | Which checks ran |
| Pending updates / deprecations | | | Data freshness, accepted exceptions |
| Storage use / reclaimed space | | | Same volume/units, backup overhead |

Then summarize:

- Changes actually applied, status and verification evidence
- Replacements considered, chosen option and rationale
- User workflows tested versus not tested
- Retained components, residual risk, incomplete scan coverage and blockers
- Backups retained, recovery verification status and user-approved retention review
- Recommended next action, including when no action is warranted

Do not claim that an audit establishes total system security, an installation proves functionality, a preview frees disk space, or a package removal proves its data is gone. Label assumptions and estimates. Keep reports local by default and sanitize examples before sharing publicly.
