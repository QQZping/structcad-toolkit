# 10 质量复现对照表（标准 → 代码 → 门禁 → 模板）

> 参考笔记（可选）：本文是某类项目的经验与常用标准，不是必须遵循的流程；按需取用，以工具返回的事实为准。

> **目标：新项目从零写新内容，也自动达到同一套质量——不是复现旧文章/旧脚本。**
> 质量 = **表格标准 + 图准确 + 排版规范**。每条标准都必须有：① 生成时自动执行的代码；
> ② 生成后可机器判定的门禁；③ 可运行模板示例。AI 只填数据与文字，不手绘表格/图框/版式。

## 1. 表格标准

| 标准 | 代码（生成时自动生效） | 门禁（机器判定） | 模板示例 |
| --- | --- | --- | --- |
| 普通表格满版心宽 476.2pt（A4） | `report.Book.table(full_width=True)`：`widths=None` 等分，给定列宽按比例拉伸到版心满宽 | 单测断言列宽和 = 476.2pt；`audit` 版面检查 | `gen_calc.py` 指标汇总表、`gen_foundation.py` 地层/承台表 |
| 键值 4 列表（项目/取值） | `report.Book.kv_table(pairs)` / `gssap.kv_flow` | 同上 | `gen_calc.py` 第 1 章、`gen_questions.py` Q2 |
| GSSAP 文本自动表格化（复合表头合并、合计行、自动缩字号 ≤7.6pt 再拉满宽） | `report.Book.gssap(txt)` → `gssap.parse_gssap / table_flow` | 单测：风荷载表合计行、ncols、kv 值 | `gen_calc.py` 第 2 章 |
| 灰底表头 `#e8e8e8`、网格 0.4pt `#555555`、跨页重复表头 | `Book.table` / `gssap.table_flow`（`repeatRows=header_rows`） | 单测列宽/样式 + 目检 | 全部模板 |
| 表头含 `² ³` 自动切宋体（黑体缺字形） | `Book.table` / `canvas_table` 自动检测 | 目检无豆腐块 | `gen_sheet.py` 材料表 |
| 图纸表格：表头灰底、长文本换行、宽度不超右栏 | `drawing.canvas_table(..., wrap=True)` | `sheet` 门禁（不出框）+ 目检 | `gen_sheet.py` 墙柱表、`gen_deepening.py` 构件表/节点表 |

## 2. 图准确

| 标准 | 代码（生成时自动生效） | 门禁（机器判定） | 模板示例 |
| --- | --- | --- | --- |
| 标准图框/图签（A2 横，左 25mm 其余 10mm，图签 190×44mm，签署行齐全） | `drawing.frame_sheet` | `qa` 的 `sheet` 检查：`titleblock` 必须含 工程名称/图名/设计/校对/审核/专业负责人/日期/图号/比例/图幅 | `gen_sheet.py`、`gen_deepening.py` |
| 轴网：点划线、圆圈轴号、三级尺寸链（开间/轴线总尺寸）、密集轴自动错列 | `drawing.axis_grid` | `audit_overlap` + `frame` 不出框 + 目检 | `gen_sheet.py` 第 2 页 |
| 墙：中线 ±t/2，转角按垂直墙半厚外延（无缺口/无凸头） | `drawing.wall_rects` / `draw_walls` | 目检（转角） | `gen_sheet.py`、`gen_deepening.py` |
| 梁实线、板细虚线、叠合板浅灰填充 + 编号 | `drawing.draw_beams / draw_slabs` + 模板面板绘制 | 目检 + 文字互叠 0 | `gen_deepening.py` |
| 标注：文字放构件外空白处 + 箭头引注，**禁止白底块盖图** | `drawing.LabelPlacer`（碰撞检测：墙/梁/已放标签/内框边界；候选方向 up/right/down/left × 多级偏移） | `audit_overlap`（文字互叠 0）+ `frame`（不出内框）+ 目检 | `gen_sheet.py` 墙标注、`gen_deepening.py` 节点引注 |
| 所有对象（含尺寸线、轴号、引线、文字）在内框内 | `drawing.inner_frame_rect` + `LabelPlacer(bounds=...)` | `qa` 的 `sheet` 检查：`frame_overflow = 0` | 全部 A2 模板 |
| 图面标注字高打印后 ≥2.5mm（1:120 下 ≥6pt，密集处 ≥4.5pt） | 模板统一 `fs ≥ 5.4`、`axis_grid(fs=5.0)` | `qa` 的 `sheet` 检查：`font_small = 0`（`min_font` 默认 4.5pt） | 全部 A2 模板 |
| 图例符号列/文字列分别对齐；指北针、比例尺、说明栏齐全 | `drawing.legend_frame` + 模板 `_legend_rows` / `north` / `scalebar` | 目检 | `gen_sheet.py`、`gen_deepening.py` |
| 承台不重叠、桩距满足 | 数据层检查（`data/foundation.json` 坐标）+ 模板绘制 | 目检/数据校验 | `gen_foundation.py` 附图 |

