# -*- coding: utf-8 -*-
"""Objective, deterministic scoring of generated deliverables (no LLM, no subjective judgement).

Feed a deliverables directory (``01_*.zip`` + ``02..06_*.pdf``, optionally with
``run_manifest.json``) and get a 0-100 score with a transparent rubric:

  completeness 20  files present & readable (01 zip valid, PDFs non-empty)
  layout       25  overlap / off-page / blank / text-low / low-fill / kinsoku / TOC page numbers
  drawings     15  A2/A1 sheet pages: border containment, min font size, title block, content richness
  provenance   15  run_manifest.json schema /2, fresh_ok & model_ok, verify_manifest, metrics
  content      15  required keywords, numeric density, TOC entries, min pages, question count
  structure    10  file naming, PDF metadata title, min pages, 01 zip integrity

Every deduction is rule-based and reproducible; running twice on the same files yields the
same score.  Use it to screen outputs from different models/runs, or as a pre-submit check.
"""
import json
import os
import re
import zipfile

from ._fitz import fitz
from . import audit as _audit
from . import provenance as _prov

SCHEMA = "structcad-score/1"
GRADES = ((85.0, "A"), (70.0, "B"), (60.0, "C"), (0.0, "D"))
DELIVERABLES = ("01", "02", "03", "04", "05", "06")
PDF_KEYS = ("02", "03", "04", "05", "06")
EXT = {"01": ".zip", "02": ".pdf", "03": ".pdf", "04": ".pdf", "05": ".pdf", "06": ".pdf"}
LABELS = {
    "01": "01 计算模型备份 ZIP", "02": "02 计算书 PDF", "03": "03 基础计算书 PDF",
    "04": "04 施工图 PDF", "05": "05 深化设计图 PDF", "06": "06 思考题解答 PDF",
}
POINTS = {"01": 3.0, "02": 4.0, "03": 3.0, "04": 4.0, "05": 3.0, "06": 3.0}

DEFAULT_SPEC = {
    "fill_low": 0.55,
    "text_low_min": 60,
    "min_font": 4.5,
    "sheet_min_width": 1000.0,
    "toc_books": ["02", "03", "06"],
    "min_pages": {"02": 4, "03": 3, "04": 1, "05": 1, "06": 2},
    "required_text": {
        "02": ["周期", "位移", "地震", "风", "结论"],
        "03": ["承台", "桩", "承载力", "基础"],
        "04": ["设计", "审核", "比例", "图号"],
        "05": ["预制", "叠合", "构件", "节点"],
    },
    "min_questions": 2,
    "files": {},
    "manifest": None,
}

CATS = (
    ("completeness", "交付完整性", 20.0),
    ("layout", "版面规范", 25.0),
    ("drawings", "图纸规范", 15.0),
    ("provenance", "计算溯源", 15.0),
    ("content", "内容标准", 15.0),
    ("structure", "文件与结构", 10.0),
)


def _merge_spec(spec):
    out = json.loads(json.dumps(DEFAULT_SPEC))
    for k, v in (spec or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k].update(v)
        else:
            out[k] = v
    return out


def _find_file(base_dirs, prefix, ext):
    for d in base_dirs:
        if not os.path.isdir(d):
            continue
        try:
            names = sorted(os.listdir(d))
        except OSError:
            continue
        for fn in names:
            low = fn.lower()
            if low.startswith(prefix + "_") and low.endswith(ext):
                p = os.path.join(d, fn)
                if os.path.isfile(p):
                    return p
    return None


def discover(directory, spec=None):
    """locate deliverables by filename prefix (01_*.zip, 02_*.pdf ... 06_*.pdf)."""
    spec = spec or {}
    directory = os.path.abspath(directory)
    base_dirs = [directory, os.path.join(directory, "out")]
    explicit = spec.get("files") or {}
    out = {}
    for k in DELIVERABLES:
        p = None
        if explicit.get(k):
            q = explicit[k]
            p = q if os.path.isabs(q) else os.path.join(directory, q)
        if not p or not os.path.isfile(p):
            p = _find_file(base_dirs, k, EXT[k])
        out[k] = p
    return out


