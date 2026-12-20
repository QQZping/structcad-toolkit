# -*- coding: utf-8 -*-
"""Template: build a calculation book (02-style PDF) from project.json + GSSAP text outputs.

Quality standards applied automatically (see workflow/03_calc_book.md):
  * standard tables: full body width 476.2pt, gray header, grid, repeated header row;
  * GSSAP text -> parsed full-width tables via ``Book.gssap()``;
  * detailed TOC with dot leaders + real page numbers (two-pass build);
  * landscape figure page with caption kept together.

Replace the sample text/data with your project's content; keep the structure.
"""
import json
import os

from structcad import report

HERE = os.path.dirname(os.path.abspath(__file__))


def _model_figure(c, w, h):
    """placeholder model figure callback (replace with real 3D projection / screenshots)."""
    for x, rgb, frac in ((60, (0.22, 0.48, 0.78), 0.72), (200, (0.35, 0.65, 0.45), 0.54),
                         (340, (0.85, 0.55, 0.20), 0.36)):
        c.setFillColorRGB(*rgb)
        c.rect(x, 20, 120, h * frac, stroke=0, fill=1)
    c.setFillGray(0)
    c.setFont(report.SONG, 10)
    c.drawString(60, h - 24, "计算模型三维示意（模板占位图，正式项目替换为真实模型截图/三维投影）")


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
    # standard 4-column 项目/取值 table (auto stretched to full body width 476.2pt)
    bk.kv_table([
        ("结构形式", "剪力墙结构"), ("抗震设防烈度", "6 度（0.05g）"),
        ("设计地震分组", "第一组"), ("特征周期 Tg", "0.35 s"),
        ("场地类别", "Ⅱ 类"), ("基本风压", "0.35 kN/m²"),
        ("地面粗糙度", "B 类"), ("周期折减系数", "0.90"),
    ], fs=8.0)

    bk.h1("2  结构总信息（GSSAP 输出）")
    bk.p("以下数据由 GSSAP 文本输出经 structcad.gssap 解析后自动排版为规范表格，包含键值对、"
         "多列数据表与合计行；表格宽度自动拉伸到版心满宽（476.2pt）。")
    bk.gssap(txt)

    bk.h1("3  计算模型三维示意")
    bk.p("图 3-1 为通过 DrawFlow 回调嵌入的横向页面示意图；正式项目应替换为至少两个不同角度、"
         "包含所有深化构件类型的彩色模型截图，钢筋细部图需显示实体。")
    bk.land_fig(_model_figure, 360,
                cap="图 3-1  计算模型三维示意（模板占位图，正式项目替换为真实模型截图或三维投影）")

    bk.h1("4  主要计算结果汇总")
    bk.p("下表汇总本次 GSSAP 计算的主要指标（示例数值；正式项目由 results.collect_metrics 生成后填入，"
         "并与结构红线逐项对照）。")
    bk.table([
        ["指标", "计算值", "规范限值", "结论"],
        ["第一周期 T1 (s)", "1.08", "—", "—"],
        ["周期比 Tt/T1", "0.44", "≤ 0.85", "满足"],
        ["最大层间位移角（地震）", "1/1120", "≤ 1/1000", "满足"],
        ["最大层间位移角（风）", "1/1650", "≤ 1/1000", "满足"],
        ["剪重比", "2.4%", "≥ 1.6%", "满足"],
        ["超筋超限警告", "0 项", "0", "满足"],
    ], widths=None, align="CENTER", fs=8.2)
    bk.p("结论：主要指标均满足规范限值，计算模型可用于后续施工图与深化设计。")

    bk.h1("5  结论与建议")
    bk.p("本模板演示了“数据 → 规范表格 → 版式 → 自动质检”的固定流程。生成后必须通过 qa_spec.json "
         "定义的质量门禁（文字互叠、空白页、填充率、标点禁则、目录页码），未通过不得提交。")
    bk.p("主要结论如下：")
    bk.p("（1）结构体系与平面布置合理，周期比、层间位移角、剪重比、刚重比及轴压比均满足规范限值要求；")
    bk.p("（2）GSSAP 输出的结构总信息、地震作用、位移与水平力效应已全部解析为规范表格，数据可追溯；")
    bk.p("（3）施工图与深化设计图应与计算模型保持一致，构件编号、截面尺寸及配筋均以本次计算结果为准；")
    bk.p("（4）后续应完成基础计算书、施工图、深化设计图与思考题解答，并逐项通过自动门禁与放大目检；")
    bk.p("（5）若调整模型参数或荷载取值，必须重新建模、重新运行 GSSAP 并更新全部交付物，不得复用旧结果。")
    bk.p("建议在正式提交前再次核对目录页码、表格满宽、图签字段与页数要求，并保存 qa 报告与溯源清单。")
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
