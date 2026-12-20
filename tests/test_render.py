#!/usr/bin/env python3
"""Offline tests for scripts/render_report.py. Writes only to a temp dir."""
import importlib.util
import json
import re
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "fixmydev"
spec = importlib.util.spec_from_file_location("render_report", SKILL / "scripts/render_report.py")
rr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rr)


def expect_error(data, label):
    try:
        rr.render(data)
    except ValueError:
        return
    raise AssertionError(f"Expected ValueError: {label}")


def main():
    sample = json.loads((SKILL / "assets/sample-report.json").read_text(encoding="utf-8"))
    page = rr.render(sample)
    assert page.startswith("<!doctype html>") and "The big picture" in page, "sample must render"
    # Self-contained: no scripts, no external loads.
    assert "<script" not in page.lower(), "report must contain no scripts"
    assert not re.search(r"(src|href)=[\"']?https?:", page), "report must not load remote resources"
    assert "default-src 'none'" in page, "report must carry a restrictive CSP"
    # Untrusted text must be escaped everywhere it can appear.
    evil = json.loads(json.dumps(sample))
    payload = "<script>alert(1)</script><img src=x onerror=alert(1)>"
    evil["title"] = evil["headline"] = payload
    evil["verdict"]["text"] = payload
    evil["badges"][0]["text"] = payload
    evil["next"][0] = payload
    evil["prompts"][0]["label"] = evil["prompts"][0]["text"] = evil["prompts"][0]["why"] = payload
    evil["areas"][0]["info"] = payload
    evil["kpis"][0]["label"] = evil["kpis"][0]["info"] = payload
    evil["areas"][0]["name"] = evil["areas"][0]["note"] = payload
    evil["changes"][0]["what"] = evil["changes"][0]["evidence"] = payload
    evil["coverage"][0]["target"] = payload
    evil["limits"][0] = evil["undo"][0]["how"] = evil["glossary"][0]["meaning"] = payload
    out = rr.render(evil)
    assert "<script>" not in out and "<img" not in out, "untrusted text was not escaped"
    # Bad input fails loudly instead of rendering a misleading page.
    expect_error({"title": "t", "date": "d"}, "missing headline")
    bad = json.loads(json.dumps(sample)); bad["kpis"][0]["after"] = "0"
    expect_error(bad, "string where number expected")
    bad = json.loads(json.dumps(sample)); bad["areas"][0]["status"] = "great"
    expect_error(bad, "unknown status")
    assert page.count('class="info"') >= len(sample["kpis"]), "every number needs an info button"
    # Verdict banner, top actions and badges are required parts of the page.
    assert 'class="verdict' in page and "Do this next" in page, "verdict and actions must render"
    for key, label in (("verdict", "no verdict"), ("next", "no actions")):
        bad = json.loads(json.dumps(sample)); del bad[key]
        expect_error(bad, label)
    bad = json.loads(json.dumps(sample)); bad["verdict"]["level"] = "great"
    expect_error(bad, "unknown verdict level")
    # Jargon lint: the sample explains its terms; unexplained ones are flagged.
    assert rr.jargon_warnings(sample) == [], rr.jargon_warnings(sample)
    jar = json.loads(json.dumps(sample)); jar["glossary"] = []; jar["headline"] += " Ran pip and dbt."
    assert {"pip", "dbt"} <= set(rr.jargon_warnings(jar)), "unexplained jargon must be flagged"
    assert "at a glance" not in page, "status tiles duplicate the area rows"
    # Next-prompt card, health ring, CSS-only before/after toggle.
    assert 'class="prompt"' in page and "Your next prompt" in page and "user-select:all" in page, "prompt card"
    assert 'class="ringbox"' in page and page.count('type="radio"') == 3, "ring and toggle radios"
    bad = json.loads(json.dumps(sample)); del bad["prompts"]
    expect_error(bad, "no next prompt")
    bad = json.loads(json.dumps(sample)); bad["prompts"][0]["text"] = " "
    expect_error(bad, "empty prompt")
    # A partly-fixed area must say what blocks the rest.
    bad = json.loads(json.dumps(sample))
    for a in bad["areas"]:
        if a["status"] == "partial": a["note"] = ""
    expect_error(bad, "partial area without a reason")
    # --share redacts private terms, home paths and the host; --open-all expands sections.
    priv = json.loads(json.dumps(sample)); priv["private_terms"] = ["SecretCorp"]
    priv["headline"] += " SecretCorp saw /Users/jane/work, /home/jane/work, C:\\Users\\jane\\work and D:/Users/jane/work."
    with tempfile.TemporaryDirectory() as tmp:
        src, dst = Path(tmp, "p.json"), Path(tmp, "p.html")
        src.write_text(json.dumps(priv), encoding="utf-8")
        assert rr.main(["x", str(src), str(dst), "--share", "--open-all"]) == 0
        shared = dst.read_text(encoding="utf-8")
        assert "SecretCorp" not in shared and "/Users/jane" not in shared and "/home/jane" not in shared and "Users\\jane" not in shared and "Users/jane" not in shared and priv["host"] not in shared, "share must redact"
        assert "<details>" not in shared.replace("<details open>", ""), "open-all must open every section"
        rr.OPEN_ALL[0] = False
    assert (ROOT / "docs/.nojekyll").exists(), "docs/.nojekyll keeps GitHub Pages from running Jekyll"
    # Regression: collapsed sections must stay collapsed on screen (content-visibility only for print),
    # and the Before/After toggle must not change layout (display:none shifted the page) or
    # use a radio outside the viewport (focusing it scrolled the page).
    screen_css = page.split("@media print")[0]
    assert "content-visibility" not in screen_css, "closed <details> would render their content"
    assert ".vr{position:fixed" in page, "toggle radios must be fixed so focus never scrolls"
    toggle_rules = [r for r in re.findall(r"#v-(?:before|after):checked~main[^{]*\{[^}]*\}", page) if "visibility" in r or "display" in r]
    assert toggle_rules and all("display:none" not in r for r in toggle_rules), "toggle must hide with visibility, not display"
    # Groups: separate bar scales, ring counts the first group only, later groups start collapsed.
    grouped = json.loads(json.dumps(sample))
    grouped["areas"] = [
        {"group": "Main", "name": "A", "status": "fixed", "before": 1000, "after": 0},
        {"group": "Main", "name": "B", "status": "partial", "before": 10, "after": 5, "note": "blocked by X"},
        {"group": "Other", "name": "C", "status": "fixed", "before": 6, "after": 12, "unit": "tools"}]
    out = rr.render(grouped)
    assert ">1/2<" in out, "ring must count the first group only"
    assert "<details><summary>Other (1 item)</summary>" in out, "secondary group must start collapsed"
    widths = [float(w) for w in re.findall(r'class="bar [a-z]+" style="width:([0-9.]+)%', out)]
    assert widths and max(widths) <= 100.0, "a bar must never overflow its track (after > before)"
    # phases render and validate; the published case study must stay in sync and free of private terms.
    assert "About these numbers" in rr.render(json.loads((ROOT / "docs/report.json").read_text(encoding="utf-8")))
    bad = json.loads(json.dumps(sample)); bad["phases"] = [{"name": "x"}]
    expect_error(bad, "phase without text")
    case = (ROOT / "docs/report.json").read_text(encoding="utf-8")
    rr.OPEN_ALL[0] = False
    assert (ROOT / "docs/index.html").read_text(encoding="utf-8") == rr.render(json.loads(case)), "docs/index.html is stale: run render_report.py on docs/report.json -> docs/index.html"
    # Generic leak patterns are public. Names of your own employer, projects and accounts must NOT be
    # written into this public file: put one per line in tests/.private-terms (git-ignored) to scan for them too.
    pages = case + (ROOT / "docs/index.html").read_text(encoding="utf-8")
    for pattern, what in ((r"/Users/|/home/[a-z]|[A-Za-z]:\\Users", "home-directory path"), (r"[\w.+-]+@[\w-]+\.[a-z]{2,}", "email address"),
                          (r"\b(10\.\d+\.\d+\.\d+|192\.168\.\d+\.\d+|172\.(1[6-9]|2\d|3[01])\.\d+\.\d+)\b", "private-network IP address"), (r"gh[pousr]_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE", "token or key")):
        assert not re.search(pattern, pages), f"{what} in published report"
    private = ROOT / "tests/.private-terms"
    for term in (private.read_text(encoding="utf-8").split("\n") if private.exists() else []):
        if term.strip():
            assert term.strip().lower() not in pages.lower(), "private term in published report (see tests/.private-terms)"
    # Tables, row-scaled bars, the "kept" status, proof cards, ring label, capitalised timeline.
    t = json.loads(json.dumps(sample))
    t["tables"] = [{"title": "T <b>", "headers": ["Item", "Was", "Now"], "rows": [
        {"name": "<i>x</i>", "before": "1.0", "after": "2.0", "status": "kept"}]},
        {"title": "Folded", "collapsed": True, "rows": [{"name": "y", "before": "a", "after": "b"}]}]
    t["proof"] = [{"name": "P", "text": "<script>1</script>"}]
    t["bar_scale"] = "row"; t["ring_label"] = "my <b>label"
    t["changes"] = [{"what": "lowercase start", "status": "verified"}]
    out = rr.render(t)
    assert '<table class="dt">' in out and 'data-label="Was"' in out and "Kept on purpose" in out
    assert "&lt;i&gt;x&lt;/i&gt;" in out and "<script" not in out and "my &lt;b&gt;label" in out, "tables/proof/ring must escape"
    assert "<details><summary>Folded (1 item)</summary>" in out and "How we know" in out
    assert "<b>Lowercase start</b>" in out, "timeline must capitalise"
    assert "scaled to its own row" in out
    two = rr.areas_section([{"name": "big", "before": 1000, "after": 0, "status": "fixed"},
                            {"name": "small", "before": 4, "after": 2, "status": "partial", "note": "n"}], True)
    assert 'style="width:100.0%"' in two and 'style="width:50.0%"' in two, "row scale must scale each row to itself"
    for bad_tables in ([{"title": "x", "rows": []}], [{"title": "x", "headers": ["a"], "rows": [{"name": "n", "before": "b", "after": "c"}]}],
                       [{"title": "x", "rows": [{"name": "n", "before": "b", "after": "c", "status": "partial"}]}],
                       [{"title": "x", "rows": [{"name": "n", "before": "", "after": "c"}]}]):
        bad = json.loads(json.dumps(sample)); bad["tables"] = bad_tables
        expect_error(bad, "invalid table")
    case_html = (ROOT / "docs/index.html").read_text(encoding="utf-8")
    assert "Nothing left broken" in case_html and "Nothing broke" not in case_html
    # Regression: the note must close on an outside click without scripts. A <details> popover
    # does not (it only toggles on its own button); a focusable element does (blur closes it).
    assert 'class="info" tabindex="0"' in page and '<details class="info"' not in page, "info must be focus-based"
    assert ".info:focus .tip" in page, "focus must open the note"
    bad = json.loads(json.dumps(sample)); del bad["kpis"][0]["info"]
    expect_error(bad, "kpi without info text")
    # Direction: a count going up must not be shown as good.
    worse = rr.kpis([{"label": "x", "before": 1, "after": 5, "info": "i"}])
    assert "worse" in worse and "good" not in worse
    with tempfile.TemporaryDirectory() as tmp:
        src, dst = Path(tmp, "r.json"), Path(tmp, "r.html")
        src.write_text(json.dumps(sample), encoding="utf-8")
        assert rr.main(["x", str(src), str(dst)]) == 0 and dst.stat().st_size > 2000
    print("PASS: report renderer (sample, escaping, no scripts/remote loads, validation, direction)")


if __name__ == "__main__":
    main()
