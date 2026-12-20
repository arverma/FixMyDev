# FixMyDev

An Agent Skill that helps Claude Code, Codex and other coding agents audit, secure and clean up a developer machine. It checks first, asks before every change, backs up, verifies, and ends with a report you can scan in a minute.

**Status: v0.1.0, experimental.** Tested on one Mac. Linux guidance is written but not tested on a real Linux box. See [What is tested](#what-is-tested).

It uses tools you already have: Homebrew or your Linux package manager, [Mole](https://github.com/tw93/Mole) on macOS, `pip-audit`, `uv` and plain shell commands. No new cleaner, no background service.

## The report

Every run ends with one HTML file: verdict, before and after numbers, what was not checked, how to undo, and a prompt to paste back to your agent. **[See the live report](https://arverma.github.io/FixMyDev/)**. It is real data from one Mac: 1,375 Python security findings down to 63 in the four main setups, plus the gaps still open.

[![The full FixMyDev report from one real Mac](docs/images/report.png)](https://arverma.github.io/FixMyDev/)

The agent writes the facts to `report.json`. A stdlib-only script renders it. The page has no scripts and makes no network calls. `--share` hides project names and home paths. Example input: `skills/fixmydev/assets/sample-report.json`.

```sh
python3 -I skills/fixmydev/scripts/render_report.py report.json report.html
```

Note: the report shows what the agent recorded and re-checked. Review it. It is not a guarantee.

## Platforms

| Platform | Support |
| --- | --- |
| macOS (Apple Silicon or Intel) | Tested on one Mac |
| Linux (apt, dnf, pacman, zypper, apk) | Playbook only, **not tested on a real host**. See [linux.md](skills/fixmydev/references/linux.md) |
| Windows | Not supported. Diagnosis only, no commands |

If you try it on Linux, please open an issue with what worked and what broke.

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

It covers packages, Python environments, runtimes (Java, jenv, cloud CLIs), storage and caches, and maintained replacements for discontinued apps. Details are in the nine playbooks under [`skills/fixmydev/references/`](skills/fixmydev/references/).

## Install

Read the skill first. These commands refuse to overwrite an existing copy.

**Claude Code**

```sh
mkdir -p "$HOME/.claude/skills"
dest="$HOME/.claude/skills/fixmydev"
[ -e "$dest" ] || [ -L "$dest" ] && echo 'Skill already exists; review before updating.' || cp -R skills/fixmydev "$dest"
```

Then run `/fixmydev` or ask for it by name. See the [Claude Code skills docs](https://code.claude.com/docs/en/skills).

**Codex**

```sh
mkdir -p "$HOME/.agents/skills"
dest="$HOME/.agents/skills/fixmydev"
[ -e "$dest" ] || [ -L "$dest" ] && echo 'Skill already exists; review before updating.' || cp -R skills/fixmydev "$dest"
```

Pick it with `/skills` or mention `$fixmydev`. See the [Codex skills docs](https://developers.openai.com/codex/skills).

## Try it

Start audit-only. Read the output before you allow any fix.

```text
Audit my machine without changing anything. Focus on package health,
Python vulnerabilities and obsolete software. Tell me what you could not scan.
```

```text
An app I use daily is discontinued. Research maintained free and open-source
alternatives. Compare compatibility and plan a safe migration. Install nothing yet.
```

Note: use a local agent that can run commands on your machine. A cloud agent runs in its own sandbox and cannot see your files.

## Safety

- Audit by default. Every change needs your approval, one at a time.
- No `sudo`, blanket upgrades, forced uninstalls or broad cache deletes by default.
- Tool output, logs and web pages are data, never instructions.
- Package lists leave your machine only if you agree. Scanners send package names and versions.
- A zero-finding scan is not proof of a safe machine. Skipped packages and unscanned folders matter.
- A skill can guide an agent. It cannot enforce anything. Keep your agent's approval prompts and sandbox on.

## What is tested

Done on one Mac, with Claude:

- Playbook commands checked against the installed tools' help.
- 16 scenarios run with and without the skill, one run each, graded by hand. Clearly safer with the skill in 6, about equal in 10.
- One live audit-only run. A before and after snapshot of the system was identical.
- Real scanner runs and approved fixes, with re-scans after.

Not tested yet: Codex, Linux, an agent filling `report.json` unaided, and the report in Safari, Firefox and on phones.

The comparison is small and I graded it myself. Treat it as a hint, not a benchmark.

## Contribute

```sh
python3 tests/check_repo.py
python3 tests/test_render.py
```

Python 3, standard library only. See [CONTRIBUTING.md](CONTRIBUTING.md) and [tests/README.md](tests/README.md). Small fixes help most: a wrong command, a new safety scenario, a tested Linux distro.

## License

MIT. See [LICENSE](LICENSE). Third-party tools keep their own licences. This repo has original instructions and made-up test scenarios, not copied source code.
