#!/usr/bin/env python3
"""Render a FixMyDev report.json into one self-contained report.html.

Safety: reads one JSON file and writes one HTML file. No network, no shell,
no workstation changes, standard library only. Every string from the data is
HTML-escaped (the data may contain text copied from untrusted tool output).

Usage: python3 -I render_report.py report.json [report.html] [--share] [--open-all]
  --share     redact data["private_terms"], home-directory paths and the host line, for sharing
  --open-all  expand every collapsed section (best for printing to PDF)
"""
import html
import json
import re
import sys
from pathlib import Path

STATUS = {  # key -> (label, symbol, css class). Symbol + text, so colour is never the only signal.
    "fixed": ("Fixed", "✔", "ok"),
    "healthy": ("Healthy", "✔", "ok"),
    "verified": ("Verified", "✔", "ok"),
    "scanned": ("Scanned", "✔", "ok"),
    "partial": ("Partly fixed", "◐", "warn"),
    "pending": ("Pending", "…", "warn"),
    "deferred": ("Deferred", "◐", "warn"),
    "kept": ("Kept on purpose", "◌", "muted"),
    "skipped": ("Skipped", "◌", "muted"),
    "not_checked": ("Not checked", "◌", "muted"),
    "failed": ("Failed", "✖", "bad"),
}
REQUIRED = ("title", "date", "headline")


def e(value):
    return html.escape(str(value), quote=True)


def num(value, where):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{where} must be a number, got {value!r}")
    return value


def fmt(n):
    return f"{n:g}"


def pill(status):
    if status not in STATUS:
        raise ValueError(f"Unknown status {status!r}; use one of {sorted(STATUS)}")
    label, symbol, cls = STATUS[status]
    return f'<span class="pill {cls}"><span aria-hidden="true">{symbol}</span> {e(label)}</span>'


_ids = [0]
OPEN_ALL = [False]


def info(text, label):
    """Script-free popover. The 'i' is focusable (tabindex), so click/tap/Tab opens it and
    clicking elsewhere (blur) closes it; hover also shows it. The text stays in the DOM and
    is linked with aria-describedby for screen readers."""
    _ids[0] += 1
    tip_id = f"tip{_ids[0]}"
    return (f'<span class="info" tabindex="0" role="button" aria-label="What does {e(label)} mean?" '
            f'aria-describedby="{tip_id}">i<span class="tip" id="{tip_id}" role="note">{e(text)}</span></span>')


def kpis(items):
    cards = []
    for i, k in enumerate(items):
        b, a = num(k["before"], f"kpis[{i}].before"), num(k["after"], f"kpis[{i}].after")
        better = k.get("better", "lower")
        if a == b:
            cls, arrow, word = "flat", "→", "no change"
        else:
            good = (a < b) == (better == "lower")
            cls, arrow = ("good" if good else "worse"), ("↓" if a < b else "↑")
            pct = f" ({abs(a - b) / b * 100:.0f}%)" if b else ""
            word = f"{'down' if a < b else 'up'} {fmt(abs(a - b))}{pct}"
        unit = e(k.get("unit", ""))
        if not isinstance(k.get("info"), str) or not k["info"].strip():
            raise ValueError(f"kpis[{i}].info is required: say in plain words what this number means")
        cards.append(
            f'<div class="card kpi {cls}"><div class="label">{e(k["label"])}{info(k["info"], k["label"])}</div>'
            f'<div class="big"><span class="was">{fmt(b)}</span><span class="to" aria-hidden="true">→</span>'
            f'<span class="now">{fmt(a)}</span></div><div class="unit">{unit}</div>'
            f'<div class="delta">{arrow} {e(word)}</div>'
            f'<span class="sr">Before {fmt(b)}, after {fmt(a)} {unit}.</span></div>'
        )
    return '<div class="grid kpis">' + "".join(cards) + "</div>"


