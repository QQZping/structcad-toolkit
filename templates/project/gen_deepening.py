# -*- coding: utf-8 -*-
"""Template: build the prefabricated-component deepening drawing (05-style A2 sheet).

Shows the standard structure: plan with component panels + collision-aware joint callouts,
component schedule, joint table, legend.  Replace data/deepening.json with the project's own.
"""
import json
import os

from reportlab.lib.pagesizes import A2, landscape
from reportlab.pdfgen import canvas

from structcad import drawing as dr
from structcad import report
from gen_sheet import _legend_rows

HERE = os.path.dirname(os.path.abspath(__file__))


def build(out_pdf, project_dir=HERE):
    cfg = json.load(open(os.path.join(project_dir, "project.json"), encoding="utf-8"))
    st = json.load(open(os.path.join(project_dir, "data", "structure.json"), encoding="utf-8"))
    dp = json.load(open(os.path.join(project_dir, "data", "deepening.json"), encoding="utf-8"))
    pw, ph = landscape(A2)
    c = canvas.Canvas(out_pdf, pagesize=(pw, ph))
    c.setTitle("5F 预制构件布置图")
    dr.frame_sheet(c, pw, ph, sheet_no="结施-08", title="5F 预制构件布置图", scale="1:120", sub="上部结构",
                   proj=cfg["name"], date=cfg["date"], sheet_size="A2", signer=cfg["signer"],
                   org=cfg["org"], footer=cfg["sheet"].get("footer", ""))

    ax = cfg["axes"]
    xs, xlb, ys, ylb = ax["xs"], ax["xlb"], ax["ys"], ax["ylb"]
    v = dr.View(c, -0.5, 1.0, 12.4, 11.2, (230, 330, 1080, 960))
    dr.axis_grid(c, v, xs, ys, xlb, ylb, x_off=(26, 46, 66), y_off=(26, 46, 66), bubble_off=88,
                 bottom=True, left=True, fs=5.0,
                 total_x=(xs[0], xs[-1], "%d" % round((xs[-1] - xs[0]) * 1000)),
                 total_y=(ys[0], ys[-1], "%d" % round((ys[-1] - ys[0]) * 1000)))
    dr.draw_slabs(v, st["slabs"], lw=0.5, g=0.6, dash=(4, 2))
    dr.draw_beams(v, st["beams"], lw=0.6, g=0.25)
    dr.draw_walls(v, st["walls"], fill=0.42, lw=0.35)

    placer = dr.LabelPlacer(bounds=dr.inner_frame_rect(pw, ph), pad=2.0)
    placer.add_walls(v, st["walls"])
    placer.add_beams(v, st["beams"])

    # component panels (light fill + outline) with centred id labels
    for p in dp["panels"]:
        x0, y0 = v.X(p["x0"]), v.Y(p["y0"])
        w, h = (p["x1"] - p["x0"]) * v.s, (p["y1"] - p["y0"]) * v.s
        c.saveState()
        c.setFillGray(0.86)
        c.setStrokeGray(0.15)
        c.setLineWidth(0.5)
        c.rect(x0, y0, w, h, stroke=1, fill=1)
        c.setFillGray(0)
        c.setFont(report.SONG, 6.0)
        c.drawCentredString(x0 + w / 2.0, y0 + h / 2.0 - 2.2, p["id"])
        c.restoreState()
        placer.add_rect(x0, y0, x0 + w, y0 + h)

    # joint callouts (text outside geometry + arrow)
    joints = [
        ("J1 后浇带", v.X(5.6), v.Y(4.65)),
        ("J2 水平接缝", v.X(4.1) + 0.1 * v.s + 0.6, v.Y(3.0)),
        ("J3 楼梯支座", v.X(10.5), v.Y(7.4) + 0.1 * v.s + 0.6),
    ]
    for label, ax_, ay_ in joints:
        placer.place(c, ax_, ay_, [label], fs=5.4, prefer=("up", "right", "down", "left"))

    # right panel: component schedule + joint table + legend
    rx = 1150
    dr.txt(c, rx, 1120, "预制构件表", font=report.HEI, size=8.6)
    dr.canvas_table(c, rx, 1100, dp["components"], [48, 112, 118, 36, 62, 74], row_h=16, fs=6.2, wrap=True)
    dr.txt(c, rx, 990, "节点构造表", font=report.HEI, size=8.6)
    dr.canvas_table(c, rx, 970, dp["joints"], [48, 125, 277], row_h=16, fs=6.4, wrap=True)

    dr.legend_frame(c, rx, 720, 460, 170, "图例")
    _legend_rows(c, rx, 852, [
        ("wall", "剪力墙"),
        ("panel", "预制叠合板 / 预制构件"),
        ("slab", "现浇板边界"),
        ("axis", "轴线编号"),
        ("arrow", "节点文字 + 箭头引注"),
    ], fs=6.6, step=27.0)

    dr.north(c, 1578, 1126, r=12)
    dr.scalebar(c, rx, 665, v.s, meters=5, segs=5)
    dr.wrap_text(c, rx, 615, 440, [
        "注：1. 图中尺寸以 mm 计，标高以 m 计；",
        "2. 预制构件编号、规格与数量见预制构件表；",
        "3. 节点构造做法见节点构造表，未注明按专项深化图执行。",
    ], font=report.SONG, fs=6.6, lh=11.5)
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
    print("written", build(os.path.join(out, "05_深化设计图_模板图.pdf")))
