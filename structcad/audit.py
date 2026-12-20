# -*- coding: utf-8 -*-
"""PDF layout QA suite for CJK engineering documents.

Checks (all read-only):
  * overlap       text spans overlapping each other / text outside page bounds
  * blank         blank pages and low-text pages (text + vector + image heuristics)
  * fill          page fill ratio (bottom-most content y, ignoring header/footer band)
  * kinsoku       lines starting with closing punctuation or ending with opening bracket
  * toc           printed TOC page numbers vs. actual heading pages
  * font          drawing annotation text smaller than a legibility floor (default 4.5pt)
  * frame         every text span / vector path stays inside the sheet border
  * titleblock    required title-block labels (设计/校对/审核/专业负责人/日期/图号/比例/图幅...)
"""
import re

from reportlab.lib.units import mm

from ._fitz import fitz  # PyMuPDF (prefers `pymupdf`, avoids fitz shim stdout notice)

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


def _iter_spans(pg):
    d = pg.get_text("dict")
    for b in d["blocks"]:
        if b.get("type") != 0:
            continue
        for l in b["lines"]:
            for s in l["spans"]:
                if s["text"].strip():
                    yield s


def audit_font(pdf, min_pt=4.5, pages=None):
    """text spans smaller than ``min_pt`` (drawing annotation legibility floor)."""
    doc = _doc(pdf)
    hits = []
    for i, pg in enumerate(doc):
        pno = i + 1
        if pages and pno not in pages:
            continue
        for s in _iter_spans(pg):
            if float(s.get("size", 0)) + 1e-6 < min_pt:
                hits.append({"page": pno, "size": round(float(s["size"]), 2), "text": s["text"].strip()[:30]})
    doc.close()
    return {"check": "font", "min_pt": min_pt, "hits": hits[:80], "count": len(hits), "ok": not hits}


def audit_frame(pdf, left_mm=25.0, other_mm=10.0, tol=0.8, pages=None):
    """every text span and vector drawing must stay inside the sheet border (outer frame)."""
    doc = _doc(pdf)
    hits = []
    for i, pg in enumerate(doc):
        pno = i + 1
        if pages and pno not in pages:
            continue
        r = pg.rect
        x0, y0 = left_mm * mm, other_mm * mm
        x1, y1 = r.width - other_mm * mm, r.height - other_mm * mm
        for s in _iter_spans(pg):
            b = s["bbox"]
            if b[0] < x0 - tol or b[1] < y0 - tol or b[2] > x1 + tol or b[3] > y1 + tol:
                hits.append({"page": pno, "kind": "text", "text": s["text"].strip()[:30],
                             "bbox": [round(v, 1) for v in b]})
        try:
            draws = pg.get_drawings()
        except Exception:
            draws = []
        for d in draws:
            b = d["rect"]
            if b.x0 < x0 - tol or b.y0 < y0 - tol or b.x1 > x1 + tol or b.y1 > y1 + tol:
                hits.append({"page": pno, "kind": "draw",
                             "bbox": [round(b.x0, 1), round(b.y0, 1), round(b.x1, 1), round(b.y1, 1)]})
    doc.close()
    return {"check": "frame", "hits": hits[:80], "count": len(hits), "ok": not hits}


DEFAULT_TITLE_FIELDS = ("工程名称", "图名", "设计", "校对", "审核", "专业负责人", "日期", "图号", "比例", "图幅")


def audit_titleblock(pdf, fields=DEFAULT_TITLE_FIELDS, pages=None):
    """required title-block labels must appear on the sheet (whitespace-insensitive)."""
    doc = _doc(pdf)
    texts = []
    for i, pg in enumerate(doc):
        if pages and (i + 1) not in pages:
            continue
        texts.append("".join(pg.get_text().split()))
    doc.close()
    blob = "".join(texts)
    missing = [f for f in fields if "".join(str(f).split()) not in blob]
    return {"check": "titleblock", "fields": list(fields), "missing": missing, "ok": not missing}