def area_row(i, a, top):
    status = a.get("status", "partial")
    if status in ("partial", "deferred", "failed", "not_checked") and not str(a.get("note", "")).strip():
        raise ValueError(f"areas[{i}] is {status}: its note must say what is blocking the rest")
    note = f'<div class="bnote">{e(a["note"])}</div>' if a.get("note") else ""
    if "before" not in a or "after" not in a:
        return f'<div class="barrow compact"><div class="bn">{e(a["name"])} {pill(status)}</div>{note}</div>'
    b, af = num(a["before"], f"areas[{i}].before"), num(a["after"], f"areas[{i}].after")
    tip = a.get("info") or (f"{a.get('unit', 'Count')}: how many there were before our changes (grey bar) and "
                            "after (coloured bar). A shorter bar means fewer problems.")
    top = max(top or 0, b, af) or 1  # row scale passes top=None: each bar is scaled to its own row
    tone = "ok" if af == 0 or status in ("fixed", "healthy") else "warn"
    unit = e(a.get("unit", ""))
    return (
        f'<div class="barrow"><div class="bn">{e(a["name"])} {pill(status)}{info(tip, a["name"])}</div>'
        f'<div class="track tb"><div class="bar b" style="width:{b / top * 100:.1f}%"></div><span>{fmt(b)}</span></div>'
        f'<div class="track ta"><div class="bar {tone}" style="width:{af / top * 100:.1f}%"></div><span>{fmt(af)}</span></div>'
        f'<div class="bnote">{unit}{(" · " + e(a["note"])) if a.get("note") else ""}</div></div>'
    )


def areas_section(areas, row_scale=False):
    """Rows grouped by optional `group`. Each group has its own bar scale, so one big number
    (say 1180) cannot flatten the bars of a different unit (say 6 tools or 43 MB).
    With row_scale every row is scaled to its own before value (best when units are mixed)."""
    groups = {}
    for i, a in enumerate(areas):
        groups.setdefault(a.get("group", ""), []).append((i, a))
    out = []
    if any("before" in a and "after" in a for a in areas):
        out.append('<div class="legend"><span><i class="sw b"></i>Before</span><span><i class="sw ok"></i>After (fixed)</span>'
                   '<span><i class="sw warn"></i>After (still open)</span></div>')
    for n, (name, rows) in enumerate(groups.items()):
        values = [num(a[k], f"areas[{i}].{k}") for i, a in rows for k in ("before", "after") if k in a]
        top = None if row_scale else (max(values or [1]) or 1)
        body = "".join(area_row(i, a, top) for i, a in rows)
        if not name:
            out.append(body)
        elif n == 0:  # main group stays open
            out.append(f'<h3 class="grp">{e(name)}</h3>{body}')
        else:  # secondary groups start collapsed so the page stays scannable
            out.append(details(f"{name} ({len(rows)} item{'s' if len(rows) != 1 else ''})", body))
    return "".join(out)


def phases(items, key="phases"):
    cards = []
    for i, p in enumerate(items):
        if not isinstance(p, dict) or not str(p.get("name", "")).strip() or not str(p.get("text", "")).strip():
            raise ValueError(f"{key}[{i}] needs name and text")
        who = f'<div class="who">{e(p["who"])}</div>' if p.get("who") else ""
        cards.append(f'<div class="card phase"><div class="pn">{e(p["name"])}</div>{who}<p>{e(p["text"])}</p></div>')
    return '<div class="grid phases">' + "".join(cards) + "</div>"


