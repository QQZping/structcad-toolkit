# -*- coding: utf-8 -*-
"""ReportLab helpers for Chinese engineering documents.

Features:
  * CJK font registration (Windows SimSun/SimHei/FangSong/KaiTi with CID fallback)
  * kinsoku (禁则) patch for ReportLab Paragraph
  * ``Book``: A4 document builder with running header/footer, cover, detailed TOC
    with dot leaders and real page numbers (two-pass), full-width tables, landscape
    figure pages, and ``gssap()`` to render parsed GSSAP output as clean tables.
"""
import os
import re
import sys

from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer,
                                Table, TableStyle, PageBreak, Preformatted, Flowable)

# ---------------------------------------------------------------------------
# fonts
# ---------------------------------------------------------------------------
_FONT_FILES = {
    "hei": ("SimHei", "simhei.ttf"),
    "song": ("SimSun", "simsun.ttc"),
    "fang": ("FangSong", "simfang.ttf"),
    "kai": ("KaiTi", "simkai.ttf"),
}
_registered = False


def _font_dirs():
    dirs = []
    env = os.environ.get("STRUCTCAD_FONT_DIR")
    if env:
        dirs.extend(env.split(os.pathsep))
    win = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")
    dirs.extend([win, r"C:\Windows\Fonts", "/usr/share/fonts", "/usr/local/share/fonts"])
    return [d for d in dirs if d and os.path.isdir(d)]


def register_fonts():
    """Register CJK fonts once. Falls back to ReportLab built-in CID fonts."""
    global _registered
    if _registered:
        return
    dirs = _font_dirs()
    for key, (name, fn) in _FONT_FILES.items():
        path = None
        for d in dirs:
            for root, _dirs, files in os.walk(d):
                if fn in [f.lower() for f in files]:
                    for f in files:
                        if f.lower() == fn:
                            path = os.path.join(root, f)
                            break
                if path:
                    break
            if path:
                break
        try:
            if path:
                pdfmetrics.registerFont(TTFont(name, path, subfontIndex=0) if path.lower().endswith(".ttc")
                                        else TTFont(name, path))
        except Exception:
            pass
    _registered = True


register_fonts()


def _font(name, fallback):
    try:
        pdfmetrics.getFont(name)
        return name
    except Exception:
        try:
            from reportlab.pdfbase.cidfonts import UnicodeCIDFont
            pdfmetrics.registerFont(UnicodeCIDFont("STSong-Light"))
        except Exception:
            pass
        return "STSong-Light"


HEI = _font("SimHei", "STSong-Light")
SONG = _font("SimSun", "STSong-Light")
FANG = _font("FangSong", "STSong-Light")
KAI = _font("KaiTi", "STSong-Light")

# ---------------------------------------------------------------------------
# CJK kinsoku (禁则) patch for ReportLab
# ---------------------------------------------------------------------------
_PUNCT_START = set(u"，。；：、？！）】》」』”’…—～%‰℃,.;:?!)]}")
_PUNCT_END = set(u"（【《「『“‘([{")


def _kinsoku_dumbSplit(word, widths, maxWidths):
    from unicodedata import category as _cat
    if not isinstance(maxWidths, (list, tuple)):
        maxWidths = [maxWidths]
    lines = []
    i = widthUsed = lineStartPos = 0
    maxWidth = maxWidths[0]
    nW = len(word)
    while i < nW:
        w = widths[i]
        c = word[i]
        widthUsed += w
        i += 1
        if widthUsed > maxWidth + 0.0001 and widthUsed > 0:
            extraSpace = maxWidth - widthUsed
            if ord(c) < 0x3000:
                limitCheck = (lineStartPos + i) >> 1
                for j in range(i - 1, limitCheck, -1):
                    cj = word[j]
                    if _cat(cj) == "Zs" or ord(cj) >= 0x3000:
                        k = j + 1
                        if k < i:
                            j = k + 1
                            extraSpace += sum(widths[j:i])
                            w = widths[k]
                            c = word[k]
                            i = j
                            break
            if i > lineStartPos + 1 and word[i - 1] not in _PUNCT_START:
                i -= 1
                extraSpace += widths[i]
            while i < nW and word[i] in _PUNCT_START:
                extraSpace -= widths[i]
                widthUsed += widths[i]
                i += 1
            while i > lineStartPos + 1 and word[i - 1] in _PUNCT_END:
                i -= 1
                extraSpace += widths[i]
            lines.append([extraSpace, word[lineStartPos:i].strip()])
            try:
                maxWidth = maxWidths[len(lines)]
            except IndexError:
                maxWidth = maxWidths[-1]
            lineStartPos = i
            widthUsed = 0
    if widthUsed > 0:
        lines.append([maxWidth - widthUsed, word[lineStartPos:]])
    return lines