def _pdf_info(path):
    doc = fitz.open(path)
    norm = "".join("".join(pg.get_text() for pg in doc).split())
    pages = doc.page_count
    title = ((doc.metadata or {}).get("title") or "").strip()
    doc.close()
    return {"norm": norm, "pages": pages, "title": title}


def _toc_status(pdf):
    doc = fitz.open(pdf)
    n = doc.page_count
    found = 0
    for i in range(1, min(3, n)):
        if "目录" in "".join(doc[i].get_text().split()):
            found = 1
            break
    doc.close()
    if not found:
        return {"has_toc": False, "ok": False, "entries": 0, "bad": 0}
    tc = _audit.audit_toc(pdf, n_toc_pages=found)
    entries, bad = int(tc.get("entries", 0)), int(tc.get("bad", 0))
    return {"has_toc": True, "ok": entries >= 2 and bad == 0, "entries": entries, "bad": bad}


def _toc_pages(pdf):
    """1-based page numbers of detected TOC pages (page 2..3 containing '目录')."""
    doc = fitz.open(pdf)
    pages = set()
    for i in range(1, min(3, doc.page_count)):
        if "目录" in "".join(doc[i].get_text().split()):
            pages.add(i + 1)
    doc.close()
    return pages


def _sheet_pages(pdf, min_width):
    doc = fitz.open(pdf)
    out = []
    for i, pg in enumerate(doc):
        if pg.rect.width < min_width:
            continue
        try:
            nd = len(pg.get_drawings())
        except Exception:
            nd = 0
        nt = 0
        for b in pg.get_text("dict")["blocks"]:
            if b.get("type") != 0:
                continue
            for l in b["lines"]:
                for s in l["spans"]:
                    if s["text"].strip():
                        nt += 1
        out.append({"page": i + 1, "drawings": nd, "spans": nt})
    doc.close()
    return out


def _items(cat_items):
    return [{"id": i[0], "label": i[1], "max": float(i[2]), "score": round(float(i[3]), 2), "note": i[4]}
            for i in cat_items]


# ---------------------------------------------------------------------------
# category scorers
# ---------------------------------------------------------------------------
def _score_completeness(files):
    parts = []
    for k in DELIVERABLES:
        p = files.get(k)
        if not p or not os.path.isfile(p) or os.path.getsize(p) <= 0:
            parts.append((k, LABELS[k], POINTS[k], 0.0, "missing"))
            continue
        if k == "01":
            try:
                with zipfile.ZipFile(p) as z:
                    n = len(z.namelist())
                ok, note = n >= 1, "%d entries" % n
            except Exception as e:
                ok, note = False, "invalid zip: %s" % e
        else:
            ok, note = True, "%d bytes" % os.path.getsize(p)
        parts.append((k, LABELS[k], POINTS[k], POINTS[k] if ok else 0.0, note))
    return sum(x[3] for x in parts), parts