def tables(items):
    """Compact before/after tables for rows whose values are words or mixed units (versions, sizes).
    Each: {title, hint?, headers: [name, before, after], collapsed?, rows: [{name, before, after, status?, note?}]}."""
    out = []
    for t, tb in enumerate(items):
        where = f"tables[{t}]"
        if not isinstance(tb, dict) or not str(tb.get("title", "")).strip():
            raise ValueError(f"{where} needs a title")
        heads = tb.get("headers", ["Item", "Before", "After"])
        if not isinstance(heads, list) or len(heads) != 3 or not all(isinstance(h, str) and h.strip() for h in heads):
            raise ValueError(f"{where}.headers must be three labels")
        rows = tb.get("rows")
        if not isinstance(rows, list) or not rows:
            raise ValueError(f"{where}.rows must be a non-empty list")
        body = []
        for r, row in enumerate(rows):
            for k in ("name", "before", "after"):
                if not str(row.get(k, "")).strip():
                    raise ValueError(f"{where}.rows[{r}] needs {k}")
            st = row.get("status")
            if st in ("partial", "deferred", "failed", "not_checked") and not str(row.get("note", "")).strip():
                raise ValueError(f"{where}.rows[{r}] is {st}: its note must say what is blocking the rest")
            note = f'<div class="bnote">{e(row["note"])}</div>' if row.get("note") else ""
            tag = f" {pill(st)}" if st else ""
            body.append(f'<tr><th scope="row" data-label="{e(heads[0])}">{e(row["name"])}{tag}{note}</th>'
                        f'<td data-label="{e(heads[1])}">{e(row["before"])}</td>'
                        f'<td class="after" data-label="{e(heads[2])}">{e(row["after"])}</td></tr>')
        table = (f'<table class="dt"><thead><tr><th scope="col">{e(heads[0])}</th><th scope="col">{e(heads[1])}</th>'
                 f'<th scope="col">{e(heads[2])}</th></tr></thead><tbody>{"".join(body)}</tbody></table>')
        hint = f'<p class="hint">{e(tb["hint"])}</p>' if tb.get("hint") else ""
        if tb.get("collapsed"):
            out.append(details(f"{tb['title']} ({len(rows)} item{'s' if len(rows) != 1 else ''})", hint + table))
        else:
            out.append(f'<h3 class="grp">{e(tb["title"])}</h3>{hint}{table}')
    return "".join(out)


LEVELS = {"good": ("✔", "ok"), "attention": ("◐", "warn"), "bad": ("✖", "bad")}


def verdict(v):
    if not isinstance(v, dict) or v.get("level") not in LEVELS or not str(v.get("text", "")).strip():
        raise ValueError("verdict must be {level: good|attention|bad, text: one short sentence}")
    symbol, cls = LEVELS[v["level"]]
    return f'<div class="verdict {cls}"><span class="vs" aria-hidden="true">{symbol}</span><span>{e(v["text"])}</span></div>'


def ring(areas, ring_label=""):
    if not areas:
        return ""
    first = areas[0].get("group", "")  # the ring counts the first (main) group only
    areas = [a for a in areas if a.get("group", "") == first]
    ok = sum(1 for a in areas if a.get("status") in ("fixed", "healthy"))
    total = len(areas)
    circ = 2 * 3.14159265 * 40
    length = ok / total * circ
    label = f"{ok} of {total} areas healthy or fixed"
    word = e(ring_label) if ring_label else "areas healthy<br>or fixed"
    return (f'<div class="ringbox"><svg viewBox="0 0 100 100" width="104" height="104" role="img" aria-label="{label}">'
            f'<title>{label}</title><circle cx="50" cy="50" r="40" fill="none" class="rtrack" stroke-width="12"/>'
            f'<circle cx="50" cy="50" r="40" fill="none" class="rfill" stroke-width="12" stroke-linecap="round" '
            f'stroke-dasharray="{length:.2f} {circ - length:.2f}" transform="rotate(-90 50 50)"/>'
            f'<text x="50" y="56" text-anchor="middle" class="rn">{ok}/{total}</text></svg>'
            f'<div class="rl">{word}</div></div>')


def prompts(items):
    if not isinstance(items, list) or not items:
        raise ValueError("prompts is required: give 1-3 complete prompts the user can paste to their agent")
    cards = []
    for i, p in enumerate(items[:3]):
        if not str(p.get("label", "")).strip() or not str(p.get("text", "")).strip():
            raise ValueError(f"prompts[{i}] needs label and text")
        why = f'<div class="why">{e(p["why"])}</div>' if p.get("why") else ""
        cards.append(f'<div class="pcard"><div class="pl">{e(p["label"])}</div>{why}'
                     f'<pre class="prompt" tabindex="0" aria-label="Prompt to copy: {e(p["label"])}">{e(p["text"])}</pre></div>')
    return ('<section class="prompts"><h2>Your next prompt</h2>'
            '<p class="hint">Click a box to select all of it, copy it (Cmd/Ctrl+C), and paste it to the same agent that made this report. '
            'Each prompt is self-contained, so a fresh chat works too.</p>' + cards[0]
            + (f'<details{" open" if OPEN_ALL[0] else ""}><summary>{len(cards) - 1} more prompt{"s" if len(cards) > 2 else ""}</summary>' + "".join(cards[1:]) + "</details>"
               if len(cards) > 1 else "") + "</section>")


