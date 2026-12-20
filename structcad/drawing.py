# -*- coding: utf-8 -*-
"""Generic 2D structural drawing toolkit for ReportLab canvas (A2/A3 sheets).

All coordinates are model metres (x right, y up); ``View`` maps them into a page box.
Everything here is project-agnostic: pass your own axes, walls, beams and slabs.

Design rules baked in (learned from review iterations):
  * walls are drawn from centre lines with junction-aware end extension (no gaps / no stubs)
  * dense axis labels are staggered in two rows automatically
  * arrow callouts keep text outside the wall (never white patches covering geometry)
  * title block carries 设计/校对/审核/专业负责人/日期 signature row
"""
import math

from reportlab.lib.units import mm

from .report import HEI, SONG, FANG


# ---------------------------------------------------------------------------
# coordinate mapping
# ---------------------------------------------------------------------------
def inner_frame_rect(pw, ph, left_mm=25.0, other_mm=10.0, inset=4.0):
    """inner drawing border (x0, y0, x1, y1) in points, matching ``frame_sheet`` margins."""
    return (left_mm * mm + inset, other_mm * mm + inset,
            pw - other_mm * mm - inset, ph - other_mm * mm - inset)


class View:
    """map model metres (x,y up) to canvas points, fitting bbox into a page box."""

    def __init__(self, canv, xmin, ymin, xmax, ymax, box):
        self.c = canv
        self.xmin, self.ymin = xmin, ymin
        bw, bh = xmax - xmin, ymax - ymin
        W, H = box[2] - box[0], box[3] - box[1]
        self.s = min(W / bw, H / bh)
        self.ox = box[0] + (W - bw * self.s) / 2.0 - xmin * self.s
        self.oy = box[1] + (H - bh * self.s) / 2.0 - ymin * self.s

    def X(self, x):
        return self.ox + x * self.s

    def Y(self, y):
        return self.oy + y * self.s


# ---------------------------------------------------------------------------
# walls / beams / slabs
# ---------------------------------------------------------------------------
def _end_ext(px, py, orient, ref):
    """extension length at a wall end: half thickness of a perpendicular wall meeting there."""
    e = 0.0
    for o in ref:
        if orient == 0:
            if abs(o["x1"] - o["x2"]) > 1e-6 or abs(o["x1"] - px) > 0.15:
                continue
            lo, hi = min(o["y1"], o["y2"]), max(o["y1"], o["y2"])
            if lo - 0.15 <= py <= hi + 0.15:
                e = max(e, o["t"] / 2.0)
        else:
            if abs(o["y1"] - o["y2"]) > 1e-6 or abs(o["y1"] - py) > 0.15:
                continue
            lo, hi = min(o["x1"], o["x2"]), max(o["x1"], o["x2"])
            if lo - 0.15 <= px <= hi + 0.15:
                e = max(e, o["t"] / 2.0)
    return e


def wall_rects(walls, ref=None, ext=None, bounds=None, min_len=0.12):
    """wall drawing rects (xa, ya, xb, yb, t): centre line ±t/2, junction-aware ends."""
    ref = walls if ref is None else ref
    out = []
    for w in walls:
        x1, y1, x2, y2, t = w["x1"], w["y1"], w["x2"], w["y2"], w["t"]
        if abs(x1 - x2) + abs(y1 - y2) < min_len:
            continue
        if bounds and (min(x1, x2) < bounds[0] or max(x1, x2) > bounds[2]
                       or min(y1, y2) < bounds[1] or max(y1, y2) > bounds[3]):
            continue
        if abs(y1 - y2) < 1e-6:
            xa, xb = min(x1, x2), max(x1, x2)
            ya, yb = y1 - t / 2.0, y1 + t / 2.0
            e0 = ext * t if ext is not None else _end_ext(xa, y1, 0, ref)
            e1 = ext * t if ext is not None else _end_ext(xb, y1, 0, ref)
            xa -= e0
            xb += e1
        else:
            ya, yb = min(y1, y2), max(y1, y2)
            xa, xb = x1 - t / 2.0, x1 + t / 2.0
            e0 = ext * t if ext is not None else _end_ext(x1, ya, 1, ref)
            e1 = ext * t if ext is not None else _end_ext(x1, yb, 1, ref)
            ya -= e0
            yb += e1
        out.append((xa, ya, xb, yb, t))
    return out