## 3. 排版规范

| 标准 | 代码（生成时自动生效） | 门禁（机器判定） | 模板示例 |
| --- | --- | --- | --- |
| A4 版心 476.2pt、宋体 10pt/行距 16pt、黑体标题、页眉页脚 | `report.Book` | `audit_blank / fill / kinsoku` | `gen_calc.py`、`gen_foundation.py`、`gen_questions.py` |
| 详细目录：点线连续 + 右对齐真实页码（两遍构建） | `report._TocFlow` + `Book.build` | `qa`：`toc_bad = 0` 且 `entries > 0` | 02 / 03 / 06 模板 |
| 标点禁则（行首闭标点/行尾开括号） | `report.py` 禁则补丁 | `qa`：`kinsoku = 0` | 全部 Book 模板 |
| 文字互叠/出界 0 | 自动流式排版 + `LabelPlacer` | `qa`：`overlap = 0`、`offpage = 0` | 全部模板 |
| 空白页 0、低文字页 0、正文填充率 ≥55%（目标 ≥78%） | 模板按 workflow/03 补白策略写足说明段 | `qa`：`blank = 0`、`text_low = 0`、`fill_low = 0` | 全部 Book 模板 |
| 横图页前后有说明、图题同页、无半页空白 | `Book.land_fig` + 模板段落安排 | `fill` / `text_low` + 目检 | 02 第 3 章、03 第 4 章 |
| 页数/张数满足交付要求 | — | `qa`：`min_pages` | `qa_spec.json` |

## 4. 从零写新项目时的执行顺序（防绕过）

1. 复制 `templates/project/` 为项目目录，只保留骨架代码；**不要**从其它工程复制 `scripts/`、`work/`、`out/`。
2. 把图纸/地勘/GSSAP 输出整理成 `project.json` 与 `data/*.json`（数值必须来自本次数据/本次计算）。
3. 生成交付物时**只用** `structcad` 的生成函数：
   - 计算书类：`report.Book`（`kv_table` / `table` / `gssap` / `land_fig`）；
   - 图纸类：`drawing.frame_sheet` / `axis_grid` / `View` / `draw_*` / `LabelPlacer` / `canvas_table` / `legend_frame`；
   - 参考模板：`gen_calc.py`（02）、`gen_foundation.py`（03）、`gen_sheet.py`（04）、`gen_deepening.py`（05）、`gen_questions.py`（06）。
4. `qa_spec.json` 为每个 PDF 配置门禁；A2 图纸必须加 `"sheet": {"min_font": 4.5}`（混合 PDF 用 `"pages": [...]` 指定图纸页）。
5. 运行 `python run_all.py`（或 `python -m structcad qa qa_spec.json`）必须 `QA GATE: PASS`；再按 `workflow/08` 放大目检。
6. 正式项目另需 `provenance` 新鲜度门禁（`workflow/02`）：`since` 记在建模前，本轮 GsGen 重建模型 + 重跑 GSSAP。

## 5. 禁止事项
- 禁止手写坐标/字号绕开 `Book.table`、`LabelPlacer`、`frame_sheet` 等标准函数；
- 禁止用白色矩形遮盖图线来“藏”文字；禁止删除/放宽门禁项（如把 `min_font` 调到 3pt、去掉 `sheet` 检查）来通过；
- 禁止复制旧工程的生成脚本/成果充当新项目输出（旧文章的文字、数据、图都不属于新项目）。