def audit_sheet(pdf, min_font=4.5, pages=None, require=DEFAULT_TITLE_FIELDS, check_frame=True):
    """combined drawing-sheet checks: frame containment + minimum font size + title block."""
    out = {}
    if check_frame:
        out["frame"] = audit_frame(pdf, pages=pages)
    out["font"] = audit_font(pdf, min_pt=min_font, pages=pages)
    if require:
        out["titleblock"] = audit_titleblock(pdf, fields=require, pages=pages)
    out["ok"] = all(v.get("ok", True) for v in out.values() if isinstance(v, dict))
    return out


def _seg_intersects_rect(p1, p2, rect):
    """True when segment p1-p2 touches the axis-aligned rect (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = rect
    if x1 <= x0 or y1 <= y0:
        return False

    def inside(p):
        return x0 <= p[0] <= x1 and y0 <= p[1] <= y1

    if inside(p1) or inside(p2):
        return True

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    def on_seg(a, b, c):
        return (min(a[0], b[0]) <= c[0] <= max(a[0], b[0])
                and min(a[1], b[1]) <= c[1] <= max(a[1], b[1]))

    def seg_hit(a, b, c, d):
        d1, d2 = cross(c, d, a), cross(c, d, b)
        d3, d4 = cross(a, b, c), cross(a, b, d)
        if ((d1 > 0 > d2) or (d1 < 0 < d2)) and ((d3 > 0 > d4) or (d3 < 0 < d4)):
            return True
        if abs(d1) < 1e-9 and on_seg(c, d, a):
            return True
        if abs(d2) < 1e-9 and on_seg(c, d, b):
            return True
        if abs(d3) < 1e-9 and on_seg(a, b, c):
            return True
        if abs(d4) < 1e-9 and on_seg(a, b, d):
            return True
        return False

    edges = [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)),
             ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]
    return any(seg_hit(p1, p2, e[0], e[1]) for e in edges)


def _drawing_segments(d):
    """flatten a PyMuPDF drawing's path items into line segments ((x0,y0),(x1,y1))."""
    segs = []
    for it in d.get("items") or []:
        op = it[0]
        try:
            if op == "l":
                segs.append(((it[1].x, it[1].y), (it[2].x, it[2].y)))
            elif op == "re":
                r = it[1]
                pts = [(r.x0, r.y0), (r.x1, r.y0), (r.x1, r.y1), (r.x0, r.y1)]
                segs += [(pts[i], pts[(i + 1) % 4]) for i in range(4)]
            elif op == "qu":
                q = it[1]
                pts = [(q.ul.x, q.ul.y), (q.ur.x, q.ur.y), (q.lr.x, q.lr.y), (q.ll.x, q.ll.y)]
                segs += [(pts[i], pts[(i + 1) % 4]) for i in range(4)]
            elif op == "c":
                segs.append(((it[1].x, it[1].y), (it[4].x, it[4].y)))
        except Exception:
            continue
    return segs


def _rgb_luminance(rgb):
    if not rgb:
        return 1.0
    if isinstance(rgb, (int, float)):
        rgb = (rgb,)
    if len(rgb) == 1:
        r = g = b = float(rgb[0])
    elif len(rgb) == 3:
        r, g, b = (float(v) for v in rgb)
    else:
        return 1.0
    return 0.299 * r + 0.587 * g + 0.114 * b