def _kinsoku_cjkFragSplit(frags, maxWidths, calcBounds, encoding="utf8"):
    import reportlab.platypus.paragraph as _rp
    U = []
    for f in frags:
        text = f.text
        if isinstance(text, bytes):
            text = text.decode(encoding)
        if text:
            U.extend([_rp.cjkU(t, f, encoding) for t in text])
        else:
            U.append(_rp.cjkU(text, f, encoding))
    lines = []
    i = widthUsed = lineStartPos = 0
    maxWidth = maxWidths[0]
    nU = len(U)
    while i < nU:
        u = U[i]
        i += 1
        w = u.width
        if hasattr(w, "normalizedValue"):
            w._normalizer = maxWidth
            w = w.normalizedValue(maxWidth)
        widthUsed += w
        lineBreak = hasattr(u.frag, "lineBreak")
        endLine = (widthUsed > maxWidth + 0.0001 and widthUsed > 0) or lineBreak
        if endLine:
            extraSpace = maxWidth - widthUsed
            if not lineBreak:
                if ord(u) < 0x3000:
                    from unicodedata import category as _cat
                    limitCheck = (lineStartPos + i) >> 1
                    for j in range(i - 1, limitCheck, -1):
                        uj = U[j]
                        if uj and _cat(uj) == "Zs" or ord(uj) >= 0x3000:
                            k = j + 1
                            if k < i:
                                j = k + 1
                                extraSpace += sum(U[ii].width for ii in range(j, i))
                                w = U[k].width
                                u = U[k]
                                i = j
                                break
                if i > lineStartPos + 1 and chr(ord(U[i - 1])) not in _PUNCT_START:
                    i -= 1
                    extraSpace += U[i].width
                while i < nU and chr(ord(U[i])) in _PUNCT_START:
                    extraSpace -= U[i].width
                    widthUsed += U[i].width
                    i += 1
                while i > lineStartPos + 1 and chr(ord(U[i - 1])) in _PUNCT_END:
                    i -= 1
                    extraSpace += U[i].width
            lines.append(_rp.makeCJKParaLine(U[lineStartPos:i], maxWidth, widthUsed, extraSpace, lineBreak, calcBounds))
            try:
                maxWidth = maxWidths[len(lines)]
            except IndexError:
                maxWidth = maxWidths[-1]
            lineStartPos = i
            widthUsed = 0
    if widthUsed > 0:
        lines.append(_rp.makeCJKParaLine(U[lineStartPos:], maxWidth, widthUsed, maxWidth - widthUsed, False, calcBounds))
    return _rp.ParaLines(kind=1, lines=lines)


def _install_kinsoku():
    try:
        import reportlab.lib.textsplit as _ts
        import reportlab.platypus.paragraph as _rp
        _ts.dumbSplit = _kinsoku_dumbSplit
        _rp.cjkFragSplit = _kinsoku_cjkFragSplit
    except Exception:
        pass


_install_kinsoku()


def read_gbk(path):
    with open(path, "rb") as f:
        return f.read().decode("gbk", "replace")


# ---------------------------------------------------------------------------
# paragraph styles
# ---------------------------------------------------------------------------
def styles():
    register_fonts()
    S = {}
    S["h1"] = ParagraphStyle("h1", fontName=HEI, fontSize=16, leading=24, spaceBefore=6, spaceAfter=10, alignment=TA_LEFT)
    S["h2"] = ParagraphStyle("h2", fontName=HEI, fontSize=13, leading=20, spaceBefore=8, spaceAfter=6)
    S["h3"] = ParagraphStyle("h3", fontName=HEI, fontSize=11, leading=17, spaceBefore=6, spaceAfter=4)
    S["body"] = ParagraphStyle("body", fontName=SONG, fontSize=10, leading=16, spaceAfter=3, alignment=TA_JUSTIFY,
                               firstLineIndent=20, wordWrap="CJK")
    S["body0"] = ParagraphStyle("body0", fontName=SONG, fontSize=10, leading=16, spaceAfter=3, alignment=TA_JUSTIFY,
                                wordWrap="CJK")
    S["small"] = ParagraphStyle("small", fontName=SONG, fontSize=8.5, leading=12.5, wordWrap="CJK")
    S["cell"] = ParagraphStyle("cell", fontName=SONG, fontSize=8.2, leading=10.8, wordWrap="CJK")
    S["cellc"] = ParagraphStyle("cellc", fontName=SONG, fontSize=8.2, leading=10.8, alignment=TA_CENTER, wordWrap="CJK")
    S["cellh"] = ParagraphStyle("cellh", fontName=HEI, fontSize=8.4, leading=11, alignment=TA_CENTER, wordWrap="CJK")
    S["cap"] = ParagraphStyle("cap", fontName=HEI, fontSize=9.5, leading=14, alignment=TA_CENTER, spaceBefore=4, spaceAfter=4)
    S["mono"] = ParagraphStyle("mono", fontName=SONG, fontSize=5.8, leading=7.3, wordWrap="CJK", leftIndent=21)
    S["toc"] = ParagraphStyle("toc", fontName=SONG, fontSize=11, leading=19)
    return S


