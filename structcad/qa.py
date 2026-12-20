# -*- coding: utf-8 -*-
"""Standardised QA gate for calculation books / drawing PDFs.

A single JSON spec describes the files and per-file thresholds; ``gate_many`` returns
a pass/fail report.  This is the machine-enforced part of the workflow standard
(see SKILL.md / workflow/08_qa_gates.md): no deliverable is considered done until the
gate returns ``ok = True``.

Spec example (``qa_spec.json``)::

    {
      "defaults": {"fill_low": 0.55, "text_low_min": 60, "ignore_low_pages": [1]},
      "files": [
        {"name": "02_计算书.pdf", "path": "out/02_计算书.pdf", "toc_pages": 1, "min_pages": 10},
        {"name": "04_施工图.pdf", "path": "out/04_施工图.pdf", "fill_low": 0.30, "min_pages": 7}
      ]
    }

Checks enforced by default: overlap hits=0, off-page text=0, blank pages=0,
TEXT-LOW pages=0, kinsoku violations=0, TOC printed page mismatches=0,
low-fill pages=0, and optional min_pages.
"""
import json
import os

from . import audit


DEFAULT_SPEC = {
    "overlap": {"max_hits": 0, "max_offpage": 0},
    "blank": {"allow_blank": 0, "allow_text_low": 0},
    "fill": {"max_low_pages": 0},
    "kinsoku": {"max_violations": 0},
    "toc": {"max_bad": 0},
}


def gate(pdf, spec=None, toc_pages=None, fill_low=0.55, ignore_low_pages=(1,), text_low_min=60,
         min_pages=None, sheet=None, collision=False):
    """run the QA gate on one PDF; returns a structured report.

    ``sheet`` enables drawing-sheet checks (dict or True): inner-border containment, minimum
    font size (``min_font``, default 4.5pt), title-block field presence (``require``) and
    optional ``pages`` subset (1-based).  ``collision`` adds text-vs-graphics collision checks
    (text over stroked lines / dark fills / images and tight text-text overlaps).
    """
    spec = spec or DEFAULT_SPEC
    violations = []
    if not os.path.isfile(pdf):
        return {"pdf": pdf, "ok": False, "violations": [{"check": "exists", "detail": "file not found"}],
                "summary": {}}
    res = audit.audit_all(pdf, toc_pages=toc_pages, fill_low=fill_low,
                          ignore_low_pages=tuple(ignore_low_pages), text_low_min=text_low_min)
    n_pages = res["blank"]["pages"]
    ov = res["overlap"]
    if len(ov["hits"]) > spec["overlap"]["max_hits"]:
        violations.append({"check": "overlap", "count": len(ov["hits"]), "items": ov["hits"][:10]})
    if len(ov["offpage"]) > spec["overlap"]["max_offpage"]:
        violations.append({"check": "offpage", "count": len(ov["offpage"]), "items": ov["offpage"][:10]})
    if len(res["blank"]["blank"]) > spec["blank"]["allow_blank"]:
        violations.append({"check": "blank", "pages": res["blank"]["blank"]})
    if len(res["blank"]["text_low"]) > spec["blank"]["allow_text_low"]:
        violations.append({"check": "text_low", "pages": res["blank"]["text_low"]})
    if len(res["fill"]["low"]) > spec["fill"]["max_low_pages"]:
        violations.append({"check": "fill_low", "pages": res["fill"]["low"],
                           "detail": [{"page": it["page"], "fill": it["fill"]}
                                      for it in res["fill"]["items"] if it["low"]][:20]})
    if len(res["kinsoku"]["violations"]) > spec["kinsoku"]["max_violations"]:
        violations.append({"check": "kinsoku", "count": len(res["kinsoku"]["violations"]),
                           "items": res["kinsoku"]["violations"][:10]})
    if toc_pages:
        tc = res.get("toc", {})
        if tc.get("bad", 0) > spec["toc"]["max_bad"] or tc.get("entries", 0) == 0:
            violations.append({"check": "toc", "entries": tc.get("entries", 0), "bad": tc.get("bad", 0),
                               "detail": [d for d in tc.get("details", []) if not d["ok"]][:10]})
    if min_pages and n_pages < int(min_pages):
        violations.append({"check": "min_pages", "pages": n_pages, "required": int(min_pages)})
    summary = {
        "pages": n_pages,
        "overlap_hits": len(ov["hits"]),
        "offpage": len(ov["offpage"]),
        "blank": res["blank"]["blank"],
        "text_low": res["blank"]["text_low"],
        "low_fill_pages": res["fill"]["low"],
        "kinsoku": len(res["kinsoku"]["violations"]),
    }
    if toc_pages:
        summary["toc_entries"] = res.get("toc", {}).get("entries", 0)
        summary["toc_bad"] = res.get("toc", {}).get("bad", 0)
    if collision:
        cr = audit.audit_collision(pdf)
        res["collision"] = cr
        res["ok"] = res.get("ok", True) and cr["ok"]
        summary["collision"] = len(cr["hits"])
        summary["collision_counts"] = cr["counts"]
        if cr["hits"]:
            violations.append({"check": "collision", "count": len(cr["hits"]), "counts": cr["counts"],
                               "items": cr["hits"][:10]})
    if sheet:
        so = sheet if isinstance(sheet, dict) else {}
        pages = so.get("pages")
        if isinstance(pages, str):
            pages = [int(x) for x in pages.split(",") if x.strip()]
        pages = tuple(pages) if pages else None
        min_font = float(so.get("min_font", 4.5))
        require = so.get("require", audit.DEFAULT_TITLE_FIELDS)
        sres = audit.audit_sheet(pdf, min_font=min_font, pages=pages, require=require,
                                 check_frame=bool(so.get("frame", True)))
        res["sheet"] = sres
        res["ok"] = res.get("ok", True) and sres["ok"]
        fr = sres.get("frame", {"ok": True, "count": 0, "hits": []})
        if not fr.get("ok", True):
            violations.append({"check": "frame_overflow", "count": fr.get("count", 0), "items": fr.get("hits", [])[:10]})
        if not sres["font"]["ok"]:
            violations.append({"check": "font_small", "min_pt": min_font, "count": sres["font"]["count"],
                               "items": sres["font"]["hits"][:10]})
        if "titleblock" in sres and not sres["titleblock"]["ok"]:
            violations.append({"check": "titleblock", "missing": sres["titleblock"]["missing"]})
        summary["sheet"] = {
            "min_font": min_font,
            "font_small": sres["font"]["count"],
            "frame_overflow": fr.get("count", 0),
            "titleblock_missing": sres.get("titleblock", {}).get("missing", []),
        }
    return {"pdf": pdf, "ok": not violations, "violations": violations, "summary": summary, "detail": res}