def draw_walls(view, walls, fill=0.42, outline=None, lw=0.35, ext=None, bounds=None):
    c = view.c
    c.saveState()
    c.setLineWidth(lw)
    for (xa, ya, xb, yb, t) in wall_rects(walls, ext=ext, bounds=bounds):
        px, py = view.X(xa), view.Y(ya)
        pw, ph = (xb - xa) * view.s, (yb - ya) * view.s
        if fill is not None:
            c.setFillGray(fill)
            c.rect(px, py, pw, ph, stroke=0, fill=1)
        if outline is not None:
            c.setStrokeGray(outline)
            c.rect(px, py, pw, ph, stroke=1, fill=0)
    c.restoreState()


def draw_beams(view, beams, lw=0.5, g=0.2):
    c = view.c
    c.saveState()
    c.setStrokeGray(g)
    c.setLineWidth(lw)
    for b in beams:
        c.line(view.X(b["x1"]), view.Y(b["y1"]), view.X(b["x2"]), view.Y(b["y2"]))
    c.restoreState()


def draw_slabs(view, slabs, lw=0.5, g=0.55, dash=None):
    c = view.c
    c.saveState()
    c.setStrokeGray(g)
    c.setLineWidth(lw)
    if dash:
        c.setDash(*dash)
    for sl in slabs:
        if isinstance(sl, dict):
            x0, y0, x1, y1 = sl["x0"], sl["y0"], sl["x1"], sl["y1"]
            c.rect(view.X(x0), view.Y(y0), (x1 - x0) * view.s, (y1 - y0) * view.s, stroke=1, fill=0)
            continue
        pts = list(sl)
        if not pts:
            continue
        p = c.beginPath()
        p.moveTo(view.X(pts[0][0]), view.Y(pts[0][1]))
        for x, y in pts[1:]:
            p.lineTo(view.X(x), view.Y(y))
        p.close()
        c.drawPath(p, stroke=1, fill=0)
    c.restoreState()


# ---------------------------------------------------------------------------
# axes + dimension chains
# ---------------------------------------------------------------------------
def draw_axes(view, xs, xlb, ys, ylb, xlim=None, ylim=None, bubble=6.0, show_x=True, show_y=True,
              font=SONG, lw=0.25, gap=15.0, stagger=12.5):
    """dash-dot axis grid + circular bubbles; dense axes are staggered in two rows."""
    xlim = xlim or (xs[0], xs[-1])
    ylim = ylim or (ys[0], ys[-1])
    c = view.c
    dxs = [(xs[i + 1] - xs[i]) * view.s for i in range(len(xs) - 1)]
    stag_x = bool(dxs) and min(dxs) < 2 * bubble + 1.6
    dys = [(ys[i + 1] - ys[i]) * view.s for i in range(len(ys) - 1)]
    stag_y = bool(dys) and min(dys) < 2 * bubble + 1.6
    c.saveState()
    c.setStrokeGray(0.45)
    c.setLineWidth(lw)
    c.setDash([6, 2, 1, 2], 0)
    for x in xs:
        c.line(view.X(x), view.Y(ylim[0]) - gap + bubble, view.X(x), view.Y(ylim[1]) + gap - bubble)
    for y in ys:
        c.line(view.X(xlim[0]) - gap + bubble, view.Y(y), view.X(xlim[1]) + gap - bubble, view.Y(y))
    c.setDash()
    c.setFillGray(0)
    c.setStrokeGray(0)

    def _fit_fs(lb):
        fs = 5.6
        while fs > 3.6 and c.stringWidth(lb, font, fs) > 2 * bubble - 1.4:
            fs -= 0.3
        return fs

    def _bubble(bx, by, lb, ext_from=None):
        c.setFillGray(1.0)
        c.circle(bx, by, bubble, stroke=0, fill=1)
        c.setStrokeGray(0)
        c.setLineWidth(0.45)
        c.circle(bx, by, bubble, stroke=1, fill=0)
        if ext_from is not None:
            c.setLineWidth(lw)
            c.setStrokeGray(0.45)
            c.line(ext_from[0], ext_from[1], bx, by + (bubble if by < ext_from[1] else -bubble))
        c.setFillGray(0)
        fs = _fit_fs(lb)
        c.setFont(font, fs)
        c.drawCentredString(bx, by - fs * 0.36, lb)

    if show_x:
        yb0 = view.Y(ylim[0]) - gap
        yt0 = view.Y(ylim[1]) + gap
        for i, (x, lb) in enumerate(zip(xs, xlb)):
            off = stagger if (stag_x and i % 2 == 1) else 0.0
            _bubble(view.X(x), yb0 - off, lb, ext_from=(view.X(x), view.Y(ylim[0]) - 1.5) if off else None)
            _bubble(view.X(x), yt0 + off, lb, ext_from=(view.X(x), view.Y(ylim[1]) + 1.5) if off else None)
    if show_y:
        xl0 = view.X(xlim[0]) - gap
        xr0 = view.X(xlim[1]) + gap
        for i, (y, lb) in enumerate(zip(ys, ylb)):
            off = stagger if (stag_y and i % 2 == 1) else 0.0
            _bubble(xl0 - off, view.Y(y), lb, ext_from=(view.X(xlim[0]) - 1.5, view.Y(y)) if off else None)
            _bubble(xr0 + off, view.Y(y), lb, ext_from=(view.X(xlim[1]) + 1.5, view.Y(y)) if off else None)
    c.restoreState()