def audit_collision(pdf, pages=None, dark_fill=0.5, text_overlap_ratio=0.18):
    """detect text colliding with vector graphics / fills / images and tight text-text overlaps.

    kinds: ``text-text`` (overlapping spans), ``text-stroke`` (text crossed by a stroked
    line / rectangle edge), ``text-fill`` (text sitting on a dark filled shape) and
    ``text-image`` (text over a raster image).
    """
    doc = _doc(pdf)
    hits = []
    counts = {"text-text": 0, "text-stroke": 0, "text-fill": 0, "text-image": 0}

    def add(pno, kind, text, rc):
        counts[kind] = counts.get(kind, 0) + 1
        hits.append({"page": pno, "kind": kind, "text": text[:30],
                     "x": round((rc[0] + rc[2]) / 2.0, 1), "y": round((rc[1] + rc[3]) / 2.0, 1)})

    for i, pg in enumerate(doc):
        pno = i + 1
        if pages and pno not in pages:
            continue
        # ---- text spans ----
        spans = []
        for b in pg.get_text("dict")["blocks"]:
            if b.get("type") != 0:
                continue
            for l in b["lines"]:
                for s in l["spans"]:
                    t = s["text"].strip()
                    if t:
                        rc = fitz.Rect(s["bbox"])
                        if rc.width > 0.5 and rc.height > 0.5:
                            spans.append({"rect": rc, "text": t, "size": float(s.get("size", 0) or 0)})
        # ---- vector drawings ----
        try:
            draws = pg.get_drawings()
        except Exception:
            draws = []
        strokes, fills = [], []
        for d in draws:
            dtype = d.get("type") or ""
            rc = d.get("rect")
            fill = d.get("fill")
            if "s" in dtype and rc is not None:
                strokes.append((fitz.Rect(rc), _drawing_segments(d)))
            if "f" in dtype and fill is not None and rc is not None:
                lum = _rgb_luminance(fill)
                if lum < dark_fill:
                    fills.append((fitz.Rect(rc), lum))
        # ---- placed images ----
        images = []
        try:
            for info in pg.get_image_info():
                bb = info.get("bbox")
                if bb:
                    images.append(fitz.Rect(bb))
        except Exception:
            images = []

        # text vs text
        for a in range(len(spans)):
            ra = spans[a]["rect"]
            ra = fitz.Rect(ra.x0, ra.y0, ra.x1, ra.y1)
            for b in range(a + 1, len(spans)):
                rb = spans[b]["rect"]
                inter = ra & rb
                if inter.is_empty or inter.width < 0.8 or inter.height < 0.8:
                    continue
                mn = min(ra.width * ra.height, rb.width * rb.height)
                if mn > 0 and (inter.width * inter.height) / mn >= text_overlap_ratio:
                    add(pno, "text-text", spans[a]["text"] + " / " + spans[b]["text"], tuple(inter))

        # text vs strokes / dark fills / images
        for sp in spans:
            rc = sp["rect"]
            # inner rect: ignore strokes grazing the outer bbox padding
            mx = min(1.5, rc.width * 0.2)
            my = min(2.0, rc.height * 0.22)
            inner = (rc.x0 + mx, rc.y0 + my, rc.x1 - mx, rc.y1 - my)
            if inner[2] > inner[0] and inner[3] > inner[1]:
                for drc, segs in strokes:
                    if not (drc.x0 <= inner[2] and drc.x1 >= inner[0]
                            and drc.y0 <= inner[3] and drc.y1 >= inner[1]):
                        continue
                    if any(_seg_intersects_rect(p1, p2, inner) for p1, p2 in segs):
                        add(pno, "text-stroke", sp["text"], tuple(rc))
                        break
            cx, cy = (rc.x0 + rc.x1) / 2.0, (rc.y0 + rc.y1) / 2.0
            for frc, _lum in fills:
                if frc.x0 <= cx <= frc.x1 and frc.y0 <= cy <= frc.y1:
                    add(pno, "text-fill", sp["text"], tuple(rc))
                    break
            for irc in images:
                if irc.x0 <= cx <= irc.x1 and irc.y0 <= cy <= irc.y1:
                    add(pno, "text-image", sp["text"], tuple(rc))
                    break
    doc.close()
    return {"check": "collision", "hits": hits, "counts": counts, "ok": not hits}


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
    if "sheet" in res:
        sh = res["sheet"]
        fr, fo, tb = sh.get("frame", {}), sh.get("font", {}), sh.get("titleblock", {})
        lines.append("[sheet] frame=%s font=%s titleblock=%s %s" % (
            "OK" if fr.get("ok", True) else "FAIL(%d)" % fr.get("count", 0),
            "OK" if fo.get("ok", True) else "FAIL(%d)" % fo.get("count", 0),
            "OK" if tb.get("ok", True) else "MISSING(%s)" % ",".join(tb.get("missing", [])),
            "OK" if sh.get("ok") else "FAIL"))
        for h in fr.get("hits", [])[:8]:
            lines.append("   frame p%s %s %s" % (h.get("page"), h.get("kind"), h.get("bbox")))
        for h in fo.get("hits", [])[:8]:
            lines.append("   font p%s %.2fpt %r" % (h.get("page"), h.get("size", 0), h.get("text", "")))
    lines.append("RESULT: %s" % ("PASS" if res.get("ok") else "ISSUES FOUND"))
    return "\n".join(lines)