def gate_many(spec_or_items, base_dir="", spec=None):
    """run the QA gate over a list of files (+ optional provenance manifest).

    spec_or_items: dict with optional 'defaults', 'files' and 'provenance'
    (``{"manifest": "run_manifest.json"}``); or a plain list of file dicts.
    Relative paths are resolved against ``base_dir``.  When a provenance manifest is
    configured, every output must trace back to a fresh GSSAP run (see structcad.provenance).
    """
    if isinstance(spec_or_items, dict) and "files" in spec_or_items:
        defaults = dict(spec_or_items.get("defaults") or {})
        files = spec_or_items["files"]
        prov = spec_or_items.get("provenance")
    else:
        defaults, files, prov = {}, list(spec_or_items), None
    results = []
    for item in files:
        it = dict(defaults)
        it.update(item)
        path = it["path"]
        if base_dir and not os.path.isabs(path):
            path = os.path.join(base_dir, path)
        r = gate(path, spec=spec, toc_pages=it.get("toc_pages"), fill_low=float(it.get("fill_low", 0.55)),
                 ignore_low_pages=it.get("ignore_low_pages", (1,)), text_low_min=int(it.get("text_low_min", 60)),
                 min_pages=it.get("min_pages"), sheet=it.get("sheet"))
        r["name"] = it.get("name", os.path.basename(path))
        results.append(r)
    out = {"ok": all(r["ok"] for r in results), "results": results}
    if prov:
        from . import provenance
        mp = prov.get("manifest") if isinstance(prov, dict) else prov
        if base_dir and not os.path.isabs(mp):
            mp = os.path.join(base_dir, mp)
        pv = provenance.verify_manifest(mp)
        pv["name"] = "provenance"
        out["provenance"] = pv
        out["ok"] = out["ok"] and pv["ok"]
    return out


def format_report(rep):
    lines = []
    for r in rep.get("results", [rep]):
        st = "PASS" if r["ok"] else "FAIL"
        lines.append("[%s] %s  %s" % (st, r.get("name", ""), r.get("pdf", "")))
        sm = r.get("summary", {})
        if sm:
            lines.append("       pages=%(pages)s overlap=%(overlap_hits)s offpage=%(offpage)s "
                         "blank=%(blank)s text_low=%(text_low)s low_fill=%(low_fill_pages)s "
                         "kinsoku=%(kinsoku)s" % sm)
            if "toc_bad" in sm:
                lines.append("       toc_entries=%s toc_bad=%s" % (sm.get("toc_entries"), sm.get("toc_bad")))
            if "sheet" in sm:
                sh = sm["sheet"]
                lines.append("       sheet: min_font=%s font_small=%s frame_overflow=%s titleblock_missing=%s" % (
                    sh.get("min_font"), sh.get("font_small"), sh.get("frame_overflow"),
                    sh.get("titleblock_missing")))
        for v in r.get("violations", []):
            lines.append("       VIOLATION %s: %s" % (v.get("check"), json.dumps(v, ensure_ascii=False)[:220]))
    pv = rep.get("provenance")
    if pv:
        lines.append("[%s] provenance  %s" % ("PASS" if pv.get("ok") else "FAIL", pv.get("prj", "")))
        if pv.get("created_iso"):
            lines.append("       created=%s since=%s outputs=%s" % (pv.get("created_iso"), pv.get("since_iso"),
                                                                   pv.get("outputs")))
        md = pv.get("model")
        if md:
            lines.append("       model=%s prj_fresh=%s gsp_fresh=%s new_gsgen=%s" % (
                "PASS" if md.get("ok") else "FAIL", md.get("prj_fresh"), md.get("gsp_fresh"), md.get("gsgen_new")))
        for v in pv.get("violations", []):
            lines.append("       VIOLATION %s: %s" % (v.get("check"), json.dumps(v, ensure_ascii=False)[:220]))
    lines.append("QA GATE: %s" % ("PASS" if rep.get("ok") else "FAIL"))
    return "\n".join(lines)


def load_spec(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)