def dim_line(c, p1, p2, label, fs=5.0, tick=2.0, off_txt=1.8, vertical=False):
    c.saveState()
    c.setStrokeGray(0)
    c.setFillGray(0)
    c.setLineWidth(0.35)
    c.line(p1[0], p1[1], p2[0], p2[1])
    for p in (p1, p2):
        c.line(p[0] - tick * 0.7, p[1] - tick * 0.7, p[0] + tick * 0.7, p[1] + tick * 0.7)
    c.setFont(SONG, fs)
    if not vertical:
        c.drawCentredString((p1[0] + p2[0]) / 2.0, p1[1] + off_txt, label)
    else:
        c.saveState()
        c.translate(p1[0] - off_txt, (p1[1] + p2[1]) / 2.0)
        c.rotate(90)
        c.drawCentredString(0, 0, label)
        c.restoreState()
    c.restoreState()


def dim_h(c, x1, x2, y, label, font=SONG, size=6.2, tick=2.0, rot_small=True):
    c.saveState()
    c.setStrokeGray(0)
    c.setFillGray(0)
    c.setLineWidth(0.35)
    c.line(x1, y, x2, y)
    c.line(x1, y - tick, x1, y + tick)
    c.line(x2, y - tick, x2, y + tick)
    c.setFont(font, size)
    sw = c.stringWidth(label, font, size)
    if rot_small and (x2 - x1) < sw + 4.0:
        c.saveState()
        c.translate((x1 + x2) / 2.0, y + 2.0)
        c.rotate(90)
        c.drawCentredString(0, 0, label)
        c.restoreState()
    else:
        c.drawCentredString((x1 + x2) / 2.0, y + 1.4, label)
    c.restoreState()


def dim_v(c, x, y1, y2, label, font=SONG, size=6.2, tick=2.0, rot_small=True):
    c.saveState()
    c.setStrokeGray(0)
    c.setFillGray(0)
    c.setLineWidth(0.35)
    c.line(x, y1, x, y2)
    c.line(x - tick, y1, x + tick, y1)
    c.line(x - tick, y2, x + tick, y2)
    c.setFont(font, size)
    sw = c.stringWidth(label, font, size)
    if rot_small and (y2 - y1) < sw + 4.0:
        c.drawRightString(x - 2.4, (y1 + y2) / 2.0 - size * 0.36, label)
    else:
        c.saveState()
        c.translate(x - 1.6, (y1 + y2) / 2.0)
        c.rotate(90)
        c.drawCentredString(0, 0, label)
        c.restoreState()
    c.restoreState()


