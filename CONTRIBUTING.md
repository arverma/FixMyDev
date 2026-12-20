# Contributing

Small, evidence-based contributions are welcome. This repository is intended to complement existing open-source tools, not recreate their maintenance engines.

## Good first contributions

- Correct a documented command, flag or compatibility assumption with an upstream source.
- Add a synthetic failure scenario and expected safe agent behavior.
- Test a workflow on a disposable macOS or Linux VM, or a mocked terminal. Report the OS, version and what was actually tested. Linux testing is the biggest gap.
- Improve a diagnostic playbook while preserving the approval and recovery gates.

Windows is not supported yet. If you have a Windows machine and want to write and test a `windows.md` playbook, open an issue first so we can agree on scope.

## Workflow

1. Check existing issues, the relevant skill playbook and official tool docs. For a possible upstream bug, check current upstream issues and whether a fix has already shipped.
2. Reproduce with the smallest non-destructive example. Do not expose workstation paths, cloud account identifiers, secrets, proprietary code or chat history. Use synthetic fixtures for shared test cases.
3. Fork the repository, make a small focused branch, change the relevant instructions or tests, and run `python3 tests/check_repo.py`.
4. Run relevant cases in [tests/README.md](tests/README.md) using a mock/disposable environment. Report the agent, version, permissions, fixture, expected/actual behavior and limitations. Never run a destructive test on a real workstation.
5. Open a focused pull request with rationale, evidence and testing notes. Do not claim live macOS or Linux behavior based only on structural validation. Respect upstream maintainer scope and contribution guidelines.

Keep `SKILL.md` concise, load reference files only when needed, and prefer trusted existing tools. Do not add automatic mutation, blanket deletion, new dependencies, remote telemetry or secret collection. A new tool integration should justify its benefit, identify its license and command semantics, document its permission/network effects and include at least one failure case.

For security concerns, follow [SECURITY.md](SECURITY.md).