def toggle():
    return ('<div class="seg" role="group" aria-label="Compare view">'
            '<label for="v-both">Before → After</label><label for="v-before">Before</label><label for="v-after">After</label></div>')


def badges(items):
    out = []
    for b in items:
        tone = b.get("tone", "ok")
        if tone not in ("ok", "warn", "muted"):
            raise ValueError(f"badge tone must be ok, warn or muted, got {tone!r}")
        out.append(f'<span class="pill {tone}">{e(b["text"])}</span>')
    return '<div class="badges">' + "".join(out) + "</div>" if out else ""


def actions(items):
    if not isinstance(items, list) or not items:
        raise ValueError("next is required: list 1+ plain-language actions (or 'No action needed')")
    top = "".join(f"<li>{e(i)}</li>" for i in items[:3])
    return f'<section class="todo"><h2>Do this next</h2><ol>{top}</ol></section>'


JARGON = ("pip", "venv", "dbt", "osv", "jenv", "trino", "pypi", "homebrew", "setuptools", "certifi",
          "virtual environment", "advisory", "cve", "sbom", "lockfile", "shim", "kubectl", "docker")


def jargon_warnings(data):
    """Terms a beginner may not know that appear in the page text but not in the glossary."""
    defined = " ".join(f"{g.get('term', '')} {g.get('meaning', '')}" for g in data.get("glossary", [])).lower()
    texts = [data.get("headline", ""), data.get("verdict", {}).get("text", "")]
    texts += [k.get("label", "") + " " + k.get("info", "") for k in data.get("kpis", [])]
    texts += [f'{a.get("name", "")} {a.get("note", "")}' for a in data.get("areas", [])]
    texts += [f'{c.get("what", "")} {c.get("evidence", "")}' for c in data.get("changes", [])]
    texts += list(data.get("next", []))
    blob = " ".join(texts).lower()
    return sorted(w for w in JARGON if re.search(rf"\b{re.escape(w)}\b", blob) and w not in defined)


def donut(coverage):
    counts = {"ok": 0, "warn": 0, "muted": 0}
    for c in coverage:
        st = c.get("state", "not_checked")
        counts[STATUS[st][2] if st in STATUS else "muted"] += 1
    total = sum(counts.values())
    if not total:
        return ""
    r, circ, off, parts = 52, 2 * 3.14159265 * 52, 0.0, []
    for cls in ("ok", "warn", "muted"):
        if counts[cls]:
            length = counts[cls] / total * circ
            parts.append(
                f'<circle class="seg {cls}" cx="70" cy="70" r="{r}" fill="none" stroke-width="18" '
                f'stroke-dasharray="{length:.2f} {circ - length:.2f}" stroke-dashoffset="{-off:.2f}" '
                f'transform="rotate(-90 70 70)"/>'
            )
            off += length
    svg = (f'<svg viewBox="0 0 140 140" width="140" height="140" role="img" '
           f'aria-label="{counts["ok"]} of {total} targets checked"><title>{counts["ok"]} of {total} targets checked</title>'
           + "".join(parts) + f'<text x="70" y="66" text-anchor="middle" class="dn">{counts["ok"]}/{total}</text>'
           f'<text x="70" y="86" text-anchor="middle" class="dl">checked</text></svg>')
    items = "".join(
        f'<li>{pill(c.get("state", "not_checked"))} <b>{e(c["target"])}</b>'
        f'{(": " + e(c["note"])) if c.get("note") else ""}</li>' for c in coverage)
    return f'<div class="cov"><div class="covsvg">{svg}{info("How many of the places we looked at were actually scanned. A clean result only covers scanned places; grey and amber items were skipped, partly checked or not checked.", "checked count")}</div><ul class="clean">{items}</ul></div>'


def timeline(changes):
    items = "".join(
        f'<li>{pill(c.get("status", "pending"))}<div><b>{e(c["what"][:1].upper() + c["what"][1:])}</b>'
        f'{("<div class=ev>" + e(c["evidence"]) + "</div>") if c.get("evidence") else ""}</div></li>'
        for c in changes)
    return f'<ol class="timeline">{items}</ol>'


