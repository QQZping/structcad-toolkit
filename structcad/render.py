# -*- coding: utf-8 -*-
"""Render PDF pages / clipped regions to PNG and dump page text outlines (PyMuPDF)."""
import os

try:
    import fitz  # PyMuPDF
except Exception:  # pragma: no cover
    import pymupdf as fitz


def outline(pdf, preview=110):
    """return [{page, text}] with whitespace-collapsed text preview of every page."""
    doc = fitz.open(pdf)
    out = []
    for i, pg in enumerate(doc):
        t = " ".join(pg.get_text().split())
        out.append({"page": i + 1, "text": t[:preview]})
    doc.close()
    return out


def render_pages(pdf, pages=None, out_dir="renders", tag="page", dpi=110, clip=None):
    """render pages to PNG files; returns list of file paths.

    pages: iterable of 1-based page numbers (None = all pages)
    clip : (x0, y0, x1, y1) fractions of the *page* rect, origin top-left (None = full page)
    """
    doc = fitz.open(pdf)
    os.makedirs(out_dir, exist_ok=True)
    nums = list(pages) if pages else list(range(1, doc.page_count + 1))
    paths = []
    for p in nums:
        pg = doc[p - 1]
        c = None
        if clip:
            r = pg.rect
            a = [float(x) for x in clip]
            c = fitz.Rect(r.x0 + a[0] * r.width, r.y0 + a[1] * r.height,
                          r.x0 + a[2] * r.width, r.y0 + a[3] * r.height)
        pm = pg.get_pixmap(dpi=int(dpi), clip=c)
        fn = os.path.join(out_dir, "%s_p%d%s.png" % (tag, p, "_c" if c else ""))
        pm.save(fn)
        paths.append(fn)
    doc.close()
    return paths
