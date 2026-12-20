# -*- coding: utf-8 -*-
"""Template: build the foundation calculation book (03-style PDF) from data/foundation.json.

Shows the standard structure: A4 book with kv tables / full-width data tables + a landscape
pile-layout figure page.  Replace the sample data and text with the project's site report.
"""
import json
import os

from structcad import drawing as dr
from structcad import report

HERE = os.path.dirname(os.path.abspath(__file__))


def _pile_plan_fig(fd, cfg):
    """landscape figure callback: pile caps + piles + condensed schedule table."""

    def _draw(c, w, h):
        v = dr.View(c, -0.5, 1.0, 12.4, 11.0, (20, 26, w * 0.60, h - 14))
        c.saveState()
        c.setStrokeGray(0.6)
        c.setLineWidth(0.4)
        for x in cfg["axes"]["xs"]:
            c.line(v.X(x), v.Y(1.4), v.X(x), v.Y(10.8))
        for y in cfg["axes"]["ys"]:
            c.line(v.X(-0.2), v.Y(y), v.X(12.1), v.Y(y))
        c.restoreState()
        # pile caps
        for cap in fd["cap_rects"]:
            c.saveState()
            c.setStrokeGray(0.1)
            c.setLineWidth(0.7)
            c.rect(v.X(cap["x0"]), v.Y(cap["y0"]), (cap["x1"] - cap["x0"]) * v.s,
                   (cap["y1"] - cap["y0"]) * v.s, stroke=1, fill=0)
            c.restoreState()
            dr.txt(c, v.X((cap["x0"] + cap["x1"]) / 2.0), v.Y(cap["y1"]) + 4, cap["cap"], size=6.0, align="c")
        # piles
        c.saveState()
        c.setFillGray(0.35)
        c.setStrokeGray(0.1)
        for p in fd["piles"]:
            c.circle(v.X(p["x"]), v.Y(p["y"]), 3.4, stroke=1, fill=1)
        c.restoreState()
        # right panel: condensed schedule + notes + legend
        x0 = w * 0.64
        rows = [["编号", "承台尺寸(mm)", "桩数", "最大桩反力(kN)", "验算"]]
        for r in fd["caps"][1:]:
            rows.append([r[0], r[1], r[3], r[5], r[6]])
        dr.canvas_table(c, x0, h - 16, rows, [32, 72, 26, 70, 32], row_h=15, fs=6.2)
        yb = h - 16 - 15 * len(rows) - 14
        dr.wrap_text(c, x0, yb, 232, ["注：承台与桩位坐标由 data/foundation.json 读取；",
                                      "桩距、承台净距均满足规范要求。"], fs=6.0, lh=10)
        dr.legend_frame(c, x0, 18, 232, 66, "图例")
        c.saveState()
        c.setFillGray(0.35)
        c.setStrokeGray(0.1)
        c.circle(x0 + 14, 52, 3.4, stroke=1, fill=1)
        c.setFillGray(0)
        c.setFont(report.SONG, 6.0)
        c.drawString(x0 + 26, 50, "桩（φ500 管桩）")
        c.rect(x0 + 6, 30, 16, 8, stroke=1, fill=0)
        c.drawString(x0 + 26, 30, "承台边线")
        c.restoreState()

    return _draw


