# -*- coding: utf-8 -*-
"""Template: build A2 structural drawing sheets (04-style PDF, 2 pages) from project data.

Page 1: 结构设计总说明 + 主要指标表 + 材料表 + 图例
Page 2: 墙柱平法施工图（轴网/三级尺寸/墙梁板 + 碰撞避让引注 + 墙柱表 + 图例）

Quality standards applied automatically (see workflow/05_drawings.md):
  * standard frame/title block (``drawing.frame_sheet``), all objects inside the inner border;
  * axis grid with 3-level dimension chains and staggered bubbles;
  * wall rectangles with junction-aware end extension (no gaps / no stubs);
  * callouts placed by ``drawing.LabelPlacer`` (text outside geometry + arrow, no white patches);
  * tables via ``canvas_table`` (gray header, wrapped cells, ² ³ fallback font).

Replace the sample data/text with the project's own; keep the layout rules.
"""
import json
import os

from reportlab.lib.pagesizes import A2, landscape
from reportlab.pdfgen import canvas

from structcad import drawing as dr
from structcad import report

HERE = os.path.dirname(os.path.abspath(__file__))


def _legend_rows(c, x0, y_top, rows, fs=6.4, step=32.0):
    """aligned legend rows: symbol column x0+12..x0+38, text column x0+48."""
    y = y_top
    for kind, label in rows:
        c.saveState()
        c.setStrokeGray(0.1)
        c.setFillGray(0.1)
        if kind == "wall":
            c.setFillGray(0.42)
            c.rect(x0 + 12, y - 4.5, 26, 9, stroke=0, fill=1)
        elif kind == "panel":
            c.setFillGray(0.86)
            c.setStrokeGray(0.15)
            c.setLineWidth(0.5)
            c.rect(x0 + 12, y - 6, 26, 12, stroke=1, fill=1)
        elif kind == "beam":
            c.setLineWidth(0.8)
            c.line(x0 + 12, y, x0 + 38, y)
        elif kind == "slab":
            c.setDash(4, 2)
            c.setLineWidth(0.5)
            c.rect(x0 + 12, y - 5, 26, 10, stroke=1, fill=0)
        elif kind == "axis":
            c.circle(x0 + 25, y, 5.5, stroke=1, fill=0)
        elif kind == "arrow":
            c.restoreState()
            dr.arrow(c, x0 + 12, y, x0 + 38, y, lw=0.32, gray=0.15, hl=2.3, hw=0.95)
            c.saveState()
        c.setFillGray(0)
        c.setFont(report.SONG, fs)
        c.drawString(x0 + 48, y - 2.2, label)
        c.restoreState()
        y -= step
    return y


