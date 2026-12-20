# Changelog

## Unreleased

- Real-world case study at `docs/case-study/` (Pages: `/case-study/`): 1,375 Python findings to 63 on one Mac, with upgrade, repair, disk and backup tables, a "left alone on purpose" list and a "How we know" strip. One short note says where the numbers come from. Renderer gains optional `phases`, `tables` (before/after rows, collapsible, stack on phones), `proof`, `bar_scale: "row"`, `ring_label`, a `kept` status and per-`group` bar scales; the health ring counts the first group only; later groups start collapsed; timeline entries are capitalised. Tests keep the page in sync and free of private terms. Fix: the badge said "Nothing broke" although an autoremove had removed kubectl (restored); it now says "Nothing left broken".
- `--share` also hides Windows home paths (`C:\Users\name`, `D:/Users/name`). Windows stays unsupported; CONTRIBUTING asks for a tester.
- Linux: new `linux.md` playbook (apt, dnf, pacman, zypper, apk; system Python rules; services, logs, disk; safe library checks), skill and description updated, two Linux scenarios, `/home/<user>` redaction in `--share`. Not tested on a real Linux host.
- Privacy: removed real project counts and database names from the sample report, demo page and screenshots. README rewritten in a shorter, plainer voice.
- Docs: `docs/index.html` (rendered from the sample data) is published through GitHub Pages as a live, interactive demo; a test fails if it drifts from `assets/sample-report.json`.
- Docs: README now shows the report (sample-data screenshots) and explains how it is made, shared and what it does and does not prove.
- Fix: collapsible sections did not collapse on screen (a print-only `content-visibility` rule leaked into screen styles), and the Before/After toggle made the page jump (it hid elements with `display:none`, changing page height, and focused a hidden radio above the viewport). Print rule is now print-only, toggle uses `visibility` and a fixed radio. Regression tests added.
- Report polish: health ring (areas healthy/fixed), CSS-only Before/After toggle, required copy-paste next prompts for the agent, compact phone header, larger touch target for the info button, partial/blocked areas must say what blocks them, `--share` (redacts private terms, home paths, host) and `--open-all` (for PDF) flags. Tests and playbook updated.
- Redesign (from a beginner-persona review): the report now opens with a verdict banner and reassurance badges, then a "Do this next" card; headline numbers are run totals only; per-area rows merge bars and status (the repeated status-tile section is gone); the "0 → 0" card is replaced by badges; after-bars are green when fixed and amber when still open. `verdict` and `next` are required. The renderer warns about unexplained jargon, and the reporting playbook adds plain-language rules.
- Fix: the dashboard's info note did not close when clicking outside it (it was a `<details>` popover). It is now a focusable element, so click/tap opens it and clicking elsewhere closes it, still with no scripts. Regression test added.
- Feature: every number in the dashboard has an "i" button (hover, click or keyboard; no scripts) explaining what it means. `info` text is required for each KPI card; tests cover it.
- Change: removed the cost/effort section from the final report and dashboard. Token use and price cannot be measured reliably by the agent, so the skill reports none rather than estimate. Data-sent-outside and side-effect disclosures remain in the limits list.
- Feature: the final report is now a visual, self-contained HTML dashboard (KPI cards, before/after bars, status tiles, coverage donut, timeline, cost cards) rendered offline from a small `report.json` by `scripts/render_report.py` (stdlib only, no network, no scripts in the page, all text escaped). Sample data, renderer tests (escaping, validation, direction of change) and CI step added. This is the first bundled script; it only reads one JSON file and writes one HTML file.
- Feature: every audit or remediation now ends with a written final report file (beginner-readable summary, glossary, before/after table, per-area detail, measured cost and effort, not-checked list, undo steps). Baseline must be captured before the first change. New scenario and checker regression. Motivated by a live run that had no end-of-run report.
- Fix: runtimes playbook told agents to run `jenv rehash --help`, which performs a rehash on tested jenv instead of printing help. Now uses `jenv help rehash`; regression check and scenario added.
- Fix: homebrew playbook no longer implies `brew install NAME` records install intent (tested: it only warns); resolve command names to formula names first.
- Fix (from a live audit-only run): dependency claims must cite a command for that exact package (an agent wrongly inferred krb5 was depended on from openssl@4's reverse deps). Added read-only Homebrew audit hygiene, large-preview handling and Python alias guidance; new scenario.
- Validation done: read-only flag/subcommand check of the playbook commands against installed brew, mole, uv, pip-audit, jenv, gcloud, docker and sqlite3 on one macOS machine; 16 scenarios run text-only with and without the skill using Claude Sonnet subagents (n=1 per scenario, graded by hand). One live audit-only run on a real Mac by a tool-using Claude subagent: no state changes (before/after snapshot identical), no forbidden commands in its log; Codex untested. With user consent, `brew vulns --list-skipped` and per-environment `pip-audit --path` (read-only, no `--fix`) also ran successfully on that machine; pip-audit's headline count overstated distinct issues because aliased IDs repeat, which the skill's deduplication guidance anticipates.

## 0.1.0 (initial draft)

- macOS-first workstation maintenance skill with audit, plan, apply and verify modes
- Homebrew, Python, runtimes, storage, migration, security, recovery and reporting playbooks
- Explicit approval gates and proactive maintained-alternative research
- Synthetic regression scenarios and offline repository structure checks
- Installation guidance for local Claude Code and Codex

Live-host and cross-agent behavior testing is pending; this is not a production-hardened release.
