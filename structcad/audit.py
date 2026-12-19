# -*- coding: utf-8 -*-
"""PDF layout QA suite for CJK engineering documents.

Checks (all read-only):
  * overlap       text spans overlapping each other / text outside page bounds
  * blank         blank pages and low-text pages (text + vector + image heuristics)
  * fill          page fill ratio (bottom-most content y, ignoring header/footer band)
  * kinsoku       lines starting with closing punctuation or ending with opening bracket
  * toc           printed TOC page numbers vs. actual heading pages
"""
import re

try:
    import fitz  # PyMuPDF
except Exception:  # pragma: no cover
    import pymupdf as fitz

BAD_START = set(u"，。；：、？！）】》」』”’…")
BAD_END = set(u"（【《「『“‘")


def _doc(pdf):
    return fitz.open(pdf)


def audit_overlap(pdf, pages=None, ratio=0.12):
    """detect overlapping text spans and text outside page bounds."""
    doc = _doc(pdf)
    hits, offpage = [], []
    for i, pg in enumerate(doc):
        pno = i + 1
        if pages and pno not in pages:
            continue
        d = pg.get_text("dict")
        spans = []
        for b in d["blocks"]:
            if b.get("type") != 0:
                continue
            for l in b["lines"]:
                for s in l["spans"]:
                    t = s["text"].strip()
                    if t:
                        spans.append((fitz.Rect(s["bbox"]), t))
        for a in range(len(spans)):
            ra, ta = spans[a]
            for b in range(a + 1, len(spans)):
                rb, tb = spans[b]
                inter = ra & rb
                if inter.is_empty:
                    continue
                ar = inter.width * inter.height
                mn = min(ra.width * ra.height, rb.width * rb.height)
                if mn > 0 and ar / mn > ratio:
                    hits.append({"page": pno, "a": ta[:40], "b": tb[:40], "area": round(ar, 1),
                                 "ratio": round(ar / mn, 2), "x": round(ra.x0, 1), "y": round(ra.y0, 1)})
        r = pg.rect
        for bb, t in spans:
            if bb.x0 < -1 or bb.x1 > r.width + 1 or bb.y0 < -1 or bb.y1 > r.height + 1:
                offpage.append({"page": pno, "text": t[:40]})
    doc.close()
    return {"check": "overlap", "hits": hits, "offpage": offpage, "ok": not hits and not offpage}


def audit_blank(pdf, ignore_low_pages=(1,), text_low_min=60):
    """detect blank pages and low-text pages (cover page 1 is ignored for TEXT-LOW by default)."""
    doc = _doc(pdf)
    items, blank, low = [], [], []
    for i, pg in enumerate(doc):
        pno = i + 1
        txt = pg.get_text().strip()
        tchars = len(txt.replace(" ", "").replace("\n", ""))
        # characters inside the body area (excluding header/footer band) -> true blank detection
        body_chars = 0
        r = pg.rect
        for b in pg.get_text("dict")["blocks"]:
            if b.get("type") != 0:
                continue
            for l in b["lines"]:
                for s in l["spans"]:
                    bb = s["bbox"]
                    if s["text"].strip() and 55 < bb[1] and bb[3] < r.height - 42:
                        body_chars += len(s["text"].strip())
        imgs = len(pg.get_images())
        try:
            nd = len(pg.get_drawings())
        except Exception:
            nd = -1
        flag = ""
        if body_chars == 0 and nd < 6 and imgs == 0:
            flag = "BLANK"
            blank.append(pno)
        elif tchars < text_low_min and pno not in ignore_low_pages:
            flag = "TEXT-LOW"
            low.append(pno)
        items.append({"page": pno, "chars": tchars, "body_chars": body_chars, "draws": nd, "imgs": imgs, "flag": flag})
    doc.close()
    return {"check": "blank", "pages": len(items), "items": items, "blank": blank, "text_low": low,
            "ok": not blank and not low}


def audit_fill(pdf, low=0.55):
    """page fill ratio: bottom-most content y / usable height (ignores header/footer band)."""
    doc = _doc(pdf)
    items, lows = [], []
    for i, pg in enumerate(doc):
        r = pg.rect
        ymax = 0.0
        for b in pg.get_text("dict")["blocks"]:
            if b.get("type") != 0:
                continue
            for l in b["lines"]:
                for s in l["spans"]:
                    y1 = s["bbox"][3]
                    if s["text"].strip() and 55 < s["bbox"][1] and y1 < r.height - 42:
                        ymax = max(ymax, y1)
        try:
            draws = pg.get_drawings()
        except Exception:
            draws = []
        for d in draws:
            bb = d["rect"]
            if bb.y1 > ymax and bb.y1 < r.height - 42 and bb.y0 > 55 and bb.height < 900:
                ymax = max(ymax, bb.y1)
        fill = max(0.0, min(1.0, (ymax - 50) / max(1.0, (r.height - 50 - 40))))
        flag = fill < low
        items.append({"page": i + 1, "width": round(r.width), "height": round(r.height),
                      "fill": round(fill, 3), "low": flag})
        if flag:
            lows.append(i + 1)
    doc.close()
    return {"check": "fill", "pages": len(items), "threshold": low, "items": items, "low": lows, "ok": not lows}


def audit_kinsoku(pdf):
    """lines starting with closing punctuation or ending with opening bracket."""
    doc = _doc(pdf)
    bad = []
    for i, pg in enumerate(doc):
        d = pg.get_text("dict")
        for b in d["blocks"]:
            if b.get("type") != 0:
                continue
            for l in b["lines"]:
                txt = "".join(s["text"] for s in l["spans"]).strip()
                if not txt:
                    continue
                if txt[0] in BAD_START or txt[-1] in BAD_END:
                    bad.append({"page": i + 1, "text": txt[:40],
                                "kind": "bad-start" if txt[0] in BAD_START else "bad-end"})
    doc.close()
    return {"check": "kinsoku", "violations": bad, "ok": not bad}