def build(out_pdf, project_dir=HERE):
    cfg = json.load(open(os.path.join(project_dir, "project.json"), encoding="utf-8"))
    fd = json.load(open(os.path.join(project_dir, "data", "foundation.json"), encoding="utf-8"))
    bk = report.Book(out_pdf, title="基础计算书", header=cfg["name"] + "  基础计算书")
    bk.cover([("基础计算书", 24, report.HEI)], [(cfg["name"], 14, report.SONG)], cfg["calc"]["date"])

    bk.h1("1  设计资料与地基参数")
    bk.p("本工程基础采用桩承台基础，桩端持力层为圆砾层；岩土层参数取自地勘报告（示例数据，"
         "正式项目按地勘剖面与钻孔柱状图逐层录入）。")
    bk.kv_table([
        ("基础形式", "桩承台基础"), ("桩型", "预应力混凝土管桩"),
        ("桩径", "500 mm"), ("承台混凝土", "C35"),
        ("桩基安全等级", "二级"), ("抗浮设计水位", "-1.500 m"),
    ], fs=8.0)

    bk.h1("2  岩土层参数与单桩承载力")
    bk.p("各岩土层厚度及侧阻力、端阻力特征值见下表；单桩竖向承载力特征值按规范公式估算，"
         "并取试桩结果与经验值的较小值。")
    bk.table(fd["layers"], widths=None, align="CENTER", fs=8.0)
    bk.p("经计算，单桩竖向承载力特征值 Ra = 1600 kN（示例），满足上部结构荷载传力要求。")

    bk.h1("3  承台与桩基验算")
    bk.p("各承台尺寸、桩数及单桩反力验算结果汇总于下表；最大桩反力均小于单桩承载力特征值，"
         "承台抗冲切、抗剪切及局部受压验算均满足规范规定。")
    bk.table(fd["caps"], widths=None, align="CENTER", fs=8.0)
    bk.p("结论：所有承台单桩反力均满足承载力要求，基础方案技术可行、经济合理。")

    bk.h1("4  基础平面布置图")
    bk.p("图 4-1 为基础及桩位平面布置示意图（横向页），承台与桩位坐标全部由 data/foundation.json 读取；"
         "正式项目应补充承台配筋表、桩身大样及承台详图。")
    bk.land_fig(_pile_plan_fig(fd, cfg), 360,
                cap="图 4-1  基础及桩位平面布置示意图（承台与桩位坐标由 data/foundation.json 读取）")

    bk.h1("5  结论与施工建议")
    bk.p("基础采用桩承台基础，单桩承载力、承台尺寸及桩位布置均满足规范与上部结构传力要求。")
    bk.h2("5.1  主要结论")
    bk.p("（1）单桩竖向承载力特征值取 1600 kN，各承台最大桩反力均小于该值，承载力满足要求；")
    bk.p("（2）承台抗冲切、抗剪切、抗弯及局部受压验算均满足规范规定，承台配筋按计算包络确定；")
    bk.p("（3）桩端持力层为圆砾层，桩端进入持力层不小于 1.0m，桩距与边桩距离满足规范要求。")
    bk.h2("5.2  施工建议")
    bk.p("（1）施工前应复核地勘报告与桩位坐标，确认持力层埋深与地下水位，避免桩长不足或超长；")
    bk.p("（2）桩基施工应控制成桩质量，避免断桩、缩颈与桩位偏差，桩位偏差不应大于规范限值；")
    bk.p("（3）基坑开挖应分层分段进行，做好支护、降水与监测，避免扰动桩周土体及桩端持力层；")
    bk.p("（4）承台施工前应清除桩顶浮浆与松动混凝土，桩顶钢筋锚入承台长度应满足设计要求。")
    bk.h2("5.3  检测与监测")
    bk.p("桩基施工完成后应按规范进行单桩竖向抗压承载力检测与桩身完整性检测，检测数量满足规范要求；")
    bk.p("施工期间及使用阶段应进行沉降观测，观测点布置、观测频次与报警值按设计及规范要求执行。")
    bk.p("（5）桩基检测与沉降观测结果应及时整理归档，发现异常应会同设计、勘察与监理单位分析处理。")
    bk.p("（6）雨季施工应做好排水与边坡防护，避免基坑积水与土体软化影响桩基承载力。")
    bk.h2("5.4  说明")
    bk.p("本计算书示例数据仅用于演示模板与门禁流程，正式项目应按地勘报告、试桩结果与现行规范逐项复核。")
    bk.build(toc_title="目  录")
    return out_pdf


if __name__ == "__main__":
    import sys
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    out = os.path.join(HERE, "out")
    os.makedirs(out, exist_ok=True)
    print("written", build(os.path.join(out, "03_基础计算书.pdf")))
