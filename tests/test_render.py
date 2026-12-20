#!/usr/bin/env python3
"""Offline tests for scripts/render_report.py. Writes only to a temp dir."""
import importlib.util
import json
import re
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "developer-workstation-advisor"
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