def _score_layout(pdfs, spec):
    if not any(pdfs.values()):
        return 0.0, [("pdfs", "PDF 文件", 25.0, 0.0, "no PDF files found")]
    tot = {"overlap": 0, "offpage": 0, "blank": 0, "text_low": 0, "low_fill": 0, "kinsoku": 0,
           "toc_good": 0, "toc_expected": 0}
    for prefix, path in pdfs.items():
        if not path:
            continue
        res = _audit.audit_all(path, toc_pages=None, fill_low=spec["fill_low"], ignore_low_pages=(1,),
                               text_low_min=int(spec["text_low_min"]))
        tot["overlap"] += len(res["overlap"]["hits"])
        tot["offpage"] += len(res["overlap"]["offpage"])
        tot["blank"] += len(res["blank"]["blank"])
        tot["text_low"] += len(res["blank"]["text_low"])
        tot["kinsoku"] += len(res["kinsoku"]["violations"])
        sheet_pages = {x["page"] for x in _sheet_pages(path, spec["sheet_min_width"])}
        skip_fill = {1} | sheet_pages | _toc_pages(path)
        for it in res["fill"]["items"]:
            if it["page"] in skip_fill:
                continue
            if it.get("low"):
                tot["low_fill"] += 1
        if prefix in spec["toc_books"]:
            tot["toc_expected"] += 1
            if _toc_status(path)["ok"]:
                tot["toc_good"] += 1
    parts = [
        ("overlap", "文字互叠", 6.0, max(0.0, 6.0 - 0.5 * tot["overlap"]), "%d hits" % tot["overlap"]),
        ("offpage", "文字越界", 3.0, max(0.0, 3.0 - 1.0 * tot["offpage"]), "%d" % tot["offpage"]),
        ("blank", "空白页", 4.0, max(0.0, 4.0 - 2.0 * tot["blank"]), "%d" % tot["blank"]),
        ("text_low", "低文字页", 3.0, max(0.0, 3.0 - 1.0 * tot["text_low"]), "%d" % tot["text_low"]),
        ("fill_low", "低填充页", 4.0, max(0.0, 4.0 - 0.5 * tot["low_fill"]), "%d" % tot["low_fill"]),
        ("kinsoku", "标点禁则", 2.0, max(0.0, 2.0 - 0.25 * tot["kinsoku"]), "%d" % tot["kinsoku"]),
        ("toc", "目录页码", 3.0,
         (3.0 * tot["toc_good"] / tot["toc_expected"]) if tot["toc_expected"] else 0.0,
         "%d/%d books ok" % (tot["toc_good"], tot["toc_expected"])),
    ]
    return sum(x[3] for x in parts), parts


def _score_drawings(pdfs, spec):
    sheets = []
    for prefix, path in pdfs.items():
        if not path:
            continue
        sp = _sheet_pages(path, spec["sheet_min_width"])
        if sp:
            sheets.append((prefix, path, sp))
    if not sheets:
        return 0.0, [("sheets", "图纸页（A2/A1）", 15.0, 0.0, "no drawing pages found")]
    n_sheets = sum(len(sp) for _, _, sp in sheets)
    frame_hits = font_hits = missing = rich_good = 0
    for prefix, path, sp in sheets:
        pages = [x["page"] for x in sp]
        frame_hits += _audit.audit_frame(path, pages=pages)["count"]
        font_hits += _audit.audit_font(path, min_pt=float(spec["min_font"]), pages=pages)["count"]
        missing += len(_audit.audit_titleblock(path, pages=pages)["missing"])
        rich_good += sum(1 for x in sp if x["drawings"] >= 25 and x["spans"] >= 10)
    fields_total = float(len(_audit.DEFAULT_TITLE_FIELDS) * n_sheets)
    parts = [
        ("frame", "图元不出框", 5.0, max(0.0, 5.0 - 1.0 * frame_hits), "%d overflow" % frame_hits),
        ("font", "字号下限(%.1fpt)" % float(spec["min_font"]), 4.0, max(0.0, 4.0 - 0.5 * font_hits),
         "%d small" % font_hits),
        ("titleblock", "图签字段", 4.0, 4.0 * max(0.0, 1.0 - missing / fields_total), "%d missing" % missing),
        ("richness", "图面内容(≥25 图元/≥10 文字)", 2.0, 2.0 * rich_good / float(n_sheets),
         "%d/%d sheets" % (rich_good, n_sheets)),
    ]
    return sum(x[3] for x in parts), parts


