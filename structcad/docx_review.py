# -*- coding: utf-8 -*-
"""Extract review comments + screenshots from a .docx in document order.

Requires ``python-docx``. Useful for turning a teacher's / reviewer's Word file
(paragraph text interleaved with pasted screenshots) into a structured checklist.
"""
import os
import zipfile


def extract(docx_path, out_dir=None, dump_images=True):
    """return {'paragraphs': [...], 'tables': [...], 'images': [paths]}.

    Each paragraph item: {'index', 'style', 'text', 'images': [filenames]} in body order.
    When out_dir is given, embedded media are written to ``<out_dir>/img``.
    """
    import docx
    from docx.oxml.ns import qn

    images = []
    if out_dir and dump_images:
        imgd = os.path.join(out_dir, "img")
        os.makedirs(imgd, exist_ok=True)
        z = zipfile.ZipFile(docx_path)
        for n in z.namelist():
            if n.startswith("word/media/") and not n.endswith("/"):
                fn = os.path.join(imgd, os.path.basename(n))
                with open(fn, "wb") as f:
                    f.write(z.read(n))
                images.append(fn)
        z.close()

    d = docx.Document(docx_path)
    rels = d.part.rels
    paras = []
    for i, para in enumerate(d.paragraphs):
        imgs = []
        for blip in para._p.iter(qn("a:blip")):
            rid = blip.get(qn("r:embed"))
            if rid and rid in rels:
                imgs.append(os.path.basename(rels[rid].target_ref))
        txt = para.text.strip()
        if txt or imgs:
            paras.append({"index": i, "style": para.style.name if para.style is not None else "",
                          "text": txt, "images": imgs})
    tables = []
    for t in d.tables:
        rows = []
        for r in t.rows:
            rows.append([c.text.strip() for c in r.cells])
        tables.append(rows)
    return {"docx": docx_path, "paragraphs": paras, "tables": tables, "images": images}


def to_text(res):
    """plain-text rendering of extract() result (review comments + image markers)."""
    lines = []
    for p in res["paragraphs"]:
        tag = " [%s]" % p["style"] if p["style"] and p["style"] != "Normal" else ""
        im = ("  <<IMG:%s>>" % ",".join(p["images"])) if p["images"] else ""
        lines.append("%03d%s %s%s" % (p["index"], tag, p["text"], im))
    for ti, t in enumerate(res["tables"]):
        lines.append("TABLE %d" % ti)
        for r in t:
            lines.append("  | " + " | ".join(r) + " |")
    return "\n".join(lines)
