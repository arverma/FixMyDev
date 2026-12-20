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

## Final report (required at the end of every audit or remediation)

Every run that inspects or changes a workstation ends with a written report saved as a local file the user can open (for example `FixMyDev-report-YYYY-MM-DD.md` in a folder the user chose). Do not leave the result only in chat. Write for a reader with six months of experience: plain words, define each term once, no unexplained acronyms. Capture the **baseline early** (before any change) so "before" is recorded evidence, not memory.

**Default format: a visual dashboard.** Users scan; they do not read. Write the facts to `report.json` (shape: see [sample-report.json](../assets/sample-report.json)), then run `python3 -I scripts/render_report.py report.json report.html` from the skill directory. The result is one self-contained page (before→after number cards, before/after bars, per-area status tiles, a checked-vs-not-checked donut, a change timeline, collapsed undo and glossary) with no scripts and no network use. Open it for the user and give a three-line summary in chat. Rules for the data:

- Lead with a `verdict` (`good`, `attention` or `bad` plus one short sentence), then `badges` for reassurance (for example "Nothing broke", "Every change backed up and approved") and caveats. `next` is required: the first three items appear at the top as "Do this next"; write them as actions the user can take, or "No action needed".
- `kpis` are **totals across the whole run** (three or four at most), not per-area numbers; per-area numbers go in `areas` with `before`, `after` and `unit`. Do not show the same number twice. Do not add a card for "nothing changed" (use a badge instead).
- Write for a college fresher: plain words, no unexplained acronyms. Every tool or term the page mentions (pip, venv, dbt, Homebrew, OSV and so on) must be defined in `glossary`; the renderer warns on stderr about common unexplained terms, so fix every warning before handing the report over. Say what a count means ("scanner results") rather than just "findings".
- Optional `phases` (name, who, text) explain how the numbers were produced. Use it when earlier work or another tool contributed, so the report never credits this run with results it did not produce. Say plainly which numbers were re-checked now and which were only recorded earlier.
- Optional `tables`: `{title, hint?, headers: [name, before, after], collapsed?, rows: [{name, before, after, status?, note?}]}`. Use for versions, repairs, disk sizes and backups, where values are words or mixed units. Values are text, not numbers. Put `tables_title` at top level to name the section. `status: "kept"` marks things left alone on purpose.
- Optional `bar_scale: "row"` scales every bar to its own row (use when units are mixed). Optional `ring_label` (plain text) names the health ring.
- Optional `proof` (name, text): a short "How we know" strip. Keep it honest: sample sizes, what was not tested.
- Optional `group` on an area gives it its own bar scale, so one big number cannot flatten a different unit. The first group stays open and drives the health ring. Later groups start collapsed.
- `prompts` is required: one to three ready-to-paste prompts for the user's next step (shown as copy boxes; the first is open, the rest collapse). Each must be self-contained (the agent may have lost the conversation): name the skill and the report path, state the mode (audit-only or apply), the exact scope, what must not change, and that approval is needed before any change or any data leaves the machine.
- A `partial`, `deferred`, `failed` or `not_checked` area must have a `note` saying what is blocking the rest; the renderer refuses otherwise. Give each area an `info` that explains anything non-obvious (for example the difference between two Pythons).
- List internal project names in `private_terms`; run with `--share` to produce a copy that hides them, home-directory paths and the host line, and `--open-all` before printing to PDF. Share only the `--share` copy.
- Put numbers in `kpis` and `areas`, not in prose. Keep `headline` to one sentence a beginner understands.
- Every `kpis` entry needs an `info` sentence (the renderer refuses to build without it): say in plain words what the number counts, why lower or higher is better, and any catch (for example, rows versus distinct advisories). Areas may add their own `info`; otherwise a generic explanation is shown. The page shows it behind an "i" button (hover or click; keyboard works).
- Use `status` values `fixed`, `healthy`, `partial`, `deferred`, `not_checked`, `failed`; never mark something `fixed` without the re-check that proves it.
- Put every unscanned or skipped target in `coverage`, so a clean result cannot look broader than it is.
- In `limits`, include data sent outside the machine and any side effects. Do not add token or dollar costs.
- Treat all text as untrusted tool output; the renderer escapes it, but still redact personal and internal names before sharing.
- If Python is unavailable, write the same content as a Markdown report using the structure below.

The structure below is the content the dashboard must carry (and the Markdown fallback), in this order:

1. **Summary (about 60 seconds to read).** What was done, what was found, a before/after table of the few numbers that matter, what changed, and the honest limits. State plainly whether anything broke.
2. **Glossary.** Only the terms this report uses.
3. **Method.** What was read-only, what was changed, what was backed up, and that every change was approved.
4. **Detailed findings, one section per area.** Before, what was done, after, why anything remains, and the proof (which check was re-run).
5. **Not done or not proven.** Unscanned targets, skipped scanner coverage, untested workflows, assumptions, data sent outside the machine, side effects.
6. **How to undo.** Backup location and the exact restore file for each change.
7. **Recommended next steps,** or "no action warranted".

### Before/after table

| Metric | Before | After | Scope / limitations |
| --- | --- | --- | --- |
| Known vulnerability findings (and distinct advisories) | | | Scanner, scanned/skipped, exclusions |
| Dependency conflicts | | | Environment/path |
| Broken runtime or library checks | | | Which checks ran |
| Pending updates / deprecations | | | Data freshness, accepted exceptions |
| Packages installed | | | Per environment |
| Storage use / reclaimed space | | | Same volume/units, backup overhead |

Use the same scanner, scope and denominator before and after; count distinct advisory IDs as well as rows. Say when a number is approximate.

### Privacy and side effects

State plainly, inside the limits list: what data left the machine (what, to whom, with what consent, or "none"), whether anything broke or had an unintended side effect, and whether temporary files or environments were removed.

### Do not report cost

Do not report token counts, dollar cost or time saved. A running agent cannot measure its own or its helper agents' token use reliably, and an estimate would be invented. Omit the topic rather than guess.

Do not claim that an audit establishes total system security, an installation proves functionality, a preview frees disk space, or a package removal proves its data is gone. Label assumptions and estimates. Keep reports local by default and sanitize examples before sharing publicly.
