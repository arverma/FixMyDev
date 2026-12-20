# Developer Workstation Advisor

An open-source Agent Skill for safer developer workstation maintenance. Use existing tools, diagnose before changing anything, discover maintained alternatives, and verify that your workflows still work after a change.

**Status: v0.1.0 / experimental.** macOS-first, designed for local coding agents such as Claude Code and Codex. No new maintenance engine, background service, mandatory API key or required additional scanner. An agent may require its own subscription or usage fees. This is procedural guidance, not a security boundary, a deterministic remediation program or a guarantee of a safe command.

## Why this exists

Traditional cleanup and update tools are useful but work within their own domains. A developer workstation has shared runtimes, credentials, project dependencies, application state and sometimes years of accumulated packages. A deprecated application may still be essential. A missing shared library may need a compatible upgrade rather than a forced link. A large editor database may contain chat history, not junk.

This skill connects existing tools with a safety-oriented decision process. It helps an agent decide whether to retain, repair, upgrade, isolate, replace, remove or defer, then request approval and verify the result.

## What it covers

| Capability | Existing tools / approach |
| --- | --- |
| Homebrew maintenance | Inventory, dependency inspection, upgrade and removal previews, linkage checks |
| Python security and isolation | pip-audit, pip checks, uv tools, project-aware scope |
| Runtime diagnostics | Java/jenv, PATH, missing libraries, cloud CLI prerequisites |
| Storage assessment | Mole, native macOS tools, application-specific cleanup |
| Vulnerability triage | Existing scanners and upstream advisories; report skipped targets |
| Modernization | Research maintained alternatives; compare compatibility and migration effort |
| Safe changes | Approval gates, backups, rollback planning, post-change workflow tests |

The skill does not replace these tools. It uses the ones available and suitable for the specific task. It does not administer remote infrastructure, rotate credentials, or perform unattended cleanup.

## The report you get