def _find_manifest(directory, spec, manifest):
    if manifest:
        return manifest if os.path.isabs(manifest) else os.path.join(directory, manifest)
    spec = spec or {}
    for key in ("manifest", "provenance"):
        q = spec.get(key)
        if isinstance(q, dict):
            q = q.get("manifest")
        if q:
            return q if os.path.isabs(q) else os.path.join(directory, q)
    d = os.path.normpath(directory)
    parent = os.path.dirname(d)
    cands = [
        os.path.join(d, "run_manifest.json"),
        os.path.join(d, "out", "run_manifest.json"),
        os.path.join(d, "data", "run_manifest.json"),
        os.path.join(parent, "run_manifest.json"),
        os.path.join(parent, "out", "run_manifest.json"),
        os.path.join(parent, "data", "run_manifest.json"),
    ]
    for c in cands:
        if os.path.isfile(c):
            return c
    return None


def _score_provenance(directory, spec, manifest):
    path = _find_manifest(directory, spec, manifest)
    if not path or not os.path.isfile(path):
        return 0.0, [("manifest", "run_manifest.json", 15.0, 0.0, "not found")]
    try:
        with open(path, "r", encoding="utf-8") as f:
            man = json.load(f)
    except Exception as e:
        return 0.0, [("manifest", "run_manifest.json", 15.0, 0.0, "unreadable: %s" % e)]
    rep = _prov.verify_manifest(path)
    schema_ok = man.get("schema") == _prov.SCHEMA
    fresh = bool(man.get("fresh_ok") and man.get("model_ok"))
    metrics_ok = isinstance(man.get("metrics"), dict) and bool(man.get("metrics"))
    parts = [
        ("manifest", "清单可读", 3.0, 3.0, os.path.basename(path)),
        ("schema", "schema /2", 2.0, 2.0 if schema_ok else 0.0, str(man.get("schema"))),
        ("fresh", "fresh_ok 且 model_ok", 4.0, 4.0 if fresh else 0.0,
         "fresh_ok=%s model_ok=%s" % (man.get("fresh_ok"), man.get("model_ok"))),
        ("verify", "verify_manifest 复核", 4.0, 4.0 if rep.get("ok") else 0.0,
         "ok" if rep.get("ok") else "%d violations" % len(rep.get("violations", []))),
        ("metrics", "指标 metrics", 2.0, 2.0 if metrics_ok else 0.0, "present" if metrics_ok else "missing"),
    ]
    return sum(x[3] for x in parts), parts


def _kw_score(prefix, files, texts, spec, pts):
    req = spec["required_text"].get(prefix) or []
    if not files.get(prefix) or not req:
        return 0.0, "missing file"
    norm = texts[prefix]["norm"]
    hit = [k for k in req if "".join(str(k).split()) in norm]
    return pts * len(hit) / float(len(req)), "%d/%d keywords" % (len(hit), len(req))