def wrap_units(line, maxu=80.0):
    """wrap monospace GBK text so visual width (CJK=1, ASCII=0.5) <= maxu."""
    out, cur, w = [], "", 0.0
    for ch in line:
        cw = 1.0 if ord(ch) > 127 else 0.5
        if w + cw > maxu:
            out.append(cur)
            cur, w = ch, cw
        else:
            cur += ch
            w += cw
    out.append(cur)
    return out


def gssap_pre(txt, maxu=80.0):
    lines = []
    for ln in txt.replace("\r", "").split("\n"):
        ln = ln.rstrip()
        lines.extend(wrap_units(ln, maxu) if ln else [""])
    return lines


# ---------------------------------------------------------------------------
# TOC flowable with dot leaders
# ---------------------------------------------------------------------------
class _TocFlow(Flowable):
    """detailed TOC lines with dot leaders (title ...... page)."""

    def __init__(self, items, width):
        Flowable.__init__(self)
        self.items = items  # list of (idx, lvl, text, page)
        self.width = width
        self.adv = [21.5 if lvl == 1 else (18.2 if lvl == 2 else 16.8) for (_, lvl, _, _) in items]
        self.height = sum(self.adv) + 4.0

    def wrap(self, aw, ah):
        return (self.width, self.height)

    def draw(self):
        c = self.canv
        y = self.height - 14.0
        for (idx, lvl, t, pg), a in zip(self.items, self.adv):
            fs = 10.8 if lvl == 1 else (10.0 if lvl == 2 else 9.4)
            fn = HEI if lvl == 1 else SONG
            ind = 0.0 if lvl == 1 else (14.0 if lvl == 2 else 28.0)
            c.setFillGray(0)
            pgs = str(pg) if pg else ""
            c.setFont(SONG, 10)
            pw = c.stringWidth(pgs, SONG, 10)
            avail = self.width - ind - pw - 18.0
            c.setFont(fn, fs)
            tw = c.stringWidth(t, fn, fs)
            if avail > 0 and tw > avail:
                # long CJK titles used to run into the dot leader / page number: shrink to fit
                fs = max(6.8, fs * avail / tw)
                c.setFont(fn, fs)
                tw = c.stringWidth(t, fn, fs)
            c.drawString(ind, y, t)
            x0 = ind + tw + 9.0
            x1 = self.width - pw - 4.0
            if x1 > x0 + 6.0:
                c.setFillGray(0.35)
                c.setFont(SONG, 9)
                dw_ = c.stringWidth(".", SONG, 9)
                step = dw_ + 1.35
                n = int((x1 - x0 - dw_) / step) + 1
                if n > 0:
                    to = c.beginText(x0, y)
                    to.setFont(SONG, 9)
                    to.setCharSpace(step - dw_)
                    to.textOut("." * n)
                    c.drawText(to)
                c.setFillGray(0)
            c.setFont(SONG, 10)
            c.drawRightString(self.width, y, pgs)
            y -= a


class DrawFlow(Flowable):
    """embed arbitrary canvas drawing callback fn(c, w, h) as a flowable."""

    def __init__(self, fn, width, height):
        Flowable.__init__(self)
        self.fn = fn
        self.width = width
        self.height = height

    def wrap(self, aw, ah):
        return self.width, self.height

    def draw(self):
        c = self.canv
        c.saveState()
        self.fn(c, self.width, self.height)
        c.restoreState()