def axis_grid(c, v, xs, ys, xlb, ylb, x_off=(28, 50, 72), y_off=(28, 50, 72), bubble_off=98,
              bottom=True, top=False, left=True, right=False, outline_x=None, outline_y=None,
              total_x=None, total_y=None, r=6.8, fs=4.6, bfs=5.8, grid_gray=0.55, ext=True,
              y_ref=None, x_ref=None, top_off=None, right_off=None):
    """dash-dot axis lines, bubbles and up to 3-level dimension chains (mm)."""
    c.saveState()
    x0, x1 = xs[0], xs[-1]
    y0, y1 = ys[0], ys[-1]
    by = v.Y(y_ref if y_ref is not None else y0)
    bx = v.X(x_ref if x_ref is not None else x0)
    tb = bubble_off if top_off is None else top_off
    rb = bubble_off if right_off is None else right_off
    c.setStrokeGray(grid_gray)
    c.setLineWidth(0.28)
    c.setDash([7, 2, 1, 2], 0)
    yb = by - (bubble_off + r + 2 if bottom else 8)
    yt = v.Y(y1) + (tb + r + 2 if top else 8)
    for x in xs:
        c.line(v.X(x), yb, v.X(x), yt)
    xl = bx - (bubble_off + r + 2 if left else 8)
    xr = v.X(x1) + (rb + r + 2 if right else 8)
    for y in ys:
        c.line(xl, v.Y(y), xr, v.Y(y))
    c.setDash()
    c.restoreState()
    c.saveState()
    c.setFillGray(1)
    c.setStrokeGray(0)
    c.setLineWidth(0.45)
    if bottom:
        for x, lb in zip(xs, xlb):
            c.circle(v.X(x), by - bubble_off, r, stroke=1, fill=1)
            c.setFillGray(0)
            c.setFont(SONG, bfs)
            c.drawCentredString(v.X(x), by - bubble_off - 2.1, lb)
            c.setFillGray(1)
    if top:
        for x, lb in zip(xs, xlb):
            c.circle(v.X(x), v.Y(y1) + tb, r, stroke=1, fill=1)
            c.setFillGray(0)
            c.setFont(SONG, bfs)
            c.drawCentredString(v.X(x), v.Y(y1) + tb - 2.1, lb)
            c.setFillGray(1)
    if left:
        for y, lb in zip(ys, ylb):
            c.circle(bx - bubble_off, v.Y(y), r, stroke=1, fill=1)
            c.setFillGray(0)
            c.setFont(SONG, bfs)
            c.drawCentredString(bx - bubble_off, v.Y(y) - 2.1, lb)
            c.setFillGray(1)
    if right:
        for y, lb in zip(ys, ylb):
            c.circle(v.X(x1) + rb, v.Y(y), r, stroke=1, fill=1)
            c.setFillGray(0)
            c.setFont(SONG, bfs)
            c.drawCentredString(v.X(x1) + rb, v.Y(y) - 2.1, lb)
            c.setFillGray(1)
    c.restoreState()
    if bottom:
        ya = by - x_off[0]
        for i in range(len(xs) - 1):
            dim_line(c, (v.X(xs[i]), ya), (v.X(xs[i + 1]), ya), "%d" % round((xs[i + 1] - xs[i]) * 1000), fs=fs)
        if ext:
            c.saveState()
            c.setStrokeGray(0.2)
            c.setLineWidth(0.25)
            for x in xs:
                c.line(v.X(x), by - 2, v.X(x), ya - 3)
            c.restoreState()
        if outline_x:
            yb2 = by - x_off[1]
            for (xa, xb, lb) in outline_x:
                dim_line(c, (v.X(xa), yb2), (v.X(xb), yb2), lb, fs=fs + 0.4)
            c.saveState()
            c.setStrokeGray(0.2)
            c.setLineWidth(0.25)
            for (xa, xb, lb) in outline_x:
                c.line(v.X(xa), by - 4, v.X(xa), yb2 - 3)
                c.line(v.X(xb), by - 4, v.X(xb), yb2 - 3)
            c.restoreState()
        if total_x:
            yc = by - x_off[2]
            dim_line(c, (v.X(total_x[0]), yc), (v.X(total_x[1]), yc), total_x[2], fs=fs + 1.2)
            c.saveState()
            c.setStrokeGray(0.2)
            c.setLineWidth(0.25)
            c.line(v.X(total_x[0]), by - 4, v.X(total_x[0]), yc - 3)
            c.line(v.X(total_x[1]), by - 4, v.X(total_x[1]), yc - 3)
            c.restoreState()
    if left:
        xa = bx - y_off[0]
        for i in range(len(ys) - 1):
            dim_line(c, (xa, v.Y(ys[i])), (xa, v.Y(ys[i + 1])), "%d" % round((ys[i + 1] - ys[i]) * 1000),
                     fs=fs, vertical=True)
        if ext:
            c.saveState()
            c.setStrokeGray(0.2)
            c.setLineWidth(0.25)
            for y in ys:
                c.line(bx - 2, v.Y(y), xa - 3, v.Y(y))
            c.restoreState()
        if outline_y:
            xb2 = bx - y_off[1]
            for (ya_, yb_, lb) in outline_y:
                dim_line(c, (xb2, v.Y(ya_)), (xb2, v.Y(yb_)), lb, fs=fs + 0.4, vertical=True)
            c.saveState()
            c.setStrokeGray(0.2)
            c.setLineWidth(0.25)
            for (ya_, yb_, lb) in outline_y:
                c.line(bx - 4, v.Y(ya_), xb2 - 3, v.Y(ya_))
                c.line(bx - 4, v.Y(yb_), xb2 - 3, v.Y(yb_))
            c.restoreState()
        if total_y:
            xc = bx - y_off[2]
            dim_line(c, (xc, v.Y(total_y[0])), (xc, v.Y(total_y[1])), total_y[2], fs=fs + 1.2, vertical=True)
            c.saveState()
            c.setStrokeGray(0.2)
            c.setLineWidth(0.25)
            c.line(bx - 4, v.Y(total_y[0]), xc - 3, v.Y(total_y[0]))
            c.line(bx - 4, v.Y(total_y[1]), xc - 3, v.Y(total_y[1]))
            c.restoreState()


