# -*- coding: utf-8 -*-
"""Template: build a calculation book (02-style PDF) from project.json + GSSAP text outputs.

Replace/extend the chapter text with your project content; keep the rules from
workflow/03_calc_book.md (TOC dot leaders, full-width tables, landscape figures, etc.).
"""
import json
import os

from structcad import report

HERE = os.path.dirname(os.path.abspath(__file__))


def _model_figure(c, w, h):
    """placeholder model figure callback (replace with real 3D projection / screenshots)."""
    c.setFillColorRGB(0.22, 0.48, 0.78)
    c.rect(60, 50, 120, 150, stroke=0, fill=1)
    c.setFillColorRGB(0.35, 0.65, 0.45)
    c.rect(200, 50, 120, 110, stroke=0, fill=1)
    c.setFillColorRGB(0.85, 0.55, 0.20)
    c.rect(340, 50, 120, 70, stroke=0, fill=1)
    c.setFillGray(0)
    c.setFont(report.SONG, 10)
    c.drawString(60, 215, "图 3-1  计算模型三维示意（模板占位图，正式项目替换为真实模型截图/投影）")


def build(out_pdf, project_dir=HERE):
    cfg = json.load(open(os.path.join(project_dir, "project.json"), encoding="utf-8"))
    txt = open(os.path.join(project_dir, "data", "gssap_sample.txt"), "rb").read().decode("gbk", "replace")
    bk = report.Book(out_pdf, title=cfg["calc"]["cover_title"], header=cfg["header"])
    bk.cover([(cfg["calc"]["cover_title"], 24, report.HEI)],
             [(cfg["calc"]["cover_sub"], 14, report.SONG)], cfg["calc"]["date"])

    bk.h1("1  工程概况与设计条件")
    bk.p("本工程为示例住宅塔楼（模板演示），地上 33 层、地下 1 层，主体高度 99.4m，现浇剪力墙结构。"
         "抗震设防 6 度（0.05g），设计地震分组第一组，Tg=0.35s，Ⅱ 类场地；基本风压 0.35kN/m²，"
         "B 类地面粗糙度。混凝土 C30、后浇微膨胀 C35，钢筋 HRB400/HPB300。")
    bk.table([
        ["项目", "取值", "项目", "取值"],
        ["结构形式", "剪力墙结构", "抗震设防烈度", "6 度（0.05g）"],
        ["设计地震分组", "第一组", "特征周期 Tg", "0.35 s"],
        ["场地类别", "Ⅱ 类", "基本风压", "0.35 kN/m²"],
        ["地面粗糙度", "B 类", "周期折减系数", "0.90"],
    ], widths=[110, 128, 110, 128.2], align="LEFT", fs=8.0)

    bk.h1("2  结构总信息（GSSAP 输出）")
    bk.p("以下数据由 GSSAP 文本输出经 structcad.gssap 解析后自动排版为规范表格，包含键值对、"
         "多列数据表与合计行；表格宽度自动拉伸到版心满宽（476.2pt）。")
    bk.gssap(txt)

    bk.h1("3  计算模型三维示意")
    bk.p("图 3-1 为通过 DrawFlow 回调嵌入的横向页面示意图；正式项目应替换为至少两个不同角度、"
         "包含所有深化构件类型的彩色模型截图，钢筋细部图需显示实体。")
    bk.land_fig(_model_figure, 250, cap="图 3-1  计算模型三维示意")

    bk.h1("4  结论")
    bk.p("本模板演示了“数据 → 规范表格 → 版式 → 自动质检”的固定流程。生成后必须通过 qa_spec.json "
         "定义的质量门禁（文字互叠、空白页、填充率、标点禁则、目录页码），未通过不得提交。")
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
    print("written", build(os.path.join(out, "02_计算书.pdf")))