class Book:
    """A4 portrait document with running header/footer + cover (two-pass TOC with page numbers)."""

    def __init__(self, path, title="", header="", pagesize=None):
        register_fonts()
        self.path = path
        self.title = title
        self.header = header
        self.pagesize = pagesize or A4
        self.S = styles()
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        self.story = []
        self.toc = []
        self._land_open = False

    # ----- doc template -----
    def _mkdoc(self):
        doc = BaseDocTemplate(self.path, pagesize=self.pagesize, leftMargin=22 * mm, rightMargin=20 * mm,
                              topMargin=20 * mm, bottomMargin=18 * mm, title=self.title, author="")
        fr = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="fr")
        lw, lh = landscape(self.pagesize)
        frl = Frame(22 * mm, 12 * mm, lw - 42 * mm, lh - 30 * mm, id="frl")
        doc.addPageTemplates([PageTemplate(id="main", frames=[fr], onPage=self._deco),
                              PageTemplate(id="land", pagesize=landscape(self.pagesize), frames=[frl], onPage=self._deco)])
        return doc

    def _deco(self, canv, doc):
        canv.saveState()
        pn = canv.getPageNumber()
        pw, ph = canv._pagesize
        if pn > 1 and self.header:
            canv.setFont(SONG, 8)
            canv.setFillGray(0.35)
            canv.drawString(22 * mm, ph - 12 * mm, self.header)
            canv.setStrokeGray(0.55)
            canv.setLineWidth(0.4)
            canv.line(22 * mm, ph - 13.5 * mm, pw - 20 * mm, ph - 13.5 * mm)
        if pn > 1:
            canv.setFont(SONG, 8.5)
            canv.setFillGray(0.2)
            canv.drawCentredString(pw / 2.0, 8 * mm, "- %d -" % pn)
        canv.restoreState()

    # ----- landscape figure page -----
    def _close_land(self):
        if self._land_open:
            from reportlab.platypus.doctemplate import NextPageTemplate
            self.story.append(NextPageTemplate("main"))
            self.story.append(PageBreak())
            self._land_open = False

    def land_fig(self, fn, hpt, cap=None):
        """insert a landscape page carrying a full-width figure callback fn(c, w, h)."""
        from reportlab.platypus.doctemplate import NextPageTemplate
        if self._land_open:
            self.story.append(PageBreak())
        else:
            self.story.append(NextPageTemplate("land"))
            self.story.append(PageBreak())
        from reportlab.platypus import KeepTogether
        W = landscape(self.pagesize)[0] - 42 * mm - 26
        block = []
        if cap:
            block.append(Paragraph(cap, self.S["cap"]))
        block.append(DrawFlow(fn, W, hpt))
        # keep caption and figure on the same landscape page (never split across pages)
        self.story.append(KeepTogether(block))
        self._land_open = True

    # ----- building blocks -----
    def add(self, flow):
        self._close_land()
        self.story.append(flow)

    def h1(self, t, toc=True):
        self._close_land()
        if toc:
            self.toc.append((1, t))
        self.story.append(Paragraph(t, self.S["h1"]))

    def h2(self, t, toc=True):
        self._close_land()
        if toc:
            self.toc.append((2, t))
        self.story.append(Paragraph(t, self.S["h2"]))

    def h3(self, t, toc=True):
        self._close_land()
        if toc:
            self.toc.append((3, t))
        self.story.append(Paragraph(t, self.S["h3"]))

    def gssap(self, txt, width=None, clean_nan=True):
        """render a GSSAP text output as clean formatted tables (full text width).

        ``clean_nan`` replaces GSSAP's numerical-failure tokens (``-nan(ind)`` / ``nan``)
        with ``—`` so a failed eigenvalue run does not print raw NaN garbage into the book."""
        self._close_land()
        if clean_nan and txt:
            txt = re.sub(r"-?nan\(ind\)", "—", txt)
            txt = re.sub(r"(?<![A-Za-z0-9_])nan(?![A-Za-z0-9_])", "—", txt)
        from . import gssap as gf
        width = width or (A4[0] - 22 * mm - 20 * mm)
        items = gf.parse_gssap(txt)
        items = gf.drop_modesum(items)
        last_idx = {}
        for idx, it in enumerate(items):
            if it[0] == "h":
                last_idx[it[1]] = idx
        hstyle = ParagraphStyle("gsh", fontName=HEI, fontSize=9.6, leading=13.8, spaceBefore=6.5, spaceAfter=2.5,
                                textColor=colors.HexColor("#111111"))
        pstyle = ParagraphStyle("gsp", fontName=SONG, fontSize=8.3, leading=11.8, leftIndent=10, spaceAfter=1.4,
                                wordWrap="CJK")
        for idx, it in enumerate(items):
            if it[0] == "h":
                if last_idx[it[1]] != idx:
                    continue
                self.story.append(Paragraph(it[1], hstyle))
            elif it[0] == "p":
                self.story.append(Paragraph(it[1], pstyle))
            elif it[0] == "kv":
                pairs = it[1]
                if len(pairs) == 1 and not pairs[0][1] and (len(pairs[0][0]) > 6 or pairs[0][0] == "目录"):
                    self.story.append(Paragraph(pairs[0][0], hstyle))
                else:
                    self.story.append(gf.kv_flow(pairs, width))
                    self.story.append(Spacer(1, 3))
            elif it[0] == "table":
                self.story.append(gf.table_flow(it[1], width))
                self.story.append(Spacer(1, 4.5))

    def p(self, t, style="body"):
        self._close_land()
        t = re.sub(r"<(?!/?b>)", "&lt;", t)
        self.story.append(Paragraph(t, self.S[style]))

    def cap(self, t):
        self._close_land()
        self.story.append(Paragraph(t, self.S["cap"]))

    def space(self, h=6):
        self._close_land()
        self.story.append(Spacer(1, h))

    def pagebreak(self):
        if self._land_open:
            self._close_land()
            return
        self.story.append(PageBreak())

    def pre(self, txt, maxu=80.0, title=None):
        self._close_land()
        if title:
            self.cap(title)
        lines = gssap_pre(txt, maxu)
        chunk = 18
        for i in range(0, len(lines), chunk):
            self.story.append(Preformatted("\n".join(lines[i:i + chunk]) or " ", self.S["mono"]))

    def body_width(self):
        """usable text width in points (476.2pt on A4 with 22mm/20mm side margins)."""
        return self.pagesize[0] - 22 * mm - 20 * mm

    def kv_table(self, pairs, fs=7.5):
        """standard 4-column 项目/取值 table (full body width, gray header, repeat header)."""
        self._close_land()
        from . import gssap as gf
        self.story.append(gf.kv_flow(list(pairs), self.body_width(), fs=fs))
        self.space(3)

    def table(self, rows, widths=None, header_rows=1, align="CENTER", font_size=8.2, gray_header=True, fs=None,
              full_width=True):
        """rows: list of lists of str (or flowables).

        When ``full_width`` is True (default) the columns are scaled to fill the whole body
        width (476.2pt on A4), so every standard table is flush with both margins.
        """
        self._close_land()
        body = self.body_width()
        if full_width and rows:
            ncols = max(len(r) for r in rows)
            if widths is None:
                widths = [body / ncols] * ncols
            else:
                tot = float(sum(widths)) or 1.0
                widths = [w * body / tot for w in widths]
        if fs is not None:
            cs = ParagraphStyle("cs", fontName=SONG, fontSize=fs, leading=fs * 1.35, wordWrap="CJK")
            ch = ParagraphStyle("ch", fontName=HEI, fontSize=fs, leading=fs * 1.35, alignment=TA_CENTER, wordWrap="CJK")
        else:
            cs, ch = self.S["cell"], self.S["cellh"]
        data = []
        for ri, r in enumerate(rows):
            row = []
            for c in r:
                if isinstance(c, str):
                    c = re.sub(r"<(?!/?b>)", "&lt;", c)
                    if fs is not None:
                        st_ = ch if ri < header_rows else cs
                        if ri < header_rows and any(ch_ in c for ch_ in "²³"):
                            st_ = ParagraphStyle("cs2", fontName=SONG, fontSize=fs, leading=fs * 1.35,
                                                 alignment=TA_CENTER, wordWrap="CJK")
                        row.append(Paragraph(c, st_))
                    else:
                        st_ = self.S["cellc"] if align == "CENTER" else self.S["cell"]
                        if ri < header_rows and any(ch_ in c for ch_ in "²³"):
                            st_ = ParagraphStyle("ch2", fontName=SONG, fontSize=8.2, leading=10.8,
                                                 alignment=TA_CENTER, wordWrap="CJK")
                        row.append(Paragraph(c, st_))
                else:
                    row.append(c)
            data.append(row)
        t = Table(data, colWidths=widths, repeatRows=header_rows)
        st = [("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#555555")),
              ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
              ("LEFTPADDING", (0, 0), (-1, -1), 2.5), ("RIGHTPADDING", (0, 0), (-1, -1), 2.5),
              ("TOPPADDING", (0, 0), (-1, -1), 2.0), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.0)]
        if header_rows and gray_header:
            st.append(("BACKGROUND", (0, 0), (-1, header_rows - 1), colors.HexColor("#e8e8e8")))
        t.setStyle(TableStyle(st))
        self.story.append(t)
        self.space(4)

    def cover(self, title_lines, sub_lines=None, date_line=""):
        """full-page cover built from flowables (no header on page 1)."""
        self.story.append(Spacer(1, 52 * mm))
        for i, (txt, sz, fn) in enumerate(title_lines):
            st = ParagraphStyle("cv%d" % i, fontName=fn, fontSize=sz, leading=sz * 1.5, alignment=TA_CENTER)
            self.story.append(Paragraph(txt, st))
        self.story.append(Spacer(1, 16 * mm))
        for txt, sz, fn in (sub_lines or []):
            st = ParagraphStyle("cs%d" % sz, fontName=fn, fontSize=sz, leading=sz * 1.7, alignment=TA_CENTER)
            self.story.append(Paragraph(txt, st))
        self.story.append(Spacer(1, 62 * mm))
        items = date_line if isinstance(date_line, list) else [(date_line, 12)]
        for it in items:
            txt, sz = (it, 12) if isinstance(it, str) else it
            st = ParagraphStyle("cd", fontName=SONG, fontSize=sz, leading=sz * 1.8, alignment=TA_CENTER)
            self.story.append(Paragraph(txt, st))
        self.pagebreak()

    # ----- TOC -----
    def _toc_chunks(self, entries, pages=None):
        chunks, cur, h = [], [], 0.0
        for i, (lvl, t) in enumerate(entries):
            adv = 21.5 if lvl == 1 else (18.2 if lvl == 2 else 16.8)
            if h + adv > 640 and cur:
                chunks.append(cur)
                cur, h = [], 0.0
            cur.append((i, lvl, t, pages[i] if pages else ""))
            h += adv
        if cur:
            chunks.append(cur)
        return chunks

    def _toc_flow(self, toc_title, entries, pages=None):
        width = A4[0] - 22 * mm - 20 * mm
        flow = [Paragraph(toc_title, ParagraphStyle("toch", fontName=HEI, fontSize=18, leading=30,
                                                    alignment=TA_CENTER, spaceAfter=12))]
        chunks = self._toc_chunks(entries, pages)
        for ch in chunks:
            flow.append(_TocFlow(ch, width))
            if len(chunks) > 1 and ch is not chunks[-1]:
                flow.append(PageBreak())
        flow.append(PageBreak())
        return flow

    def _find_pages(self, entries, start=1):
        """locate page number of each heading text by scanning the built PDF text."""
        try:
            from ._fitz import fitz
        except Exception:
            return None
        doc = fitz.open(self.path)
        ptxt = ["".join(pg.get_text().split()) for pg in doc]
        doc.close()
        pages = []
        for lvl, t in entries:
            key = "".join(t.split())[:14]
            pno = ""
            for i in range(start, len(ptxt)):
                if len(key) <= 4 and key[:1] == "Q" and key[1:].isdigit():
                    hit = (key + "：") in ptxt[i] or (key + ":") in ptxt[i]
                else:
                    hit = key in ptxt[i]
                if hit:
                    pno = str(i + 1)
                    break
            pages.append(pno)
        return pages

    def build(self, toc_title="目  录", toc_entries=None):
        entries = toc_entries if toc_entries is not None else self.toc
        idx = 0
        for i, f in enumerate(self.story):
            if isinstance(f, PageBreak):
                idx = i + 1
                break
        # pass 1: TOC without page numbers
        story1 = self.story[:idx] + self._toc_flow(toc_title, entries, None) + self.story[idx:]
        doc = self._mkdoc()
        doc.build(story1)
        # pass 2: TOC with page numbers located from pass 1
        n_toc = len(self._toc_chunks(entries))
        pages = self._find_pages(entries, start=(1 if idx > 0 else 0) + n_toc)
        if pages and any(pages):
            for f in self.story:
                if hasattr(f, "_postponed"):
                    try:
                        delattr(f, "_postponed")
                    except Exception:
                        pass
            story2 = self.story[:idx] + self._toc_flow(toc_title, entries, pages) + self.story[idx:]
            doc = self._mkdoc()
            doc.build(story2)
