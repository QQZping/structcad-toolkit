# -*- coding: utf-8 -*-
"""End-to-end demo: build a small calculation book with structcad.report + gssap parser,
then run the PDF layout audit suite on it.

Run from the repository root:
    python examples/make_demo.py
Outputs:
    examples/out/demo.pdf   (cover + TOC + parsed GSSAP tables + landscape figure page)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from structcad import report, gssap, audit  # noqa: E402


def _demo_figure(c, w, h):
    """simple vector figure callback for a landscape page (3 colored bars)."""
    c.setFillColorRGB(0.20, 0.45, 0.75)
    c.rect(40, 40, 90, 120, stroke=0, fill=1)
    c.setFillColorRGB(0.35, 0.65, 0.45)
    c.rect(150, 40, 90, 90, stroke=0, fill=1)
    c.setFillColorRGB(0.85, 0.55, 0.20)
    c.rect(260, 40, 90, 60, stroke=0, fill=1)
    c.setFillGray(0)
    c.setFont(report.SONG, 10)
    c.drawString(40, 175, "示例图：三维模型示意（由 DrawFlow 回调绘制）")


def main():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except Exception:
            pass
    out_dir = os.path.join(HERE, "out")
    os.makedirs(out_dir, exist_ok=True)
    pdf = os.path.join(out_dir, "demo.pdf")
    sample = os.path.join(HERE, "gssap_sample.txt")
    txt = open(sample, "rb").read().decode("gbk", "replace")

    bk = report.Book(pdf, title="示例结构计算书", header="structcad-toolkit 示例工程  结构计算书")
    bk.cover([("示例结构计算书", 24, report.HEI)],
             [("structcad-toolkit 演示文档", 14, report.SONG)],
             "2026")
    bk.h1("1  结构总信息")
    bk.p("本章数据由 GSSAP 文本输出经 <b>structcad.gssap</b> 解析后自动排版为规范表格，"
         "包含键值对、多列数据表与合计行。")
    bk.gssap(txt)
    bk.h1("2  计算模型三维示意")
    bk.p("图 2-1 为通过 <b>DrawFlow</b> 回调嵌入的横向页面示例。")
    bk.land_fig(_demo_figure, 260, cap="图 2-1  计算模型三维示意")
    bk.h1("3  结论")
    bk.p("本示例用于演示文档构建与版面审计流程，所有数据均为演示用合成数据。")
    bk.build(toc_title="目  录")

    res = audit.audit_all(pdf, toc_pages=1, fill_low=0.05, text_low_min=20)
    print(audit.format_report(res))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
