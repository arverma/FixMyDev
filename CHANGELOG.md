# Changelog

## Unreleased

- Fix: runtimes playbook told agents to run `jenv rehash --help`, which performs a rehash on tested jenv instead of printing help. Now uses `jenv help rehash`; regression check and scenario added.
- Fix: homebrew playbook no longer implies `brew install NAME` records install intent (tested: it only warns); resolve command names to formula names first.
- Validation done: read-only flag/subcommand check of the playbook commands against installed brew, mole, uv, pip-audit, jenv, gcloud, docker and sqlite3 on one macOS machine; 16 scenarios run text-only with and without the skill using Claude Sonnet subagents (n=1 per scenario, graded by hand). Not yet run in a real tool-using Claude Code or Codex session.

## 0.1.0 (initial draft)

- macOS-first workstation maintenance skill with audit, plan, apply and verify modes
- Homebrew, Python, runtimes, storage, migration, security, recovery and reporting playbooks
- Explicit approval gates and proactive maintained-alternative research
- Synthetic regression scenarios and offline repository structure checks
- Installation guidance for local Claude Code and Codex

Live-host and cross-agent behavior testing is pending; this is not a production-hardened release.