# ---------------------------------------------------------------------------
# callouts, hatching, tables, text
# ---------------------------------------------------------------------------
def arrow(c, x1, y1, x2, y2, lw=0.35, gray=0.15, hl=2.6, hw=1.15):
    """leader line from (x1,y1) to arrow tip (x2,y2) with a small filled arrowhead at the tip."""
    c.saveState()
    c.setStrokeGray(gray)
    c.setFillGray(gray)
    c.setLineWidth(lw)
    dx, dy = x2 - x1, y2 - y1
    d = math.hypot(dx, dy) or 1.0
    ux, uy = dx / d, dy / d
    bx, by = x2 - ux * hl, y2 - uy * hl
    c.line(x1, y1, bx, by)
    p = c.beginPath()
    p.moveTo(x2, y2)
    p.lineTo(bx - uy * hw, by + ux * hw)
    p.lineTo(bx + uy * hw, by - ux * hw)
    p.close()
    c.drawPath(p, stroke=0, fill=1)
    c.restoreState()


def txt(c, x, y, s, font=SONG, size=7, gray=0.0, align="l", rot=0):
    c.saveState()
    c.setFillGray(gray)
    c.setFont(font, size)
    if rot:
        c.translate(x, y)
        c.rotate(rot)
        x, y = 0, 0
    if align == "c":
        c.drawCentredString(x, y, s)
    elif align == "r":
        c.drawRightString(x, y, s)
    else:
        c.drawString(x, y, s)
    c.restoreState()


def wrap_text(c, x, y, width, lines, font=FANG, fs=6.2, lh=8.0, color=0.0):
    """draw wrapped kinsoku-aware text lines; returns final baseline y."""
    c.saveState()
    c.setFillGray(color)
    c.setFont(font, fs)
    yy = y
    for ln in lines:
        if not ln:
            yy -= lh * 0.6
            continue
        for seg in _wrap_one(c, ln, font, fs, width):
            c.drawString(x, yy, seg)
            yy -= lh
    c.restoreState()
    return yy


def _wrap_one(c, ln, font, fs, width):
    out, cur = [], ""
    for ch in ln:
        if c.stringWidth(cur + ch, font, fs) > width and cur:
            out.append(cur)
            cur = ch
        else:
            cur += ch
    if cur:
        out.append(cur)
    bad_s = set(u"，。；：、？！）】》」』”’…")
    bad_e = set(u"（【《「『“‘")
    i = 1
    while i < len(out):
        while out[i] and out[i][0] in bad_s:
            out[i - 1] += out[i][0]
            out[i] = out[i][1:]
        if out[i] == "":
            out.pop(i)
            continue
        while out[i - 1] and out[i - 1][-1] in bad_e:
            out[i] = out[i - 1][-1] + out[i]
            out[i - 1] = out[i - 1][:-1]
        i += 1
    return [x for x in out if x]


def bubble_note(c, x, y, label, r=6.0, fs=5.6, font=HEI, lx=0.0, ly=0.0, line=True):
    """circle index bubble with optional leader line to (lx, ly)."""
    c.saveState()
    c.setFillGray(1)
    c.setStrokeGray(0)
    c.setLineWidth(0.5)
    if line and (lx or ly):
        c.line(x, y, lx, ly)
    c.circle(x, y, r, stroke=1, fill=1)
    c.setFillGray(0)
    c.setFont(font, fs)
    c.drawCentredString(x, y - fs * 0.33, label)
    c.restoreState()