def _score_content(files, texts, spec):
    parts = []
    mp = spec["min_pages"]
    # 02 calculation book: keywords 2 + numbers 1 + TOC 1 + pages 1 = 5
    if files.get("02"):
        kw, note = _kw_score("02", files, texts, spec, 2.0)
        nums = len(re.findall(r"\d+(?:\.\d+)?", texts["02"]["norm"]))
        p_num = min(1.0, nums / 30.0)
        ts = _toc_status(files["02"])
        p_toc = 1.0 if ts["entries"] >= 3 and ts["bad"] == 0 else 0.0
        p_pages = 1.0 if texts["02"]["pages"] >= int(mp.get("02", 0)) else 0.0
        parts += [("c02_kw", "02 关键内容", 2.0, kw, note),
                  ("c02_num", "02 数值密度(≥30)", 1.0, p_num, "%d numbers" % nums),
                  ("c02_toc", "02 目录条目(≥3)", 1.0, p_toc, "entries=%d bad=%d" % (ts["entries"], ts["bad"])),
                  ("c02_pages", "02 页数(≥%s)" % mp.get("02", 0), 1.0, p_pages, "%d pages" % texts["02"]["pages"])]
    else:
        parts.append(("c02", "02 内容", 5.0, 0.0, "missing file"))
    # 03 foundation book: keywords 2 + pages 1 = 3
    if files.get("03"):
        kw, note = _kw_score("03", files, texts, spec, 2.0)
        p_pages = 1.0 if texts["03"]["pages"] >= int(mp.get("03", 0)) else 0.0
        parts += [("c03_kw", "03 关键内容", 2.0, kw, note),
                  ("c03_pages", "03 页数(≥%s)" % mp.get("03", 0), 1.0, p_pages, "%d pages" % texts["03"]["pages"])]
    else:
        parts.append(("c03", "03 内容", 3.0, 0.0, "missing file"))
    # 04 drawings: keywords 2 + pages 1 = 3
    if files.get("04"):
        kw, note = _kw_score("04", files, texts, spec, 2.0)
        p_pages = 1.0 if texts["04"]["pages"] >= int(mp.get("04", 0)) else 0.0
        parts += [("c04_kw", "04 关键内容", 2.0, kw, note),
                  ("c04_pages", "04 页数(≥%s)" % mp.get("04", 0), 1.0, p_pages, "%d pages" % texts["04"]["pages"])]
    else:
        parts.append(("c04", "04 内容", 3.0, 0.0, "missing file"))
    # 05 deepening: keywords 2
    if files.get("05"):
        kw, note = _kw_score("05", files, texts, spec, 2.0)
        parts.append(("c05_kw", "05 关键内容", 2.0, kw, note))
    else:
        parts.append(("c05", "05 内容", 2.0, 0.0, "missing file"))
    # 06 questions: distinct Qn >= 2 (1) + conclusion (1)
    if files.get("06"):
        qs = set(re.findall(r"Q\d+", texts["06"]["norm"]))
        p_q = 1.0 if len(qs) >= int(spec["min_questions"]) else min(1.0, len(qs) / float(max(1, int(spec["min_questions"]))))
        p_c = 1.0 if "结论" in texts["06"]["norm"] else 0.0
        parts += [("c06_q", "06 题目数(≥%d)" % int(spec["min_questions"]), 1.0, p_q, "%d questions" % len(qs)),
                  ("c06_concl", "06 含结论", 1.0, p_c, "yes" if p_c else "no")]
    else:
        parts.append(("c06", "06 内容", 2.0, 0.0, "missing file"))
    return sum(x[3] for x in parts), parts


def _score_structure(files, texts, spec):
    present = [(k, p) for k, p in files.items() if p]
    present_pdfs = [(k, p) for k, p in present if k in PDF_KEYS]
    # naming: present files whose basename starts with "<prefix>_" and has the right extension
    valid_names = 0
    for k, p in present:
        fn = os.path.basename(p).lower()
        if fn.startswith(k + "_") and fn.endswith(EXT[k]):
            valid_names += 1
    naming = 4.0 * valid_names / len(present) if present else 0.0
    # metadata title on present PDFs
    good_title = sum(1 for k, p in present_pdfs if texts.get(k, {}).get("title"))
    meta = 2.0 * good_title / len(present_pdfs) if present_pdfs else 0.0
    # min pages on present PDFs
    mp = spec["min_pages"]
    good_pages = sum(1 for k, p in present_pdfs if texts.get(k, {}).get("pages", 0) >= int(mp.get(k, 0)))
    pages_pts = 2.0 * good_pages / len(present_pdfs) if present_pdfs else 0.0
    # 01 zip integrity (valid zip + README inside)
    zip_pts = 0.0
    zpath = files.get("01")
    znote = "missing"
    if zpath and os.path.isfile(zpath):
        try:
            with zipfile.ZipFile(zpath) as z:
                names = [n.lower() for n in z.namelist()]
                has_readme = any("readme" in n for n in names)
                ok = has_readme and z.testzip() is None
            zip_pts = 2.0 if ok else 0.0
            znote = "valid, README %s" % ("yes" if has_readme else "no")
        except Exception as e:
            znote = "invalid zip: %s" % e
    parts = [
        ("naming", "文件命名(0X_*)", 4.0, naming, "%d/%d valid" % (valid_names, len(present))),
        ("metadata", "PDF 标题元数据", 2.0, meta, "%d/%d titled" % (good_title, len(present_pdfs))),
        ("min_pages", "页数达标", 2.0, pages_pts, "%d/%d ok" % (good_pages, len(present_pdfs))),
        ("zip", "01 模型包完整性", 2.0, zip_pts, znote),
    ]
    return sum(x[3] for x in parts), parts


