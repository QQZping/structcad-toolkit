# templates/project —— 可运行的项目骨架（通用质量模板）

读取 `project.json` + `data/`，一键生成 02～06 五个 PDF 并执行标准 QA 门禁（含图纸专项检查）。
模板只含**通用骨架与示例数据**，不含任何旧项目文章内容；AI 只填本项目的数据与文字，不手绘表格/图框/版式。

## 运行

```bash
python run_all.py                # 输出到 ./out
python run_all.py --out D:/tmp/x # 指定输出目录
```

期望输出：

```
[PASS] 02_计算书.pdf ...
[PASS] 03_基础计算书.pdf ...
[PASS] 04_施工图_模板图.pdf ...  sheet: min_font=4.5 font_small=0 frame_overflow=0 titleblock_missing=[]
[PASS] 05_深化设计图_模板图.pdf ...
[PASS] 06_思考题解答.pdf ...
QA GATE: PASS
```

## 文件说明

| 文件 | 作用 | AI 需要替换的部分 |
| --- | --- | --- |
| `project.json` | 工程名、页眉、轴网、签署人、图签信息 | 换成真实项目参数 |
| `data/structure.json` | 墙/梁/板几何（米） | 用图纸解析结果替换 |
| `data/foundation.json` | 岩土层、承台、桩位坐标 | 换成本项目地勘/基础数据 |
| `data/deepening.json` | 预制构件清单、叠合板分块、节点构造 | 换成本项目深化数据 |
| `data/gssap_sample.txt` | GSSAP 输出（GBK） | 换成**本次** GSSAP 真实输出 |
| `gen_calc.py` | 02 计算书（`kv_table` / `table` / `gssap` / `land_fig`） | 按 `workflow/03_calc_book.md` 扩写章节、图与表 |
| `gen_foundation.py` | 03 基础计算书（标准表 + 横向桩位布置图） | 按 `workflow/04_foundation.md` 补验算与附图 |
| `gen_sheet.py` | 04 施工图 A2（总说明 + 墙柱平法平面，`LabelPlacer` 引注） | 按 `workflow/05_drawings.md` 扩成 7 张 |
| `gen_deepening.py` | 05 深化图 A2（构件布置 + 构件表/节点表） | 按 `workflow/06_deepening.md` 扩成 4 张 |
| `gen_questions.py` | 06 思考题（每题“分析 + 标准表 + 结论”） | 按 `workflow/07_questions.md` 填 Q1～Q8 |
| `qa_spec.json` | 门禁清单与阈值（含 `sheet` 图纸检查） | 按实际交付文件配置（`toc_pages`、`min_pages`、`fill_low`、`sheet`、`provenance`） |
| `run_all.py` | 生成 + 门禁一键执行 | 扩展为正式项目入口 |

## 质量由工具保证（逐项对照见 `workflow/10_quality_map.md`）

- **表格标准**：`Book.table` / `Book.kv_table` 自动拉满版心宽 476.2pt；`Book.gssap` 把 GSSAP 文本解析为规范表格（复合表头/合计行/自动缩字号/跨页重复表头）；
- **图准确**：`frame_sheet` / `axis_grid` / `wall_rects` / `draw_walls|beams|slabs` / `LabelPlacer`（文字外置 + 箭头避让）/ `canvas_table` / `legend_frame` / `north` / `scalebar`；`sheet` 门禁检查 `frame_overflow=0`、`font_small=0`、`titleblock` 齐全；
- **排版规范**：`report.Book`（详细目录点线 + 真实页码、禁则补丁、页眉页脚、横图页）；`qa` 门禁检查 `overlap/offpage/blank/text_low/fill/kinsoku/toc/min_pages`。
- **客观评分**：`python -m structcad score out/` 按六维度输出 0～100 分（模板输出无 01 zip 与 `run_manifest.json`，通常约 80 分 / B 级）；规则见 `workflow/11_scoring.md`。

> 模板演示阈值（`fill_low=0.05`、`text_low_min=20`）较宽松；正式项目按 `workflow/08_qa_gates.md` 使用 `fill_low=0.55`、`text_low_min=60` 并加 `provenance` 新鲜度门禁。

## 按固定流程扩展到完整交付

1. 按 `workflow/01_modeling.md` 把资料解析结果填入 `project.json` / `data/`（DWG 用 `adapters/autocad/dwg_extract.py` 提取）；
2. 按 `workflow/02_compute.md`：建模前记录 `since` → GsGen 从零重建模型 → 重跑 GSSAP → `run_manifest.json` 的 `fresh_ok=True`；
3. 按 `workflow/03～07` 扩写生成脚本（只填数据/文字，版式走标准函数，不复制旧工程脚本）；
4. `qa_spec.json` 配置 `provenance` 与 `sheet`，`python run_all.py` 必须 `QA GATE: PASS`；再按 `workflow/08_qa_gates.md` 放大目检；
5. 新踩的坑写入 `workflow/09_lessons_learned.md`。