class LabelPlacer:
    """collision-aware callout placer: text outside geometry + arrow to the anchor point.

    All rects are canvas points ``(x0, y0, x1, y1)``.  Register keep-out rects for walls,
    beams, room names and existing labels; ``place()`` tries candidate positions
    (up/right/down/left at increasing offsets), picks the first one inside ``bounds`` and
    free of collisions, draws the text lines plus an arrow from the text edge to the anchor,
    then registers the new label rect.  Never paints white patches over geometry.
    """

    def __init__(self, bounds=None, pad=1.5):
        self.bounds = bounds
        self.pad = pad
        self.rects = []

    def add_rect(self, x0, y0, x1, y1):
        self.rects.append((min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)))

    def add_walls(self, view, walls, pad=0.05):
        for (xa, ya, xb, yb, _t) in wall_rects(walls):
            self.add_rect(view.X(xa - pad), view.Y(ya - pad), view.X(xb + pad), view.Y(yb + pad))

    def add_beams(self, view, beams, pad=0.04):
        g = pad * view.s
        for b in beams:
            x1, y1, x2, y2 = view.X(b["x1"]), view.Y(b["y1"]), view.X(b["x2"]), view.Y(b["y2"])
            self.add_rect(min(x1, x2) - g, min(y1, y2) - g, max(x1, x2) + g, max(y1, y2) + g)

    def _hit(self, r):
        x0, y0, x1, y1 = r
        p = self.pad
        if self.bounds:
            bx0, by0, bx1, by1 = self.bounds
            if x0 < bx0 + p or y0 < by0 + p or x1 > bx1 - p or y1 > by1 - p:
                return True
        for (ax0, ay0, ax1, ay1) in self.rects:
            if x0 < ax1 + p and x1 > ax0 - p and y0 < ay1 + p and y1 > ay0 - p:
                return True
        return False

    def place(self, c, ax, ay, lines, fs=5.4, font=None, prefer=("up", "right", "down", "left"),
              offsets=(10.0, 18.0, 28.0, 40.0, 54.0), lead=1.28, arrow_len=True, arrow_gray=0.15,
              align="center"):
        """place text near anchor (ax, ay) and point an arrow at it; returns placement dict or None."""
        font = font or SONG
        if isinstance(lines, str):
            lines = [lines]
        tw = max([c.stringWidth(s, font, fs) for s in lines] + [1.0])
        th = len(lines) * fs * lead
        for d in prefer:
            for off in offsets:
                if d == "up":
                    r = (ax - tw / 2.0, ay + off, ax + tw / 2.0, ay + off + th)
                elif d == "down":
                    r = (ax - tw / 2.0, ay - off - th, ax + tw / 2.0, ay - off)
                elif d == "right":
                    r = (ax + off, ay - th / 2.0, ax + off + tw, ay + th / 2.0)
                else:
                    r = (ax - off - tw, ay - th / 2.0, ax - off, ay + th / 2.0)
                if self._hit(r):
                    continue
                x0, y0, x1, y1 = r
                c.saveState()
                c.setFillGray(0)
                c.setFont(font, fs)
                base = y1 - fs * 0.92
                for k, s in enumerate(lines):
                    yy = base - k * fs * lead
                    if align == "center":
                        c.drawCentredString((x0 + x1) / 2.0, yy, s)
                    elif align == "right":
                        c.drawRightString(x1, yy, s)
                    else:
                        c.drawString(x0, yy, s)
                c.restoreState()
                if arrow_len:
                    if d == "up":
                        sx, sy = ax, y0 - 0.8
                    elif d == "down":
                        sx, sy = ax, y1 + 0.8
                    elif d == "right":
                        sx, sy = x0 - 0.8, ay
                    else:
                        sx, sy = x1 + 0.8, ay
                    arrow(c, sx, sy, ax, ay, lw=0.32, gray=arrow_gray, hl=2.3, hw=0.95)
                self.add_rect(*r)
                return {"rect": r, "dir": d, "offset": off}
        return None


def hatch_rect(c, x, y, w, h, spacing=5.0, angle=45.0, gray=0.55, lw=0.3):
    c.saveState()
    c.setStrokeGray(gray)
    c.setLineWidth(lw)
    p = c.beginPath()
    p.rect(x, y, w, h)
    c.clipPath(p, stroke=0, fill=0)
    a = math.radians(angle)
    dx, dy = math.cos(a), math.sin(a)
    L = w + h + 20
    n = int(L / spacing) + 2
    cx, cy = x + w / 2.0, y + h / 2.0
    for i in range(-n, n + 1):
        ox = cx + i * spacing * dy
        oy = cy - i * spacing * dx
        c.line(ox - dx * L / 2, oy - dy * L / 2, ox + dx * L / 2, oy + dy * L / 2)
    c.restoreState()