# ---------------------------------------------------------------------------
# public API
# ---------------------------------------------------------------------------
def score_dir(directory, spec=None, manifest=None, min_pass=60.0):
    """score a deliverables directory; returns a structured report dict."""
    directory = os.path.abspath(directory)
    sp = _merge_spec(spec)
    files = discover(directory, sp)
    texts = {}
    for k in PDF_KEYS:
        p = files.get(k)
        if p:
            try:
                texts[k] = _pdf_info(p)
            except Exception as e:
                texts[k] = {"norm": "", "pages": 0, "title": "", "error": str(e)}
    cats = {}
    comp, p_comp = _score_completeness(files)
    lay, p_lay = _score_layout(files, sp)
    drw, p_drw = _score_drawings(files, sp)
    prv, p_prv = _score_provenance(directory, sp, manifest)
    cnt, p_cnt = _score_content(files, texts, sp)
    strc, p_strc = _score_structure(files, texts, sp)
    for name, label, mx, got, parts in (
        ("completeness", "交付完整性", 20.0, comp, p_comp),
        ("layout", "版面规范", 25.0, lay, p_lay),
        ("drawings", "图纸规范", 15.0, drw, p_drw),
        ("provenance", "计算溯源", 15.0, prv, p_prv),
        ("content", "内容标准", 15.0, cnt, p_cnt),
        ("structure", "文件与结构", 10.0, strc, p_strc),
    ):
        cats[name] = {"label": label, "score": round(float(got), 2), "max": mx, "items": _items(parts)}
    total = round(sum(c["score"] for c in cats.values()), 2)
    grade = next(g for th, g in GRADES if total >= th)
    return {
        "schema": SCHEMA,
        "directory": directory,
        "score": total,
        "grade": grade,
        "pass": total >= float(min_pass),
        "min_pass": float(min_pass),
        "files": {k: files.get(k) for k in DELIVERABLES},
        "categories": cats,
    }


def format_report(rep):
    lines = ["Objective score: %.2f / 100   Grade: %s   %s (threshold %.0f)" % (
        rep["score"], rep["grade"], "PASS" if rep["pass"] else "FAIL", rep.get("min_pass", 60.0))]
    for name, _label, _mx in CATS:
        c = rep["categories"][name]
        lines.append("  [%s] %.2f / %.0f  %s" % (name, c["score"], c["max"], c["label"]))
        for it in c["items"]:
            lines.append("      - %-30s %.2f / %.0f  %s" % (it["label"], it["score"], it["max"], it["note"]))
    return "\n".join(lines)


def to_markdown(rep):
    lines = ["# Deliverable Objective Score", "",
             "**Total: %.2f / 100 — Grade %s — %s** (threshold %.0f)" % (
                 rep["score"], rep["grade"], "PASS" if rep["pass"] else "FAIL", rep.get("min_pass", 60.0)),
             "", "| Category | Score | Max |", "| --- | ---: | ---: |"]
    for name, _label, _mx in CATS:
        c = rep["categories"][name]
        lines.append("| %s (%s) | %.2f | %.0f |" % (c["label"], name, c["score"], c["max"]))
    lines += ["", "## Details", ""]
    for name, _label, _mx in CATS:
        c = rep["categories"][name]
        lines.append("### %s — %.2f / %.0f" % (c["label"], c["score"], c["max"]))
        lines.append("")
        lines.append("| Item | Score | Max | Note |")
        lines.append("| --- | ---: | ---: | --- |")
        for it in c["items"]:
            lines.append("| %s | %.2f | %.0f | %s |" % (it["label"], it["score"], it["max"], it["note"]))
        lines.append("")
    return "\n".join(lines)