def _page_notes(c, pw, ph, cfg):
    """sheet 1: general notes + indicator table + material table + legend."""
    dr.frame_sheet(c, pw, ph, sheet_no="结施-00", title="结构设计总说明", scale="—", sub="上部结构",
                   proj=cfg["name"], date=cfg["date"], sheet_size="A2", signer=cfg["signer"],
                   org=cfg["org"], footer=cfg["sheet"].get("footer", ""))
    # ---- left column: notes ----
    x = 100
    c.setFillGray(0)
    dr.txt(c, x, 1120, "一、工程概况", font=report.HEI, size=9.5)
    dr.wrap_text(c, x, 1100, 600, [
        "本工程为示例住宅塔楼（模板演示），地上 33 层、地下 1 层，建筑高度 99.4m。",
        "结构体系为现浇剪力墙结构，5F 及以上采用 HPC 空腔叠合墙、叠合板及 UHPC 预制楼梯。",
        "抗震设防烈度 6 度（0.05g），设计地震分组第一组，场地类别Ⅱ类，Tg=0.35s。",
        "基本风压 0.35kN/m²，地面粗糙度 B 类，周期折减系数 0.90。",
    ], font=report.SONG, fs=7.2, lh=11.4)

    dr.txt(c, x, 1040, "二、设计依据", font=report.HEI, size=9.5)
    dr.wrap_text(c, x, 1020, 600, [
        "1.《建筑结构荷载规范》GB 50009-2012；",
        "2.《混凝土结构设计规范》GB 50010-2010（2015 年版）；",
        "3.《建筑抗震设计规范》GB 50011-2010（2016 年版）；",
        "4.《高层建筑混凝土结构技术规程》JGJ 3-2010；",
        "5. 国家建筑标准设计图集 22G101-1。",
    ], font=report.SONG, fs=7.2, lh=11.4)

    dr.txt(c, x, 935, "三、主要结构材料", font=report.HEI, size=9.5)
    dr.canvas_table(c, x, 915, [
        ["构件", "混凝土", "钢筋"],
        ["剪力墙 / 梁 / 板", "C30", "HRB400 / HPB300"],
        ["后浇带 / 灌芯", "C35（微膨胀）", "HRB400"],
        ["预制楼梯", "UHPC", "HRB400"],
    ], [180, 150, 210], row_h=18, fs=7.2)

    dr.txt(c, x, 826, "四、施工及构造要求", font=report.HEI, size=9.5)
    dr.wrap_text(c, x, 806, 600, [
        "1. 剪力墙、梁、板混凝土强度等级均为 C30，后浇带及灌芯采用 C35 微膨胀混凝土；",
        "2. 钢筋采用 HRB400（主筋）与 HPB300（箍筋、构造筋）；",
        "3. 现浇板厚 120mm，叠合板底板厚 60mm、后浇叠合层厚 70mm；",
        "4. 墙体转角、丁字接头处应按图集设置约束边缘构件；",
        "5. 未注明构造均按现行国家规范及 22G101-1 图集执行。",
    ], font=report.SONG, fs=7.2, lh=11.4)

    dr.txt(c, x, 711, "五、计算与出图说明", font=report.HEI, size=9.5)
    dr.wrap_text(c, x, 691, 600, [
        "本图数据来自 project.json 与 data/*.json，墙梁板坐标与计算模型一致；",
        "标注文字置于构件外空白处并用箭头引注，未使用白色底块遮盖图线；",
        "表格列宽拉满版心、表头灰底、跨页重复表头，全部由 structcad 统一生成。",
    ], font=report.SONG, fs=7.2, lh=11.4)

    dr.txt(c, x, 626, "六、结构体系与传力路径", font=report.HEI, size=9.5)
    dr.wrap_text(c, x, 606, 600, [
        "竖向荷载经楼板传至剪力墙与框架梁，再由剪力墙传至基础承台与桩基；",
        "水平地震作用与风荷载由剪力墙承担，楼板作为刚性隔板协调各抗侧力构件变形；",
        "5F 及以上叠合板通过后浇层与叠合层形成整体，空腔墙通过灌芯与插筋连接；",
        "结构竖向刚度均匀、平面规则，传力路径连续明确。",
    ], font=report.SONG, fs=7.2, lh=11.4)

    dr.txt(c, x, 536, "七、主要设计参数", font=report.HEI, size=9.5)
    dr.wrap_text(c, x, 516, 600, [
        "结构设计使用年限 50 年，结构安全等级二级，地基基础设计等级乙级；",
        "抗震设防类别为标准设防类（丙类），抗震等级按规范确定；",
        "基本雪压 0.35kN/m²，基本风压 0.35kN/m²，地面粗糙度 B 类；",
        "材料强度设计值、钢筋锚固与搭接长度均按现行规范取值。",
    ], font=report.SONG, fs=7.2, lh=11.4)

    # ---- right column: indicator table + member table + legend ----
    rx, rw = 760, 860
    dr.txt(c, rx, 1120, "主要计算结果指标", font=report.HEI, size=9.5)
    dr.canvas_table(c, rx, 1100, [
        ["指标", "计算值", "规范限值", "结论"],
        ["第一周期 T1 (s)", "1.08", "—", "—"],
        ["周期比 Tt/T1", "0.44", "≤ 0.85", "满足"],
        ["最大层间位移角（地震）", "1/1120", "≤ 1/1000", "满足"],
        ["最大层间位移角（风）", "1/1650", "≤ 1/1000", "满足"],
        ["剪重比", "2.4%", "≥ 1.6%", "满足"],
        ["超筋超限警告", "0 项", "0", "满足"],
    ], [300, 180, 200, 180], row_h=17, fs=7.2)

    dr.txt(c, rx, 950, "主要构件截面及配筋", font=report.HEI, size=9.5)
    dr.canvas_table(c, rx, 930, [
        ["构件", "编号", "截面(mm)", "混凝土", "配筋 / 备注"],
        ["剪力墙", "Q1", "200", "C30", "2 排 C8@200"],
        ["框架梁", "KL1", "300×600", "C30", "C8@100/200(2)"],
        ["楼板", "LB1", "120", "C30", "C8@150 双层双向"],
        ["约束边缘构件", "YAZ1", "400×400", "C30", "8C16 + C8@100"],
    ], [150, 100, 170, 110, 330], row_h=17, fs=7.2)

    dr.legend_frame(c, rx, 560, 360, 230, "图例")
    _legend_rows(c, rx, 742, [
        ("wall", "剪力墙（现浇 / 预制）"),
        ("beam", "框架梁 KL"),
        ("slab", "楼板边界 LB"),
        ("axis", "轴线编号"),
        ("arrow", "文字 + 箭头引注"),
    ], fs=6.4, step=32.0)

    dr.north(c, 1560, 640, r=16)
    dr.wrap_text(c, 1160, 560, 440, [
        "说明：",
        "1. 本图为模板示例，数据来自 project.json 与 data/*.json；",
        "2. 所有表格与标注由 structcad 统一生成并通过 QA 门禁；",
        "3. 正式项目须按 workflow/05 补充平法标注与节点详图。",
    ], font=report.SONG, fs=6.6, lh=11.5)