def canvas_table(c, x, y, rows, col_w, row_h=13, fs=7.0, header_rows=1, font=SONG, header_font=HEI,
                 aligns=None, wrap=False, lh=None, max_width=None):
    """draw a bordered table with top-left at (x, y); returns bottom y.
    Cells containing ² ³ fall back to SONG when the font lacks those glyphs (SimHei).
    When ``max_width`` is given, the column widths are scaled down proportionally to fit it."""
    c.saveState()
    c.setStrokeGray(0.1)
    c.setLineWidth(0.4)
    col_w = list(col_w)
    if max_width and sum(col_w) > max_width:
        k = float(max_width) / sum(col_w)
        col_w = [w * k for w in col_w]
    tw = sum(col_w)
    lh = lh or (fs * 1.32)
    bad_s = set(u"，。；：、？！）】》」』”’…")
    bad_e = set(u"（【《「『“‘")

    def _wrap_cell(txt, fn, maxw):
        out, cur = [], ""
        for ch in txt:
            if c.stringWidth(cur + ch, fn, fs) > maxw and cur:
                out.append(cur)
                cur = ch
            else:
                cur += ch
        if cur:
            out.append(cur)
        i = 1
        while i < len(out):
            while out[i] and out[i][0] in bad_s:
                out[i - 1] += out[i][0]
                out[i] = out[i][1:]
            if out[i] == "":
                out.pop(i)
                continue
            while out[i - 1] and out[i - 1][-1] in bad_e:
                out[i] = out[i - 1][-1] + out[i]
                out[i - 1] = out[i - 1][:-1]
            i += 1
        return out or [""]

    yy = y
    for ri, r in enumerate(rows):
        fn = header_font if ri < header_rows else font
        c.setFont(fn, fs)
        cells, maxn = [], 1
        for ci, cell in enumerate(r):
            fcell = fn
            if any(ch in str(cell) for ch in "²³") and fcell == HEI:
                fcell = SONG
            ln = _wrap_cell(str(cell), fcell, col_w[ci] - 4.0) if (wrap and ci < len(col_w)) else [str(cell)]
            cells.append((ln, fcell))
            maxn = max(maxn, len(ln))
        rh = max(row_h, maxn * lh + 4.0) if wrap else row_h
        yy -= rh
        if ri < header_rows:
            c.setFillGray(0.88)
            c.rect(x, yy, tw, rh, stroke=0, fill=1)
        xx = x
        for ci, cell in enumerate(r):
            if ci < len(col_w):
                c.setStrokeGray(0.1)
                c.rect(xx, yy, col_w[ci], rh, stroke=1, fill=0)
            al = "c" if (aligns is None or ci >= len(aligns)) else aligns[ci]
            c.setFillGray(0)
            ln, fcell = cells[ci]
            c.setFont(fcell, fs)
            total = len(ln) * lh
            base0 = yy + rh / 2.0 + total / 2.0 - lh * 0.80
            for k, s in enumerate(ln):
                if al == "c":
                    c.drawCentredString(xx + col_w[ci] / 2.0, base0 - k * lh, s)
                else:
                    c.drawString(xx + 2.5, base0 - k * lh, s)
            if ci < len(col_w):
                xx += col_w[ci]
    c.restoreState()
    return yy


