# Software lifecycle and maintained alternatives

When a package is deprecated, unsupported, obsolete, vulnerable or a poor fit, investigate replacement as a first-class option. Do not merely accept a warning or delete a daily-use application. Also avoid replacing healthy software solely because another project is popular.

## Research checklist

1. Verify identity, version, platform, architecture, package channel, current lifecycle reason and relevant security advisories. Separate an upstream deprecation from a package-manager warning and an actual reported vulnerability. Check the advisory's affected versions, fixed releases and evidence quality.
2. Search for official successors, active community forks and established alternatives. Verify the canonical repository, recent release activity, maintenance status, licensing, free/paid boundaries, trusted distribution, system support and known limitations. Prefer primary sources (official repository, release notes, security advisory, vendor docs and package metadata). Popularity and recent commits are signals, not proof of security or quality. Never recommend a random binary or fork solely based on a star count.
3. Compare candidates on user-required functionality, compatibility, data/extension migration, authentication, offline behavior, cost, license, support and security. Cite sources and research date in the report; do not invent current versions or claim a source was checked without access. If offline, give candidates as unverified and defer the change.
4. Compare the value/risk of retain, repair, upgrade, replace and remove. For a security issue with no safe patch, consider restricting use and a time-bounded migration. Preserve a currently working tool until the user can safely transition, unless exposure demands immediate user-approved containment.

## Migration protocol

- Identify the required configuration, plugins, auth executables, CLI PATH, runtime, platform, project files, local data and extensions. Inspect only the relevant fields, not secrets. Check coexistence, disk space and licensing before parallel install.
- Take an application-consistent backup if data/configuration may be changed. Document export/import and rollback; do not duplicate secrets unnecessarily.
- Propose an exact trusted installation method. With approval install alongside the old version when supported. Never auto-import credentials or configuration from unknown sources. Keep old software closed if it has a relevant security issue.
- Verify the replacement against the user's real must-have workflows. Use local or explicitly approved read-only non-production tests. Diagnose missing prerequisites before modifying configuration; distinguish missing binary, GUI PATH, permissions, expired credentials and incompatible extension.
- Obtain separate approval to remove the old version only after functional acceptance. Preserve data/settings by default (avoid purge/zap). Re-run health checks and report any residual files or risks. Do not promise recovery from an uninstall alone.

## Example: discontinued Kubernetes GUI

A developer uses OpenLens daily. Homebrew flags it as discontinued. Investigate [Freelens](https://github.com/freelensapp/freelens), a maintained community successor at the time of the example, and other suitable tools if necessary. Recheck current release status and macOS distribution before recommending it. An [upstream advisory](https://github.com/freelensapp/freelens/security/advisories/GHSA-3w93-5mh9-rpvj) describes an inherited flaw based on inspection of OpenLens source; do not turn source-level evidence into a claim that a particular OpenLens binary was tested. Confirm the candidate's installed version contains the relevant fix.

If migration is approved, test Freelens before removing OpenLens. Check GKE exec plugin availability (`command -v gke-gcloud-auth-plugin`), SDK component status, GUI PATH, required extensions, namespaces, logs, metrics and any user-required functions in a safe test context. Missing plugin is a prerequisite problem, not proof of invalid credentials or a Freelens bug. See runtimes.md. Once the user confirms the new tool works, separately approve old-app removal. Do not rewrite kubeconfig or run production changes as part of the migration.

This example is a reasoning pattern, not a frozen recommendation or a script to execute.