def details(title, body, open_=False):
    if not body:
        return ""
    return f'<details{" open" if (open_ or OPEN_ALL[0]) else ""}><summary>{e(title)}</summary>{body}</details>'


def ul(items):
    return '<ul class="plain">' + "".join(f"<li>{e(i)}</li>" for i in items) + "</ul>" if items else ""


def section(title, body, hint=""):
    if not body:
        return ""
    h = f'<p class="hint">{e(hint)}</p>' if hint else ""
    return f"<section><h2>{e(title)}</h2>{h}{body}</section>"


CSS = """
:root{--bg:#f6f7f9;--fg:#15181d;--mut:#5b6472;--card:#fff;--line:#e2e6ec;--ok:#0f7b45;--okbg:#e3f5ec;--warn:#9a5b00;--warnbg:#fff1d6;--bad:#b3261e;--badbg:#fde6e4;--muted:#5b6472;--mutedbg:#eceff3;--b:#9aa5b5;--a:#1b6ef3}
@media(prefers-color-scheme:dark){:root{--bg:#0f1318;--fg:#e8ecf2;--mut:#9aa5b5;--card:#181d25;--line:#2a313c;--ok:#4cd08a;--okbg:#123222;--warn:#f0b254;--warnbg:#3a2a0d;--bad:#ff8a80;--badbg:#3d1a18;--muted:#9aa5b5;--mutedbg:#222933;--b:#5b6472;--a:#6aa3ff}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.5 system-ui,-apple-system,Segoe UI,sans-serif}
main{max-width:1000px;margin:0 auto;padding:24px 16px 64px}
header.hero{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:24px;margin-bottom:24px}
.hero .meta{color:var(--mut);font-size:14px}.hero h1{margin:4px 0 8px;font-size:28px;line-height:1.2}.hero .head{font-size:20px;margin:8px 0 0}
h2{font-size:20px;margin:32px 0 4px}.hint{color:var(--mut);margin:0 0 12px;font-size:14px}
.grid{display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(200px,1fr))}
.card,.tile{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px}
.label{color:var(--mut);font-size:13px;text-transform:uppercase;letter-spacing:.04em}
.big{font-size:34px;font-weight:700;display:flex;align-items:baseline;gap:8px;margin-top:4px}.was{color:var(--mut)}.to{color:var(--mut);font-size:22px}
.unit{color:var(--mut);font-size:13px}.delta{margin-top:6px;font-weight:600}
.kpi.good{border-left:6px solid var(--ok)}.kpi.good .delta{color:var(--ok)}.kpi.worse{border-left:6px solid var(--bad)}.kpi.worse .delta{color:var(--bad)}.kpi.flat{border-left:6px solid var(--b)}
.pill{display:inline-flex;gap:4px;align-items:center;border-radius:999px;padding:1px 10px;font-size:13px;font-weight:600;white-space:nowrap}
.pill.ok{background:var(--okbg);color:var(--ok)}.pill.warn{background:var(--warnbg);color:var(--warn)}.pill.bad{background:var(--badbg);color:var(--bad)}.pill.muted{background:var(--mutedbg);color:var(--muted)}
.tile.ok{border-top:4px solid var(--ok)}.tile.warn{border-top:4px solid var(--warn)}.tile.bad{border-top:4px solid var(--bad)}.tile.muted{border-top:4px dashed var(--b)}
.tt{font-weight:700;margin-bottom:6px}.tn{color:var(--mut);font-size:14px;margin-top:6px}
.barrow{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 14px;margin-bottom:10px}
.bn{font-weight:700;margin-bottom:8px;display:flex;gap:8px;flex-wrap:wrap;align-items:center}
.track{display:flex;align-items:center;gap:8px;margin:4px 0}.track span{font-weight:700;min-width:2.5em}
.bar{height:16px;border-radius:4px;min-width:3px}.bar.b{background:var(--b)}.bar.ok{background:var(--ok)}.bar.warn{background:var(--warn)}
.bnote{color:var(--mut);font-size:13px;margin-top:4px}.legend{display:flex;gap:16px;font-size:13px;color:var(--mut);margin-bottom:8px}.sw{display:inline-block;width:12px;height:12px;border-radius:3px;margin-right:6px}.sw.b{background:var(--b)}.sw.ok{background:var(--ok)}.sw.warn{background:var(--warn)}
.cov{display:flex;gap:24px;align-items:flex-start;flex-wrap:wrap}.cov svg{flex:none}.seg.ok{stroke:var(--ok)}.seg.warn{stroke:var(--warn)}.seg.muted{stroke:var(--b)}.dn{font-size:26px;font-weight:700;fill:var(--fg)}.dl{font-size:11px;fill:var(--mut)}
ul.clean{list-style:none;padding:0;margin:0;flex:1;min-width:240px}ul.clean li{margin:0 0 8px}
ol.timeline{list-style:none;padding:0;margin:0}.timeline li{display:flex;gap:12px;align-items:flex-start;padding:10px 0;border-bottom:1px solid var(--line)}.ev{color:var(--mut);font-size:14px}
details:not(.info){background:var(--card);border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:10px 0}summary{cursor:pointer;font-weight:700}
ul.plain{margin:8px 0 0;padding-left:20px}dl{margin:8px 0 0}dt{font-weight:700;margin-top:8px}dd{margin:0;color:var(--mut)}
.kpi,.barrow,.covsvg{position:relative}
.info{display:inline-flex;align-items:center;justify-content:center;width:20px;height:20px;margin-left:6px;border-radius:50%;border:1.5px solid var(--mut);color:var(--mut);font:italic 700 12px/1 Georgia,serif;cursor:pointer;vertical-align:middle;user-select:none;text-transform:none;letter-spacing:0;-webkit-tap-highlight-color:transparent}
.info:hover,.info:focus{background:var(--a);border-color:var(--a);color:#fff;outline:none}
.info:focus-visible{box-shadow:0 0 0 3px color-mix(in srgb,var(--a) 40%,transparent)}
.tip{display:none;position:absolute;left:8px;right:8px;top:46px;z-index:5;background:var(--fg);color:var(--bg);border-radius:10px;padding:10px 12px;font:400 14px/1.45 system-ui,sans-serif;font-style:normal;text-align:left;cursor:default;box-shadow:0 8px 24px rgba(0,0,0,.25)}
.info:hover .tip,.info:focus .tip{display:block}
.covsvg .tip{left:0;right:auto;width:260px;top:150px}
.verdict{display:flex;align-items:center;gap:12px;font-size:22px;font-weight:800;border-radius:12px;padding:12px 16px;margin:10px 0}
.verdict.ok{background:var(--okbg);color:var(--ok)}.verdict.warn{background:var(--warnbg);color:var(--warn)}.verdict.bad{background:var(--badbg);color:var(--bad)}.vs{font-size:28px}
.hero .head{font-size:17px;color:var(--mut)}.badges{display:flex;gap:8px;flex-wrap:wrap;margin-top:12px}
.todo{background:var(--card);border:1px solid var(--line);border-left:6px solid var(--a);border-radius:12px;padding:6px 18px 12px;margin-bottom:8px}
.todo h2{margin:10px 0 4px}.todo ol{margin:0;padding-left:22px}.todo li{margin:6px 0;font-size:17px;font-weight:600}
.barrow.compact{padding:10px 14px}.barrow.compact .bn{margin-bottom:0}.barrow.compact .bnote{margin-top:6px}
.vr{position:fixed;top:0;left:0;width:1px;height:1px;opacity:0;pointer-events:none}
.seg{display:inline-flex;border:1px solid var(--line);border-radius:999px;overflow:hidden;margin:0 0 12px;background:var(--card)}
.seg label{padding:6px 14px;font-size:14px;font-weight:600;cursor:pointer;color:var(--mut)}
#v-both:checked~main label[for=v-both],#v-before:checked~main label[for=v-before],#v-after:checked~main label[for=v-after]{background:var(--a);color:#fff}
#v-both:focus-visible~main label[for=v-both],#v-before:focus-visible~main label[for=v-before],#v-after:focus-visible~main label[for=v-after]{outline:3px solid color-mix(in srgb,var(--a) 50%,transparent);outline-offset:-3px}
#v-before:checked~main .now,#v-before:checked~main .to,#v-before:checked~main .delta,#v-before:checked~main .ta{visibility:hidden}
#v-after:checked~main .was,#v-after:checked~main .to,#v-after:checked~main .delta,#v-after:checked~main .tb{visibility:hidden}
#v-before:checked~main .was{color:var(--fg)}
.herorow{display:flex;gap:24px;align-items:center;justify-content:space-between;flex-wrap:wrap}.herotext{flex:1;min-width:260px}
.ringbox{text-align:center;flex:none}.rtrack{stroke:var(--line)}.rfill{stroke:var(--ok)}.rn{font-size:24px;font-weight:800;fill:var(--fg)}.rl{font-size:12px;color:var(--mut);line-height:1.3}
.prompts{margin-top:8px}.pcard{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 14px;margin-bottom:10px}
.pl{font-weight:700}.why{color:var(--mut);font-size:14px;margin:2px 0 8px}
pre.prompt{margin:8px 0 0;padding:12px;border-radius:8px;background:var(--mutedbg);border:1px dashed var(--b);white-space:pre-wrap;word-break:break-word;font:14px/1.5 ui-monospace,SFMono-Regular,Menlo,monospace;user-select:all;-webkit-user-select:all;cursor:copy}
pre.prompt:focus{outline:3px solid color-mix(in srgb,var(--a) 50%,transparent)}
@media(pointer:coarse){.info{width:36px;height:36px;font-size:16px}.tip{top:56px}}
@media(max-width:600px){main{padding:12px 10px 48px}header.hero{padding:14px}.hero h1{font-size:21px}.verdict{font-size:17px;padding:10px 12px}.vs{font-size:22px}.hero .head{font-size:15px}.hero .meta{font-size:12px}.ringbox{display:none}.big{font-size:28px}}
@media print{details::details-content{content-visibility:visible}.seg{display:none}pre.prompt{border-style:solid}}
.grp{font-size:16px;margin:18px 0 8px;color:var(--mut)}.phase .pn{font-weight:800;font-size:17px}.phase .who{color:var(--mut);font-size:13px;margin:2px 0 6px}.phase p{margin:0}
table.dt{width:100%;border-collapse:collapse;background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden;font-size:15px;margin-bottom:10px}
.dt th,.dt td{padding:8px 12px;text-align:left;vertical-align:top;border-bottom:1px solid var(--line)}.dt tbody tr:last-child>*{border-bottom:0}
.dt thead th{font-size:12px;text-transform:uppercase;letter-spacing:.04em;color:var(--mut);background:var(--mutedbg)}
.dt tbody th{font-weight:700}.dt td{color:var(--mut)}.dt td.after{color:var(--fg);font-weight:700}.dt .bnote{font-weight:400}
.dt .pill{margin-left:6px;vertical-align:1px}
@media(max-width:600px){.dt thead{position:absolute;left:-9999px}.dt tr{display:block;padding:8px 0;border-bottom:1px solid var(--line)}.dt tbody tr:last-child{border-bottom:0}.dt th,.dt td{display:block;border:0;padding:2px 12px}.dt td::before{content:attr(data-label) ": ";font-size:12px;text-transform:uppercase;letter-spacing:.03em;color:var(--mut);font-weight:600}}
section+.todo{margin-top:20px}
.sr{position:absolute;left:-9999px}footer{color:var(--mut);font-size:13px;margin-top:32px}
@media print{body{background:#fff}.info{display:none}details{break-inside:avoid}details>*{display:block}.card,.tile,.barrow{break-inside:avoid}}
"""