# ---------------------------------------------------------------------------
# sheet frame + title block
# ---------------------------------------------------------------------------
def frame_sheet(c, pw, ph, sheet_no, title, scale="1:100", sub="上部结构", proj="",
                date="2026.12", sheet_size="A2", signer="", org="", notes=None, footer=None):
    """standard drawing frame + 190x44mm title block at bottom-right (A2 landscape by default).

    Title block rows: 工程名称 / 图名 / 设计·校对·审核·专业负责人·日期 / 图号·比例·图幅.
    """
    ml, mr, mt, mb = 25 * mm, 10 * mm, 10 * mm, 10 * mm
    c.saveState()
    c.setStrokeGray(0)
    c.setFillGray(0)
    c.setLineWidth(1.6)
    c.rect(ml, mb, pw - ml - mr, ph - mt - mb, stroke=1, fill=0)
    c.setLineWidth(0.45)
    c.rect(ml + 4, mb + 4, pw - ml - mr - 8, ph - mt - mb - 8, stroke=1, fill=0)
    tw, th = 190 * mm, 44 * mm
    tx, ty = pw - mr - 4 - tw, mb + 4
    r1, r2, r3, r4 = 8 * mm, 17 * mm, 9 * mm, 10 * mm
    c.setLineWidth(1.0)
    c.rect(tx, ty, tw, th, stroke=1, fill=0)
    c.setLineWidth(0.4)
    y1 = ty + th - r1
    y2 = y1 - r2
    y3 = y2 - r3
    for yy in (y1, y2, y3):
        c.line(tx, yy, tx + tw, yy)
    labw = 20 * mm
    c.line(tx + labw, y1, tx + labw, ty + th)
    c.setFont(SONG, 6.2)
    c.drawCentredString(tx + labw / 2.0, y1 + r1 / 2.0 - 2.2, "工程名称")
    c.setFont(HEI, 9.2)
    c.drawString(tx + labw + 5, y1 + r1 / 2.0 - 3.0, proj)
    c.line(tx + labw, y2, tx + labw, y1)
    c.setFont(SONG, 6.2)
    c.drawCentredString(tx + labw / 2.0, y2 + r2 / 2.0 - 2.2, "图    名")
    c.setFont(HEI, 13.5)
    c.drawCentredString(tx + labw + (tw - labw) / 2.0, y2 + r2 / 2.0 - 5.0, title)
    # row3: signatures
    cells3 = [("设  计", 11), (signer, 22), ("校  对", 11), (signer, 22), ("审  核", 11), (signer, 22),
              ("专业负责人", 17), (signer, 22), ("日  期", 11), (date, 41)]
    xx = tx
    for i, (lab, wmm) in enumerate(cells3):
        w = wmm * mm
        if i > 0:
            c.line(xx, y2, xx, y3)
        if i in (1, 3, 5, 7):
            c.setFont(SONG, 7.2)
            c.drawCentredString(xx + w / 2.0, y3 + r3 / 2.0 - 2.6, lab)
        else:
            c.setFont(SONG, 6.0)
            if lab:
                c.drawCentredString(xx + w / 2.0, y3 + r3 / 2.0 - 2.2, lab)
        xx += w
    cells4 = [("图  号", 12), (sheet_no, 48), ("比  例", 12), (scale, 34), ("图  幅", 12), (sheet_size, 72)]
    xx = tx
    for i, (lab, wmm) in enumerate(cells4):
        w = wmm * mm
        if i > 0:
            c.line(xx, y3, xx, ty)
        c.setFont(SONG, 6.0 if i % 2 == 0 else 7.6)
        c.drawCentredString(xx + w / 2.0, ty + r4 / 2.0 - 2.6, lab)
        xx += w
    c.setFont(SONG, 7.2)
    c.drawString(tx, ty + th + 4, "子项名称：%s          会签栏：建筑    结构    给排水    暖通    电气" % sub)
    if org:
        c.setFont(SONG, 7.4)
        c.drawString(ml + 10, mb + 13, org)
    if footer:
        c.setFont(SONG, 7.4)
        c.drawString(ml + 10, mb + 23, footer)
    if notes:
        c.setFont(FANG, 7.0)
        yy = ty + th + 16
        for i, ln in enumerate(notes):
            c.drawString(tx - 2 * mm, yy + i * 9.2, ln)
    c.restoreState()


def north(c, x, y, r=15.0):
    c.saveState()
    c.setStrokeGray(0)
    c.setFillGray(0)
    c.setLineWidth(0.6)
    c.circle(x, y, r, stroke=1, fill=0)
    p = c.beginPath()
    p.moveTo(x, y + r * 0.92)
    p.lineTo(x - r * 0.36, y - r * 0.62)
    p.lineTo(x, y - r * 0.22)
    p.lineTo(x + r * 0.36, y - r * 0.62)
    p.close()
    c.drawPath(p, stroke=1, fill=1)
    c.setFont(HEI, 7.5)
    c.drawCentredString(x, y + r + 3.5, "N")
    c.restoreState()


def scalebar(c, x, y, s, meters=10, segs=5, label=None):
    """graphic scale bar; s = canvas points per metre."""
    c.saveState()
    c.setStrokeGray(0)
    c.setFillGray(0)
    c.setLineWidth(0.5)
    step = meters / float(segs)
    for i in range(segs):
        xx = x + i * step * s
        c.rect(xx, y, step * s, 3.2, stroke=1, fill=1 if i % 2 == 0 else 0)
    c.setFont(SONG, 5.2)
    for i in range(segs + 1):
        c.drawCentredString(x + i * step * s, y - 7, "%g" % (i * step))
    c.drawString(x + meters * s + 4, y - 1, "m" if not label else label)
    c.restoreState()


def legend_frame(c, x, y, w, h, title):
    c.saveState()
    c.setStrokeGray(0)
    c.setFillGray(0)
    c.setLineWidth(0.6)
    c.rect(x, y, w, h, stroke=1, fill=0)
    c.setFont(HEI, 7.0)
    c.drawString(x + 4, y + h - 10, title)
    c.restoreState()


def isometric(pts3d, az=35.0, el=25.0):
    """orthographic projection of 3D points (x,y,z) -> 2D (u,v)."""
    a, e = math.radians(az), math.radians(el)
    ca, sa, ce, se = math.cos(a), math.sin(a), math.cos(e), math.sin(e)
    out = []
    for x, y, z in pts3d:
        u = x * ca - y * sa
        v = -(x * sa + y * ca) * se + z * ce
        out.append((u, v))
    return out
