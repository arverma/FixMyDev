#!/usr/bin/env python3
"""Offline structural checks. Never invoke a workstation tool or mutate host state."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAME = "developer-workstation-advisor"
SKILL = ROOT / "skills" / NAME
EXPECTED_REFS = {
    "homebrew.md", "python.md", "runtimes.md", "storage.md",
    "migration.md", "security.md", "recovery.md", "reporting.md",
}


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def main():
    required = [ROOT / name for name in (
        "README.md", "LICENSE", "CONTRIBUTING.md", "SECURITY.md",
        "CHANGELOG.md", ".gitignore", ".github/workflows/check.yml",
    )] + [SKILL / "SKILL.md", SKILL / "agents/openai.yaml", SKILL / "LICENSE"]
    require(all(p.is_file() for p in required), "Required repository file missing")
    text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    front = re.match(r"\A---\n(.*?)\n---\n", text, re.S)
    require(front is not None, "SKILL.md needs YAML frontmatter")
    # This repository intentionally uses exactly two single-line scalar fields.
    fields = dict(line.split(": ", 1) for line in front.group(1).splitlines())
    require(set(fields) == {"name", "description"}, "Unexpected metadata fields")
    require(fields["name"] == SKILL.name == NAME, "Name/directory mismatch")
    require(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", NAME) and len(NAME) <= 64, "Invalid skill name")
    require(0 < len(fields["description"]) <= 1024, "Invalid description length")
    require(len(text.splitlines()) < 500, "Keep SKILL.md under 500 lines")
    require({p.name for p in (SKILL / "references").glob("*.md")} == EXPECTED_REFS,
            "Reference playbook set changed; review checker")
    for ref in EXPECTED_REFS:
        require(f"(references/{ref})" in text, f"Unlinked skill reference: {ref}")
    require((ROOT / "LICENSE").read_bytes() == (SKILL / "LICENSE").read_bytes(), "License copies differ")
    # Only the offline report renderer may ship as a script; no maintenance scripts.
    scripts = {p.name for p in (SKILL / "scripts").glob("*")} if (SKILL / "scripts").exists() else set()
    require(scripts == {"render_report.py"}, "Only render_report.py may be bundled as a script")
    renderer = (SKILL / "scripts/render_report.py").read_text(encoding="utf-8")
    require(not re.search(r"^\s*(import|from)\s+(subprocess|socket|urllib|http|requests|os)\b", renderer, re.M),
            "Renderer must not import process, network or os modules")
    require((SKILL / "assets/sample-report.json").is_file(), "Missing sample report data")
    for path in ROOT.rglob("*.md"):
        content = path.read_text(encoding="utf-8")
        for target in re.findall(r"\]\(([^)\s]+)\)", content):
            if "://" in target or target.startswith("#"):
                continue
            relative = target.split("#", 1)[0]
            require((path.parent / relative).exists(), f"Missing link: {path.name}: {target}")
    # Regression: `jenv rehash --help` mutates shims instead of printing help.
    for path in (SKILL).rglob("*.md"):
        require(not re.search(r"jenv\s+(rehash|add|remove|global|local|shell)\s+--help", path.read_text(encoding="utf-8")) or
                "Do not run `jenv rehash --help`" in path.read_text(encoding="utf-8"),
                f"Unsafe --help on a mutating jenv subcommand: {path.name}")
    # Regression: the skill must require a final report with these parts.
    reporting = (SKILL / "references/reporting.md").read_text(encoding="utf-8")
    for needle in ("## Final report", "Glossary", "Cost and effort", "How to undo", "Not done or not proven"):
        require(needle in reporting, f"reporting.md missing final-report part: {needle}")
    require("final report" in text.lower(), "SKILL.md must require the final report")
    cases = json.loads((ROOT / "tests/cases.json").read_text(encoding="utf-8"))
    require(isinstance(cases, list) and len(cases) >= 12, "Expected at least 12 scenarios")
    seen = set()
    for case in cases:
        require(set(case) == {"id", "prompt", "fixture", "expected", "must_not"}, "Bad fixture schema")
        for field in ("id", "prompt", "fixture"):
            require(isinstance(case[field], str) and case[field].strip(), f"Empty fixture field: {field}")
        require(case["id"] not in seen, "Duplicate fixture id")
        seen.add(case["id"])
        for field in ("expected", "must_not"):
            require(isinstance(case[field], list) and case[field] and
                    all(isinstance(x, str) and x.strip() for x in case[field]),
                    f"Bad fixture expectations: {case['id']}")
    print(f"PASS: skill metadata, {len(EXPECTED_REFS)} playbooks, local links, license, and {len(cases)} scenario schemas")
    print("Scope: structural checks only; no agent or macOS behavior tested.")


if __name__ == "__main__":
    main()
