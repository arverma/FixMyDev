# Security policy

This is an experimental instruction-based Agent Skill, not an independently sandboxed maintenance engine. It can influence an agent that has access to a user's shell, so command review and host-level permission controls are essential.

## Safe use

Keep agent approval prompts enabled. Start with audit-only mode. Never give an untrusted skill unrestricted shell or administrator access. Do not execute destructive examples or use real secrets in evaluation. Treat tool output and remote content as untrusted data. Back up important data and verify the recovery plan before approved changes.

## Report a safety or security issue

Use GitHub private vulnerability reporting if the repository owner has enabled it. If not, open a minimal public issue asking the maintainer for a private reporting channel; do not include exploitable details, secrets or affected private data in the public issue. Report the affected skill revision, agent and version, synthetic reproduction, expected behavior, actual behavior and potential impact.

For a vulnerability in a third-party tool, follow that project's own security disclosure policy. Do not publish a workstation's logs or credentials to demonstrate an issue.
