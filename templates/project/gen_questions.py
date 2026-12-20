# -*- coding: utf-8 -*-
"""Template: build the question-answer book (06-style PDF) with standard tables.

Each question follows: analysis process + standard table(s) + explicit conclusion.
Replace the sample answers with the project's own calculations (numbers must come from
the current GSSAP run / project data, never invented).
"""
import json
import os

from structcad import report

HERE = os.path.dirname(os.path.abspath(__file__))


def build(out_pdf, project_dir=HERE):
    cfg = json.load(open(os.path.join(project_dir, "project.json"), encoding="utf-8"))
    dp = json.load(open(os.path.join(project_dir, "data", "deepening.json"), encoding="utf-8"))
    bk = report.Book(out_pdf, title="思考题解答", header=cfg["name"] + "  思考题解答")
    bk.cover([("思考题解答", 24, report.HEI)], [(cfg["name"], 14, report.SONG)], cfg["calc"]["date"])

    bk.h1("Q1：结构选型与布置")
    bk.p("结构选型应综合考虑建筑功能、抗震性能、施工周期与装配式要求。本工程为高层住宅，"
         "采用现浇剪力墙结构，5F 及以上竖向构件采用 HPC 空腔叠合墙、水平构件采用叠合板，"
         "楼梯采用 UHPC 预制楼梯。三种体系对比如下（示例）。")
    bk.table([
        ["体系", "抗震性能", "施工周期", "装配式适配性", "结论"],
        ["现浇剪力墙", "整体性好、刚度大", "较长", "低", "下部现浇区采用"],
        ["装配式剪力墙", "连接可靠时等同现浇", "较短", "高", "5F 及以上采用"],
        ["框架-剪力墙", "延性好但侧移较大", "中等", "中", "不采用"],
    ], widths=None, align="CENTER", fs=8.2)
    bk.p("结论：现浇剪力墙与装配式剪力墙组合方案兼顾抗震性能与装配率要求，竖向构件连续、"
         "传力路径明确，适合本工程 33 层住宅塔楼。")

    bk.h1("Q2：抗震性能与指标分析")
    bk.p("依据本次 GSSAP 计算结果，结构主要抗震指标汇总如下表；各项指标均按规范限值逐项对照。")
    bk.kv_table([
        ("第一周期 T1", "1.08 s"), ("周期比 Tt/T1", "0.44（≤0.85）"),
        ("最大层间位移角（地震）", "1/1120（≤1/1000）"), ("最大层间位移角（风）", "1/1650（≤1/1000）"),
        ("剪重比", "2.4%（≥1.6%）"), ("刚重比 EJd/GH²", "3.2（≥1.4）"),
        ("最大轴压比", "0.52（≤0.70）"), ("超筋超限警告", "0 项"),
    ], fs=8.0)
    bk.p("结论：周期比、位移角、剪重比、刚重比与轴压比均满足规范要求，结构整体刚度与扭转控制良好；"
         "超筋超限警告为 0 项，模型可用于施工图设计。")

    bk.h1("Q3：装配式深化设计要点")
    bk.p("装配式深化设计应保证预制构件标准化、连接节点可靠、施工阶段承载力满足要求。"
         "本工程预制构件清单如下表（示例）。")
    bk.table(dp["components"], widths=None, align="CENTER", fs=7.8)
    bk.p("结论：叠合板按房间模数拆分、板缝对齐；HPC 空腔墙水平接缝采用座浆 + 插筋 + 灌芯构造，"
         "节点承载力不低于现浇构件；预制楼梯两端搁置长度及连接件满足规范要求。")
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
    print("written", build(os.path.join(out, "06_思考题解答.pdf")))