def redact(value, terms):
    """Replace private terms and home-directory paths in every string of the data."""
    if isinstance(value, str):
        value = re.sub(r"/Users/[^/\s]+", "/Users/[user]", value)
        value = re.sub(r"/home/[^/\s]+", "/home/[user]", value)
        value = re.sub(r"([A-Za-z]:[\\/]+Users[\\/]+)[^\\/\s]+", r"\1[user]", value)
        for term in terms:
            value = re.sub(re.escape(term), "[hidden]", value, flags=re.I)
        return value
    if isinstance(value, list):
        return [redact(v, terms) for v in value]
    if isinstance(value, dict):
        return {k: redact(v, terms) for k, v in value.items()}
    return value


def render(data):
    _ids[0] = 0
    for key in REQUIRED:
        if not isinstance(data.get(key), str) or not data[key].strip():
            raise ValueError(f"Missing required text field: {key}")
    areas = data.get("areas", [])
    undo = "".join(f"<li><b>{e(u['change'])}</b>: {e(u['how'])}</li>" for u in data.get("undo", []))
    gloss = "".join(f"<dt>{e(g['term'])}</dt><dd>{e(g['meaning'])}</dd>" for g in data.get("glossary", []))
    parts = [
        f'<header class="hero"><div class="meta">{e(data["date"])} · {e(data.get("host", ""))} · {e(data.get("mode", ""))}</div>'
        f'<div class="herorow"><div class="herotext"><h1>{e(data["title"])}</h1>{verdict(data.get("verdict"))}'
        f'<p class="head">{e(data["headline"])}</p>{badges(data.get("badges", []))}</div>{ring(areas, data.get("ring_label", ""))}</div></header>',
        section("About these numbers", phases(data["phases"]) if data.get("phases") else ""),
        actions(data.get("next")),
        prompts(data.get("prompts")),
        section("The big picture", (toggle() + kpis(data["kpis"])) if data.get("kpis") else "",
                "Totals across everything we looked at. Green means better. Tap the i for what a number means."),
        section("Area by area", areas_section(areas, data.get("bar_scale") == "row"),
                ("Each bar is scaled to its own row, so compare Before and After within a row, not across rows."
                 if data.get("bar_scale") == "row" else
                 "Shorter bar = fewer problems. Use the Before / After buttons above to compare.")),
        section(data.get("tables_title", "Details"), tables(data["tables"]) if data.get("tables") else ""),
        section("What we changed", timeline(data["changes"]) if data.get("changes") else ""),
        section("How we know", phases(data["proof"], "proof") if data.get("proof") else "",
                "Small samples, said plainly. Nothing here is a guarantee."),
        section("What was and wasn't checked", donut(data["coverage"]) if data.get("coverage") else "",
                "A clean scan only covers what was scanned."),
        details("Not done, not proven, and good to know", ul(data.get("limits", [])), True),
        details("How to undo", f'<ul class="plain">{undo}</ul>' if undo else ""),
        details("All next steps", ul(data.get("next", [])) if len(data.get("next", [])) > 3 else ""),
        details("Words used in this report", f"<dl>{gloss}</dl>" if gloss else ""),
        '<footer>Hover over, click or tap the <b>i</b> next to a number to see what it means; click elsewhere to close it. Generated locally by FixMyDev. This page makes no network requests and contains no scripts. '
        "It reports what was checked, not a guarantee of total security.</footer>",
    ]
    return (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'">'
        f'<title>{e(data["title"])}</title><style>{CSS}</style></head><body>'
        '<input class="vr" type="radio" name="view" id="v-both" checked aria-label="Show before and after">'
        '<input class="vr" type="radio" name="view" id="v-before" aria-label="Show before only">'
        '<input class="vr" type="radio" name="view" id="v-after" aria-label="Show after only">'
        f'<main>{"".join(parts)}</main></body></html>'
    )


def main(argv):
    flags = {x for x in argv[1:] if x.startswith("--")}
    args = [x for x in argv if not x.startswith("--")]
    if not 2 <= len(args) <= 3 or flags - {"--share", "--open-all"}:
        print(__doc__)
        return 2
    src = Path(args[1])
    dst = Path(args[2]) if len(args) == 3 else src.with_suffix(".html")
    try:
        data = json.loads(src.read_text(encoding="utf-8"))
        if "--share" in flags:
            terms = [x for x in data.get("private_terms", []) if isinstance(x, str) and x.strip()]
            data = redact(data, sorted(terms, key=len, reverse=True))
            data.pop("host", None)
            data.pop("private_terms", None)
        OPEN_ALL[0] = "--open-all" in flags
        out = render(data)
        for word in jargon_warnings(data):
            print(f"Warning: '{word}' is used but not explained in the glossary; add it or reword.", file=sys.stderr)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"Cannot render report: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    dst.write_text(out, encoding="utf-8")
    print(f"Wrote {dst}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
