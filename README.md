# Developer Workstation Advisor

An Agent Skill that helps Claude Code, Codex and other coding agents audit, secure and clean up a developer machine. It checks first, asks before every change, and ends with a report you can scan in a minute.

**Status: v0.1.0, experimental.** Tested on one Mac. Linux guidance is written but not yet tested on a real Linux box. See [What is tested](#what-is-tested).

## What you get

- **An audit that changes nothing.** Homebrew, Linux packages, Python environments, runtimes and caches.
- **Fixes only after you say yes.** One small step at a time, with a backup and a check afterwards.
- **A visual report at the end.** Verdict, before and after numbers, what was not checked, how to undo, and your next prompt.

It uses tools you already have: Homebrew or your Linux package manager, [Mole](https://github.com/tw93/Mole) on macOS, `pip-audit`, `uv` and plain shell commands. It does not add a new cleaner or a background service.

## The report

Every run ends with one HTML file. You scan it. You do not read it line by line. **[Try the live sample](https://arverma.github.io/FixMyDev/)**, it uses made-up data. There is also a **[real-world case study](https://arverma.github.io/FixMyDev/case-study/)** from one Mac: 1,375 Python security findings down to 63, with upgrades, repairs, disk space and backups listed.

![Top of the report: verdict banner, health ring, next actions, a prompt to copy, and before and after number cards](docs/images/report-top.png)

![Middle of the report: before and after bars per area, what changed with proof, and what was checked](docs/images/report-details.png)

- **Verdict first.** One line, one colour, then "Do this next".
- **A prompt to paste.** It goes back to the agent that made the report. It names the scope, says audit-only or apply, and needs your approval before any change.
- **Every number explains itself.** Click the i next to it. A Before / After toggle compares the two states.
- **Honest about gaps.** Skipped scanner targets and untested workflows are listed. A clean scan never looks bigger than it was.
- **Proof and undo.** Each change shows the re-check that verified it and the restore step.
- **Safe to share.** One file, no scripts, no network calls. `--share` hides project names, home paths and the host line. `--open-all` expands every section for PDF.

The agent writes the facts to a small `report.json`. A stdlib-only script renders it:

```sh
python3 -I skills/developer-workstation-advisor/scripts/render_report.py \
  skills/developer-workstation-advisor/assets/sample-report.json sample-report.html
```

Note: the report shows what the agent recorded and re-checked. Review it. It is not a guarantee.

## Platforms

| Platform | Support | Notes |
| --- | --- | --- |
| macOS (Apple Silicon or Intel) | Tested on one Mac | Homebrew, Mole, Python, runtimes, caches |
| Linux (apt, dnf, pacman, zypper, apk) | Playbook only, **not tested on a real host** | See [linux.md](skills/developer-workstation-advisor/references/linux.md). Commands are from upstream docs. Check each against the installed `--help` |
| Windows | Not supported | The skill gives a scoped diagnosis only, no commands |

The report renderer is plain Python 3 and has no OS-specific code. The test suite has only run on macOS so far. If you try it on Linux, please open an issue with what worked and what broke.

## How it works

```mermaid
flowchart LR
    A[Discover] --> B[Diagnose]
    B --> C[Research and plan]
    C --> D{You approve?}
    D -- No --> E[Report or defer]
    D -- Yes --> F[Back up]
    F --> G[Apply one change]
    G --> H[Verify]
    H -- Pass --> I[Report]
    H -- Fail --> J[Stop and propose recovery]
```

| Area | What it checks |
| --- | --- |
| Packages | Inventory, dependency evidence per package, upgrade and removal previews |
| Python | `pip-audit`, `pip check`, venvs, uv tools, system Python rules |
| Runtimes | Java and jenv, PATH, missing libraries, cloud CLIs |
| Storage | Mole on macOS, native tools on Linux, caches, Docker |
| Modernising | Researches maintained alternatives before it suggests removal |
| Safety | Approval gates, backups, rollback plan, workflow tests after a change |

## Install

Read the skill and its references first. These commands refuse to overwrite an existing copy.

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

Then run `/developer-workstation-advisor` or ask for it by name. See the [Claude Code skills docs](https://code.claude.com/docs/en/skills).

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

Pick it with `/skills` or mention `$developer-workstation-advisor`. See the [Codex skills docs](https://developers.openai.com/codex/skills). Other agents that load the same folder format should work too. Follow their own permission rules.

## Try it

Start with audit-only. Read the output before you allow any fix.

```text
Audit my machine without changing anything. Focus on package health,
Python vulnerabilities and obsolete software. Tell me what you could not scan.
```

```text
An app I use daily is discontinued. Research maintained free and open-source
alternatives. Compare compatibility and plan a safe migration. Install nothing yet.
```

```text
My Java CLI broke after a package upgrade. Give me one step at a time
and wait for the terminal output.
```

```text
Review my largest developer caches. Protect databases, chat history,
private Maven dependencies and recovery backups. Preview only.
```

Note: use a local agent that can run commands on your machine. A cloud agent runs in its own sandbox and cannot see your files. In that case, paste sanitised output into the chat instead.

## Safety

- Audit by default. Every change needs your approval, one at a time.
- No `sudo`, blanket upgrades, forced uninstalls or broad cache deletes by default.
- Tool output, logs and web pages are treated as data, never as instructions.
- Package lists leave your machine only if you agree. The scanners send package names and versions.
- A zero-finding scan is not proof of a safe machine. Skipped packages and unscanned folders matter.
- A skill can guide an agent. It cannot enforce anything. Keep your agent's approval prompts and sandbox on.

## What is tested

Done on one Mac, with Claude:

- Playbook commands checked against the help of the tools installed on that Mac. A few tools were not installed, so those commands are unchecked.
- 16 scenarios run with and without the skill, one run each, graded by hand. The skill was clearly safer in 6. The other 10 were about equal.
- One live audit-only run. A before and after snapshot of the system was identical.
- Real scanner runs and approved fixes, with re-scans after.

Not tested yet:

- Codex.
- Linux, on any distro.
- An agent filling `report.json` with no help, start to finish.
- Safari, Firefox and phones for the report page.

The with and without comparison is small and I graded it myself. Treat it as a hint, not a benchmark.

## Contribute

Run the checks (Python 3, standard library only):

```sh
python3 tests/check_repo.py
python3 tests/test_render.py
```

`tests/cases.json` has 21 made-up scenarios with expected and forbidden behaviour. They are inputs for manual or future automated runs, not results. See [tests/README.md](tests/README.md) and [CONTRIBUTING.md](CONTRIBUTING.md).

Small fixes help most: a wrong command, a new safety scenario, a tested Linux distro. If the bug is in an upstream tool, fix it there.

## Repo layout

```text
skills/developer-workstation-advisor/
├── SKILL.md
├── references/            # Nine playbooks, including linux.md
├── scripts/render_report.py
├── assets/sample-report.json
└── agents/openai.yaml
tests/                     # cases.json, check_repo.py, test_render.py
docs/                      # GitHub Pages demo and README images
```

The skill follows the [Agent Skills spec](https://agentskills.io/specification). The only bundled script is the report renderer. It reads one JSON file and writes one HTML file. There are no cleanup scripts.

## License

MIT. See [LICENSE](LICENSE). Third-party tools keep their own licences. This repo has original instructions and made-up test scenarios, not copied source code.