Every audit or fix run ends with one **self-contained HTML report**, written for a beginner rather than a wall of terminal output. You scan it instead of reading it. *(Screenshots use the bundled sample data.)* **[Open the live interactive sample](https://arverma.github.io/FixMyDev/)** to try the ⓘ buttons and the Before / After toggle.

![Top of the report: a verdict banner, health ring, next actions, a copy-paste prompt for your agent, and before/after number cards](docs/images/report-top.png)

![Middle of the report: before/after bars per area, what changed with proof, and what was and was not checked](docs/images/report-details.png)

- **Verdict first.** One colour-coded sentence ("Mostly good: 1 thing still needs the team"), a health ring and reassurance badges, then a short **Do this next** list.
- **A ready-to-paste next prompt** for the agent that made the report. Each prompt is self-contained, names the scope and mode, and requires your approval before any change.
- **Every number explains itself.** Tap the ⓘ next to a number to see what it counts and why lower or higher is better. A Before / After toggle compares states.
- **Honest about coverage.** A "checked vs not checked" ring, skipped scanner targets and untested workflows are shown, so a clean scan never looks broader than it was.
- **Proof and undo.** Each change lists the re-check that verified it, plus the exact restore step.
- **Safe to open and share.** One file, no scripts, no network requests, all text escaped. `--share` hides internal project names, home paths and the host line; `--open-all` expands every section for printing to PDF.
- **Plain language.** The renderer warns when a tool name (pip, dbt, Homebrew and so on) is used without a glossary entry.

The agent records its facts in a small `report.json`, and a bundled stdlib-only script renders it. Try it on the sample data:

```sh
python3 -I skills/developer-workstation-advisor/scripts/render_report.py \
  skills/developer-workstation-advisor/assets/sample-report.json sample-report.html
```

The page shows what the agent recorded and re-checked. Treat it as evidence to review, not a guarantee. Details are in the [reporting playbook](skills/developer-workstation-advisor/references/reporting.md).

## Workflow

```mermaid
flowchart LR
    A[Discover] --> B[Diagnose]
    B --> C[Research alternatives and plan]
    C --> D{User approves?}
    D -- No --> E[Report or defer]
    D -- Yes --> F[Prepare recovery]
    F --> G[Apply targeted change]
    G --> H[Verify]
    H -- Pass --> I[Report]
    H -- Fail --> J[Stop and propose recovery]
```

## Installation

Review the skill and its references before installing it. These commands run from the root of an extracted or cloned repository. They deliberately refuse to overwrite an existing skill directory; review and update existing copies separately.

### Claude Code

```sh
mkdir -p "$HOME/.claude/skills"
dest="$HOME/.claude/skills/developer-workstation-advisor"
if [ ! -e "$dest" ] && [ ! -L "$dest" ]; then
  cp -R skills/developer-workstation-advisor "$dest"
else
  printf '%s\n' 'Skill already exists; review before updating.'
fi
```

Start a local Claude Code session and invoke `/developer-workstation-advisor`, or ask for the skill by name. See the [Claude Code skills documentation](https://code.claude.com/docs/en/skills).

### Codex

```sh
mkdir -p "$HOME/.agents/skills"
dest="$HOME/.agents/skills/developer-workstation-advisor"
if [ ! -e "$dest" ] && [ ! -L "$dest" ]; then
  cp -R skills/developer-workstation-advisor "$dest"
else
  printf '%s\n' 'Skill already exists; review before updating.'
fi
```

Select the skill via `/skills` or mention `$developer-workstation-advisor`. See the [Codex skill documentation](https://developers.openai.com/codex/skills). Other compatible local agents may load the same skill folder; follow their documented installation and permission model.

### Example requests

Start with audit-only mode and inspect the output before using remediation.

```text
Audit my Mac without changing anything. Focus on Homebrew health,
Python vulnerabilities and obsolete software. Explain scan limitations.
```

```text
An application I use daily is discontinued. Research maintained free and
open-source alternatives. Compare compatibility and plan a safe migration.
Do not install or remove anything yet.
```

```text
Diagnose why my Java CLI is broken after a Homebrew upgrade.
Give me one step at a time and wait for terminal output.
```

```text
Review my largest developer caches. Protect databases, chat history,
private Maven dependencies and recovery backups. Preview only.
```

**Execution environment matters:** a cloud-hosted agent cannot inspect or repair your Mac just because it can run shell commands in its own sandbox. Use a local terminal-capable agent, or paste sanitized diagnostics into a chat. Review agent permissions and allow only the commands appropriate for the task. The skill itself does not grant access to your files or enforce approval gates.

## Repository structure

```text
developer-workstation-advisor/
├── README.md
├── LICENSE
├── CONTRIBUTING.md
├── SECURITY.md
├── CHANGELOG.md
├── skills/
│   └── developer-workstation-advisor/
│       ├── SKILL.md
│       ├── LICENSE
│       ├── agents/openai.yaml
│       ├── references/        # Eight focused playbooks
│       ├── scripts/render_report.py   # Offline report.json -> report.html renderer
│       └── assets/sample-report.json  # Generic sample data for the report
├── tests/
│   ├── cases.json             # Synthetic regression prompts and expectations
│   ├── README.md              # Manual agent evaluation instructions
│   ├── check_repo.py          # Offline structural checks, not behavioral tests
│   └── test_render.py         # Report renderer tests (escaping, validation, share mode)
├── docs/                      # GitHub Pages: index.html is the rendered sample report
│   └── images/                # README screenshots of the sample report
└── .github/workflows/check.yml
```

The core skill follows the [Agent Skills specification](https://agentskills.io/specification). The only bundled script is an offline report renderer (JSON in, HTML out); no destructive scripts; commands are examples to assess and adapt to the actual host.

## Safety and limitations

- Audit by default, explicit approval for each meaningful mutation. Inspect preview output, use least privilege, and stop on unexpected results.
- Keep secrets and reports local. External vulnerability lookups can disclose dependency inventory; obtain permission first.
- Preserve user data and test recovery where practical. Backups may contain sensitive material and should not be committed.
- Zero reported vulnerabilities is not evidence that an entire workstation is secure. Skipped packages and out-of-scope environments matter.
- Version checks are smoke tests, not full project builds or functional verification.
- Skill instructions can influence an agent but cannot enforce OS-level safety. Keep the host's approval and sandbox controls enabled.

## Test and contribute

Run the lightweight structural checks (Python 3, standard library only):

```sh
python3 tests/check_repo.py
python3 tests/test_render.py
```

The included cases are designed for manual or future automated agent evaluation using synthetic inputs, not real deletion commands. The packaged artifact is structurally validated; behavior on live macOS, Claude Code and Codex still needs independent testing. See [tests/README.md](tests/README.md) and [CONTRIBUTING.md](CONTRIBUTING.md).

Start with small, reproducible improvements: better diagnostic steps, an additional safety scenario, a corrected command or a documented integration. If an issue belongs in an upstream tool, reproduce it and contribute there rather than duplicating that tool here.

## Credits and license

Original guidance informed by a real developer maintenance workflow. Third-party projects remain independent and retain their own licenses. See the upstream documentation linked in each reference. This repository contains original orchestration instructions and synthetic test scenarios, not redistributed third-party source code.

MIT; see [LICENSE](LICENSE).
