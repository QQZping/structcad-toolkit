# -*- coding: utf-8 -*-
"""Template: build an A2 structural drawing sheet with frame, title block, axis grid,
walls/beams/slabs, arrow callouts, a column table and a legend.

Replace the synthetic data in data/structure.json with your extracted plan data.
"""
import json
import os

from reportlab.lib.pagesizes import A2, landscape
from reportlab.pdfgen import canvas

from structcad import drawing as dr
from structcad import report

HERE = os.path.dirname(os.path.abspath(__file__))


def build(out_pdf, project_dir=HERE):
    cfg = json.load(open(os.path.join(project_dir, "project.json"), encoding="utf-8"))
    st = json.load(open(os.path.join(project_dir, "data", "structure.json"), encoding="utf-8"))
    pw, ph = landscape(A2)  # 1683.8 x 1190.6 pt
    c = canvas.Canvas(out_pdf, pagesize=(pw, ph))
    c.setTitle(cfg["sheet"]["title"])
    dr.frame_sheet(c, pw, ph, sheet_no=cfg["sheet"]["sheet_no"], title=cfg["sheet"]["title"],
                   scale=cfg["sheet"]["scale"], sub="上部结构", proj=cfg["name"], date=cfg["date"],
                   sheet_size=cfg["sheet"]["sheet_size"], signer=cfg["signer"], org=cfg["org"],
                   footer=cfg["sheet"].get("footer", ""))

    ax = cfg["axes"]
    xs, xlb, ys, ylb = ax["xs"], ax["xlb"], ax["ys"], ax["ylb"]
    # plan box inside inner frame, leaving room for bubbles + 3-level dimension chains
    v = dr.View(c, xs[0] - 4.0, ys[0] - 3.5, xs[-1] + 4.0, ys[-1] + 3.5, (215, 310, 1080, 960))

    dr.axis_grid(c, v, xs, ys, xlb, ylb, x_off=(26, 46, 66), y_off=(26, 46, 66), bubble_off=88,
                 bottom=True, left=True,
                 total_x=(xs[0], xs[-1], "%d" % round((xs[-1] - xs[0]) * 1000)),
                 total_y=(ys[0], ys[-1], "%d" % round((ys[-1] - ys[0]) * 1000)))

    dr.draw_slabs(v, st["slabs"], lw=0.5, g=0.55, dash=(4, 2))
    dr.draw_beams(v, st["beams"], lw=0.7, g=0.15)
    dr.draw_walls(v, st["walls"], fill=0.42, lw=0.35)

    # wall callouts: text placed outside the wall with an arrow to the wall surface (no white patches)
    for w in st["walls"]:
        L = abs(w["x2"] - w["x1"]) + abs(w["y2"] - w["y1"])
        if L < 3.0:
            continue
        mx, my = (w["x1"] + w["x2"]) / 2.0, (w["y1"] + w["y2"]) / 2.0
        px, py = v.X(mx), v.Y(my) + 16.0
        c.setFillGray(0)
        c.setFont(report.SONG, 5.4)
        c.drawCentredString(px, py, "Q1(2排)200")
        dr.arrow(c, px, py - 2.0, v.X(mx), v.Y(my) + w["t"] / 2.0 * v.s + 1.0, lw=0.32, gray=0.15, hl=2.3, hw=0.95)

    # right-hand panel: member table + legend + north + scale bar
    dr.canvas_table(c, 1170, 1090, [
        ["构件", "编号", "截面", "备注"],
        ["剪力墙", "Q1", "200", "C30"],
        ["框架梁", "KL1", "300×600", "C30"],
        ["楼板", "LB1", "120", "C30"],
    ], [62, 52, 76, 52], row_h=16, fs=6.6)

    dr.legend_frame(c, 1170, 760, 242, 150, "图例")
    y = 880
    c.setFillGray(0.42)
    c.rect(1178, y - 4, 22, 8, stroke=0, fill=1)
    c.setFillGray(0)
    c.setFont(report.SONG, 6.2)
    c.drawString(1206, y - 2.5, "剪力墙（现浇/预制）")
    c.setLineWidth(0.7)
    c.line(1178, y - 20, 1200, y - 20)
    c.drawString(1206, y - 22.5, "框架梁 KL")
    c.saveState()
    c.setDash(4, 2)
    c.line(1178, y - 38, 1200, y - 38)
    c.restoreState()
    c.drawString(1206, y - 40.5, "楼板边界 LB")
    c.circle(1189, y - 55, 5.5, stroke=1, fill=0)
    c.drawString(1206, y - 57.5, "轴线编号")
    dr.arrow(c, 1178, y - 72, 1200, y - 72, lw=0.32, gray=0.15, hl=2.3, hw=0.95)
    c.drawString(1206, y - 74.5, "文字 + 箭头引注")

    dr.north(c, 1530, 1085, r=14)
    dr.scalebar(c, 1170, 710, v.s, meters=5, segs=5)
    c.showPage()
    c.save()
    return out_pdf


if __name__ == "__main__":
    import sys
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    out = os.path.join(HERE, "out")
    os.makedirs(out, exist_ok=True)
    print("written", build(os.path.join(out, "04_施工图_模板图.pdf")))