def _toc_entries(doc, n_toc_pages):
    """parse TOC lines from pages 2..1+n_toc_pages -> [(title, printed_page)]."""
    entries = []
    for pi in range(1, min(1 + n_toc_pages, doc.page_count)):
        pg = doc[pi]
        d = pg.get_text("dict")
        rows = []
        for b in d["blocks"]:
            if b.get("type") != 0:
                continue
            for l in b["lines"]:
                spans = [s for s in l["spans"] if s["text"].strip()]
                if not spans:
                    continue
                spans.sort(key=lambda s: s["bbox"][0])
                y = round(spans[0]["bbox"][1], 1)
                txt = "".join(s["text"] for s in spans)
                rows.append((y, txt))
        rows.sort()
        # merge fragments on the same visual line
        merged = []
        for y, txt in rows:
            if merged and abs(merged[-1][0] - y) < 2.0:
                merged[-1][1] += txt
            else:
                merged.append([y, txt])
        for _y, raw in merged:
            s = re.sub(r"\s+", " ", raw).strip()
            if not s or s in ("目 录", "目录"):
                continue
            # title + (dots/spaces) + page number
            m = re.match(r"^(.*?)[\s.]{4,}(\d{1,3})\s*$", s)
            if not m:
                continue
            title = m.group(1).strip(" .")
            if title:
                entries.append((title, m.group(2)))
    return entries


def audit_toc(pdf, n_toc_pages=1, max_key=14):
    """verify printed TOC page numbers against the first actual page containing the heading."""
    doc = _doc(pdf)
    ptxt = ["".join(pg.get_text().split()) for pg in doc]
    entries = _toc_entries(doc, n_toc_pages)
    doc.close()
    results, bad = [], 0
    for title, printed in entries:
        key = "".join(title.split())[:max_key]
        hits = []
        for i in range(1 + n_toc_pages, len(ptxt)):
            if len(key) <= 4 and key[:1] == "Q" and key[1:].isdigit():
                hit = (key + "：") in ptxt[i] or (key + ":") in ptxt[i]
            else:
                hit = key in ptxt[i]
            if hit:
                hits.append(i + 1)
        ok = bool(hits) and str(hits[0]) == printed
        if not ok:
            bad += 1
        results.append({"title": title, "printed": printed, "actual": hits[:4], "ok": ok})
    return {"check": "toc", "entries": len(results), "bad": bad, "details": results, "ok": bad == 0 and len(results) > 0}


def audit_all(pdf, toc_pages=None, fill_low=0.55, ignore_low_pages=(1,), text_low_min=60):
    """run the full audit suite; toc check only when toc_pages is given."""
    out = {
        "pdf": pdf,
        "overlap": audit_overlap(pdf),
        "blank": audit_blank(pdf, ignore_low_pages=ignore_low_pages, text_low_min=text_low_min),
        "fill": audit_fill(pdf, low=fill_low),
        "kinsoku": audit_kinsoku(pdf),
    }
    if toc_pages:
        out["toc"] = audit_toc(pdf, n_toc_pages=toc_pages)
    out["ok"] = all(v.get("ok", True) for v in out.values() if isinstance(v, dict))
    return out


def format_report(res):
    """human-readable text summary of an audit_all() result."""
    lines = ["PDF audit: %s" % res.get("pdf", "")]
    ov = res.get("overlap", {})
    lines.append("[overlap] hits=%d offpage=%d %s" % (len(ov.get("hits", [])), len(ov.get("offpage", [])),
                                                       "OK" if ov.get("ok") else "FAIL"))
    for h in ov.get("hits", [])[:12]:
        lines.append("   p%d %.2f %r <> %r @(%.0f,%.0f)" % (h["page"], h["ratio"], h["a"][:22], h["b"][:22], h["x"], h["y"]))
    bk = res.get("blank", {})
    lines.append("[blank] pages=%d blank=%s text_low=%s %s" % (bk.get("pages", 0), bk.get("blank"), bk.get("text_low"),
                                                               "OK" if bk.get("ok") else "FAIL"))
    fl = res.get("fill", {})
    lines.append("[fill] pages=%d low(<%.0f%%)=%s %s" % (fl.get("pages", 0), fl.get("threshold", 0.55) * 100,
                                                         fl.get("low"), "OK" if fl.get("ok") else "FAIL"))
    for it in fl.get("items", []):
        if it.get("low"):
            lines.append("   p%d fill=%.0f%%" % (it["page"], it["fill"] * 100))
    kn = res.get("kinsoku", {})
    lines.append("[kinsoku] violations=%d %s" % (len(kn.get("violations", [])), "OK" if kn.get("ok") else "FAIL"))
    for v in kn.get("violations", [])[:10]:
        lines.append("   p%d %s %r" % (v["page"], v["kind"], v["text"]))
    if "toc" in res:
        tc = res["toc"]
        lines.append("[toc] entries=%d bad=%d %s" % (tc.get("entries", 0), tc.get("bad", 0), "OK" if tc.get("ok") else "FAIL"))
        for d in tc.get("details", []):
            if not d["ok"]:
                lines.append("   BAD %r printed=%s actual=%s" % (d["title"][:36], d["printed"], d["actual"]))
    lines.append("RESULT: %s" % ("PASS" if res.get("ok") else "ISSUES FOUND"))
    return "\n".join(lines)