def _page_plan(c, pw, ph, cfg, st):
    """sheet 2: wall/column plan with collision-aware callouts + schedule + legend."""
    dr.frame_sheet(c, pw, ph, sheet_no="结施-01", title="2F 墙柱平法施工图", scale="1:120", sub="上部结构",
                   proj=cfg["name"], date=cfg["date"], sheet_size="A2", signer=cfg["signer"],
                   org=cfg["org"], footer=cfg["sheet"].get("footer", ""))
    ax = cfg["axes"]
    xs, xlb, ys, ylb = ax["xs"], ax["xlb"], ax["ys"], ax["ylb"]
    v = dr.View(c, -0.5, 1.0, 12.4, 11.2, (230, 330, 1080, 960))
    dr.axis_grid(c, v, xs, ys, xlb, ylb, x_off=(26, 46, 66), y_off=(26, 46, 66), bubble_off=88,
                 bottom=True, left=True, fs=5.0,
                 total_x=(xs[0], xs[-1], "%d" % round((xs[-1] - xs[0]) * 1000)),
                 total_y=(ys[0], ys[-1], "%d" % round((ys[-1] - ys[0]) * 1000)))

    dr.draw_slabs(v, st["slabs"], lw=0.5, g=0.55, dash=(4, 2))
    dr.draw_beams(v, st["beams"], lw=0.7, g=0.15)
    dr.draw_walls(v, st["walls"], fill=0.42, lw=0.35)

    # callouts: keep-out = walls + beams + inner border; text outside geometry + arrow
    placer = dr.LabelPlacer(bounds=dr.inner_frame_rect(pw, ph), pad=2.0)
    placer.add_walls(v, st["walls"])
    placer.add_beams(v, st["beams"])
    for w in st["walls"]:
        length = abs(w["x2"] - w["x1"]) + abs(w["y2"] - w["y1"])
        if length < 3.0:
            continue
        mx, my = (w["x1"] + w["x2"]) / 2.0, (w["y1"] + w["y2"]) / 2.0
        if abs(w["y1"] - w["y2"]) < 1e-6:  # horizontal wall -> anchor on top surface
            ax_, ay_ = v.X(mx), v.Y(my) + w["t"] / 2.0 * v.s + 0.6
            placer.place(c, ax_, ay_, ["Q1(2排)200"], fs=5.4, prefer=("up", "down", "left", "right"))
        else:  # vertical wall -> anchor on right surface
            ax_, ay_ = v.X(mx) + w["t"] / 2.0 * v.s + 0.6, v.Y(my)
            placer.place(c, ax_, ay_, ["Q1(2排)200"], fs=5.4, prefer=("right", "left", "up", "down"))

    # right panel: schedule + legend + notes
    rx = 1150
    dr.txt(c, rx, 1120, "墙柱表", font=report.HEI, size=8.6)
    dr.canvas_table(c, rx, 1100, [
        ["构件", "编号", "截面(mm)", "配筋 / 备注"],
        ["剪力墙", "Q1", "200", "2 排 C8@200"],
        ["约束边缘构件", "YAZ1", "400×400", "8C16 + C8@100"],
        ["框架梁", "KL1", "300×600", "C8@100/200(2)"],
        ["楼板", "LB1", "120", "C8@150 双层双向"],
    ], [95, 60, 105, 200], row_h=17, fs=6.8, wrap=True)

    dr.legend_frame(c, rx, 760, 460, 190, "图例")
    _legend_rows(c, rx, 905, [
        ("wall", "剪力墙 Q1（200 厚）"),
        ("beam", "框架梁 KL1"),
        ("slab", "楼板边界 LB1"),
        ("axis", "轴线编号"),
        ("arrow", "文字 + 箭头引注"),
    ], fs=6.6, step=28.0)

    dr.north(c, 1578, 1126, r=12)
    dr.scalebar(c, rx, 705, v.s, meters=5, segs=5)
    dr.wrap_text(c, rx, 655, 440, [
        "注：1. 图中尺寸以 mm 计，标高以 m 计；",
        "2. 墙体标注文字置于墙外空白处并用箭头引注，不使用白底遮盖；",
        "3. 未注明构造按现行国家规范及 22G101-1 图集执行。",
    ], font=report.SONG, fs=6.6, lh=11.5)


def build(out_pdf, project_dir=HERE):
    cfg = json.load(open(os.path.join(project_dir, "project.json"), encoding="utf-8"))
    st = json.load(open(os.path.join(project_dir, "data", "structure.json"), encoding="utf-8"))
    pw, ph = landscape(A2)  # 1683.8 x 1190.6 pt
    c = canvas.Canvas(out_pdf, pagesize=(pw, ph))
    c.setTitle(cfg["sheet"]["title"])
    _page_notes(c, pw, ph, cfg)
    c.showPage()
    _page_plan(c, pw, ph, cfg, st)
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
