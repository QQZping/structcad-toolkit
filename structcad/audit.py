# -*- coding: utf-8 -*-
"""PDF layout QA suite for CJK engineering documents.

Checks (all read-only):
  * overlap       text spans overlapping each other / text outside page bounds
  * collision     text vs stroked lines / dark fills / images, and tight text-text overlaps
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


def _candidate_pairs(spans, cell=64.0):
    """yield index pairs (a, b), a < b, whose bboxes may intersect (spatial grid).

    Avoids the O(n^2) all-pairs scan on text-heavy pages (e.g. 89-page calculation books with
    large tables): only spans sharing a grid cell are compared.
    """
    grid = {}
    for idx, sp in enumerate(spans):
        r = sp[0]
        for gx in range(int(r.x0 // cell), int(r.x1 // cell) + 1):
            for gy in range(int(r.y0 // cell), int(r.y1 // cell) + 1):
                grid.setdefault((gx, gy), []).append(idx)
    for idx, sp in enumerate(spans):
        r = sp[0]
        cand = set()
        for gx in range(int(r.x0 // cell), int(r.x1 // cell) + 1):
            for gy in range(int(r.y0 // cell), int(r.y1 // cell) + 1):
                for j in grid.get((gx, gy), ()):
                    if j > idx:
                        cand.add(j)
        for j in sorted(cand):
            yield idx, j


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
        for a, b in _candidate_pairs(spans):
            ra, ta = spans[a]
            rb, tb = spans[b]
            if not ra.intersects(rb):
                continue
            inter = ra & rb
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


def _seg_clip(p1, p2, r):
    """Liang-Barsky: clip segment p1-p2 to rect r=(x0,y0,x1,y1); returns (t0,t1) or None."""
    x0, y0, x1, y1 = r
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, p1[0] - x0), (dx, x1 - p1[0]), (-dy, p1[1] - y0), (dy, y1 - p1[1])):
        if abs(p) < 1e-12:
            if q < 0:
                return None
        else:
            t = q / p
            if p < 0:
                if t > t1:
                    return None
                if t > t0:
                    t0 = t
            else:
                if t < t0:
                    return None
                if t < t1:
                    t1 = t
    return (t0, t1) if t1 > t0 else None


def _drawing_edges(d):
    """line segments (p1, p2) of a get_drawings() path (curves approximated by control polygon)."""
    out = []
    for it in d.get("items", []):
        op = it[0]
        if op == "l":
            out.append((it[1], it[2]))
        elif op == "re":
            rr = it[1]
            if isinstance(rr, fitz.Rect):
                pts = [(rr.x0, rr.y0), (rr.x1, rr.y0), (rr.x1, rr.y1), (rr.x0, rr.y1)]
                out += [(pts[i], pts[(i + 1) % 4]) for i in range(4)]
        elif op == "qu":
            q = it[1]
            pts = [q.ul, q.ur, q.lr, q.ll]
            out += [(pts[i], pts[(i + 1) % 4]) for i in range(4)]
        elif op == "c":
            pts = [it[1], it[2], it[3], it[4]]
            out += [(pts[i], pts[i + 1]) for i in range(3)]
    return out


def audit_collision(pdf, pages=None, text_ratio=0.05, shrink=0.06, min_clip=1.6,
                    min_clip_ratio=0.28, dark_fill=0.55, image_ratio=0.25):
    """text colliding with graphics, dark fills, images, or (slightly) other text.

    Complements audit_overlap (which only compares text spans at a coarse 12% threshold):

      * text-text    two text spans overlap by more than ``text_ratio`` of the smaller bbox
      * text-stroke  a stroked line / box edge passes through the text (table rules, axis lines,
                     walls, dimension lines ...): clipped length inside the text bbox exceeds
                     max(min_clip, min_clip_ratio * min(bbox w, h))
      * text-fill    text sits on a dark filled shape (luminance < dark_fill), i.e. unreadable
      * text-image   text overlaps an embedded raster image by more than ``image_ratio``
    """
    doc = _doc(pdf)
    hits = []
    counts = {"text-text": 0, "text-stroke": 0, "text-fill": 0, "text-image": 0}
    for i, pg in enumerate(doc):
        pno = i + 1
        if pages and pno not in pages:
            continue
        spans = []
        for s in _iter_spans(pg):
            t = s["text"].strip()
            if t:
                spans.append((fitz.Rect(s["bbox"]), t, float(s.get("size", 8.0))))
        if not spans:
            continue
        # ---- text vs text (tight threshold; dot leaders in TOCs are not collisions) ----
        for a, b in _candidate_pairs(spans):
            ra, ta, _sa = spans[a]
            rb, tb, _sb = spans[b]
            if not ta.strip(".·… ") or not tb.strip(".·… "):
                continue
            if not ra.intersects(rb):
                continue
            inter = ra & rb
            ar = inter.width * inter.height
            mn = min(ra.width * ra.height, rb.width * rb.height)
            if mn > 0 and ar / mn > text_ratio:
                counts["text-text"] += 1
                if len(hits) < 200:
                    hits.append({"page": pno, "kind": "text-text", "text": ta[:28], "other": tb[:28],
                                 "ratio": round(ar / mn, 2), "x": round(inter.x0, 1), "y": round(inter.y0, 1)})
        # ---- text vs drawings (stroked lines / dark fills) ----
        try:
            draws = pg.get_drawings()
        except Exception:
            draws = []
        if draws:
            meta = []
            for d in draws:
                drect = d.get("rect")
                if drect is None:
                    meta.append(None)
                    continue
                typ = d.get("type") or ""
                fill = d.get("fill") if typ in ("f", "fs") else None
                lum = None
                if fill is not None and len(fill) >= 3:
                    lum = 0.299 * fill[0] + 0.587 * fill[1] + 0.114 * fill[2]
                ops = [it[0] for it in d.get("items", [])]
                closed = bool(ops) and ((set(ops) <= {"c"}) or (len(ops) == 1 and ops[0] in ("re", "qu")))
                meta.append({"rect": drect, "type": typ, "color": d.get("color"), "lum": lum, "closed": closed})
            for sr, txt, size in spans:
                sh = max(0.4, shrink * size)
                r = fitz.Rect(sr.x0 + sh, sr.y0 + sh, sr.x1 - sh, sr.y1 - sh)
                if r.is_empty or r.width <= 0 or r.height <= 0:
                    continue
                cx, cy = (sr.x0 + sr.x1) / 2.0, (sr.y0 + sr.y1) / 2.0
                # topmost fill covering the text center = what is actually visible behind the text
                top_fill = -1
                for idx, m in enumerate(meta):
                    if m is None or m["lum"] is None:
                        continue
                    dr = m["rect"]
                    if dr.x0 <= cx <= dr.x1 and dr.y0 <= cy <= dr.y1:
                        top_fill = idx
                if top_fill >= 0 and meta[top_fill]["lum"] < dark_fill:
                    counts["text-fill"] += 1
                    if len(hits) < 200:
                        hits.append({"page": pno, "kind": "text-fill", "text": txt[:28],
                                     "x": round(sr.x0, 1), "y": round(sr.y0, 1)})
                for idx, m in enumerate(meta):
                    if m is None or m["type"] not in ("s", "fs") or m["color"] is None:
                        continue
                    drect = m["rect"]
                    # manual bbox overlap test: zero-height/width rects (single horizontal/vertical
                    # lines) are "empty" for Rect.intersects() but can still cross text
                    if drect.x1 < r.x0 or drect.x0 > r.x1 or drect.y1 < r.y0 or drect.y0 > r.y1:
                        continue
                    # text inside its own bubble/box is not a collision; strokes hidden under a
                    # later opaque fill (e.g. the axis line behind a bubble) are not visible
                    if m["closed"] and drect.contains(sr):
                        continue
                    if top_fill > idx:
                        continue
                    lim = max(min_clip, min_clip_ratio * min(r.width, r.height))
                    crossed = False
                    for a, b in _drawing_edges(draws[idx]):
                        tt = _seg_clip(a, b, (r.x0, r.y0, r.x1, r.y1))
                        if not tt:
                            continue
                        seg_len = ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5
                        if (tt[1] - tt[0]) * seg_len >= lim:
                            crossed = True
                            break
                    if crossed:
                        counts["text-stroke"] += 1
                        if len(hits) < 200:
                            hits.append({"page": pno, "kind": "text-stroke", "text": txt[:28],
                                         "x": round(sr.x0, 1), "y": round(sr.y0, 1)})
                        break
        # ---- text vs images ----
        try:
            imgs = pg.get_image_info()
        except Exception:
            imgs = []
        if imgs:
            for sr, txt, _size in spans:
                s_area = sr.width * sr.height
                if s_area <= 0:
                    continue
                for im in imgs:
                    bb = im.get("bbox")
                    if not bb:
                        continue
                    ir = fitz.Rect(bb)
                    if not ir.intersects(sr):
                        continue
                    if (ir & sr).get_area() > image_ratio * s_area:
                        counts["text-image"] += 1
                        if len(hits) < 200:
                            hits.append({"page": pno, "kind": "text-image", "text": txt[:28],
                                         "x": round(sr.x0, 1), "y": round(sr.y0, 1)})
                        break
    doc.close()
    return {"check": "collision", "hits": hits, "counts": counts, "ok": not hits}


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


def audit_all(pdf, toc_pages=None, fill_low=0.55, ignore_low_pages=(1,), text_low_min=60, collision=True):
    """run the full audit suite; toc check only when toc_pages is given.

    ``collision=False`` skips the (slower) text-vs-graphics scan when the caller runs
    ``audit_collision`` separately.
    """
    out = {
        "pdf": pdf,
        "overlap": audit_overlap(pdf),
        "blank": audit_blank(pdf, ignore_low_pages=ignore_low_pages, text_low_min=text_low_min),
        "fill": audit_fill(pdf, low=fill_low),
        "kinsoku": audit_kinsoku(pdf),
    }
    if collision:
        out["collision"] = audit_collision(pdf)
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
    co = res.get("collision", {})
    if co:
        cc = co.get("counts", {})
        lines.append("[collision] total=%d (text-text=%d text-stroke=%d text-fill=%d text-image=%d) %s" % (
            len(co.get("hits", [])), cc.get("text-text", 0), cc.get("text-stroke", 0), cc.get("text-fill", 0),
            cc.get("text-image", 0), "OK" if co.get("ok") else "FAIL"))
        for h in co.get("hits", [])[:12]:
            lines.append("   p%d %s %r @(%.0f,%.0f)" % (h["page"], h["kind"], h.get("text", "")[:22], h.get("x", 0), h.get("y", 0)))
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
