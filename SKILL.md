---
name: structcad-deliverables
description: 结构设计竞赛 / 工程交付物标准化流水线（structcad-toolkit）。在安装广厦 GSCAD/GSSAP（或同类结构分析软件）、Revit、AutoCAD 后，从赛题图纸、地勘、结构模型与计算结果出发，按固定流程生成并自动质检计算书、基础计算书、平法施工图、深化设计图、思考题解答 PDF 及模型备份。当用户提到“生成/排版计算书”“施工图/平法”“深化设计图”“装配式/叠合板/空腔墙”“整理 GSSAP 结果”“PDF 版面检查/文字重叠/空白页/目录”“交付物提交”时使用。
---

# structcad-deliverables —— 从零到可提交的固定流程

本 Skill 把“从零开始 → 多轮评审 → 高质量交付”的过程固化为 **8 个阶段 + 5 道自动门禁 + 1 个目检迭代环**。
AI 不需要临场发挥版式，只需按阶段执行、用工具生成、用门禁判定、按 09_lessons 修根因。

> 适用前提：本机已安装并授权三款软件（广厦 GSCAD/GSSAP、Autodesk Revit、AutoCAD，版本按赛题/项目要求），
> 并已安装本仓库（`pip install -e .`）。Windows 字体 `simhei.ttf / simsun.ttc` 可用。

## 输入清单（开工前必须齐全）

| 输入 | 用途 | 缺失时 |
| --- | --- | --- |
| 赛题/设计任务书 PDF | 交付清单、评分准则、参数与指定深化范围 | 停止，向用户索取 |
| 建筑图 DWG（各层平面、立面、剖面） | 轴网、层高、墙柱梁板布置、房间名、荷载 | 停止 |
| 地勘剖面及钻孔柱状图 DWG/表 | 场地类别、桩基持力层与参数 | 停止 |
| 参考格式附件（计算书/基础计算书/答题卡） | 章节顺序与必备内容 | 按 workflow 默认结构 |
| 工程设置 | 抗震烈度/分组/Tg/场地类别/风压/粗糙度/材料 | 停止，不得臆造 |
| GSCAD 工程目录 | 建模与 GSSAP 计算 | 用 `adapters/gscad/model.py` 新建 |

## 固定流程（按顺序，不可跳阶段）

### Phase 0 环境自检
基础环境只需要三款软件（广厦 GSCAD、Autodesk Revit、AutoCAD）+ Python（`pip install -e .`），不需要预置工程脚本或数据。
1. `python -m structcad --version`；`python -c "from structcad import report; print(report.HEI, report.SONG)"`。
2. GsGen 建模运行库：`python adapters\gscad\prepare_gsgen.py`（自动从本机 GSCAD 复制 GsData64.dll/MFC 到随附的 GsGen.exe 旁，输出 `READY`）。
3. 提权 UI 代理（Windows 适配器，操作高完整性 GSCAD 窗口/启动计算管线）：管理员运行 `adapters\uia_agent\ensure_agent.ps1` → `python -m structcad agent ping`。
4. 确认 GSCAD 路径 `GSCAD_HOME`（默认 `C:\GSCAD`）与许可已激活（`compute.license_state()` 中 GSSAP=300）。
5. 在项目目录建立：`project.json`、`data/`、`out/`（空目录）、`qa_spec.json`（从 `templates/project/` 复制）。**禁止**复用其它工程的 `scripts/`、`work/`、`out/`、`.prj/.gsp` 旧模型。

### Phase 1 资料解析 → 数据单一来源
- 用 `adapters/autocad/dwg_extract.py`（AutoCAD accoreconsole + ezdxf，`pip install -e .[cad]`）把赛题 DWG 无头转 DXF 并提取 `plan_raw.json`（图层/文字/线/多段线/块），再映射为结构数据；
- 把图纸转成 **JSON 数据**：
  - `axes`（轴网 x/y 与编号）、`floors`（层号/层高/标高/混凝土强度）、
  - `walls`（x1,y1,x2,y2,t）、`beams`（x1,y1,x2,y2,B,H）、`slabs`（x0,y0,x1,y1,h）、
  - `loads`（恒/活/风/地震参数）、`rooms`（房间名，用于避让）。
- 所有生成脚本 **只读 JSON / GSSAP 输出**，禁止在绘图函数里硬编码坐标。
- 门禁：轴网数量/总长、层数与总高与建筑图一致（人工核对一次并记录）。

### Phase 2 建模（GSCAD / GsGen）—— 必须本轮从零重建，并记录 since
按 `workflow/01_modeling.md`：
- **先记录建模开始时刻 `since = time.time()`**（必须在运行 GsGen 之前；后续计算与 manifest 共用这一个 `since`）；
- 新建工程目录（或清空旧 `.prj/.gsp`），用 `adapters/gscad/model.py` 的 `Model` 写出 `gsgen_*.cmd` 并调用 `GsGen.exe` 从零生成 `.prj/.gsp`；本轮必须产生**新的 `gsgen_*.cmd`**；
- **禁止**沿用任何已有工程（含 `C:\GSCAD\PRJ\...` 下的旧 `.prj/.gsp`）只重跑计算；禁止复制旧工程的 `scripts/`、`work/`、`out/`；
- 标准层归并规则（如 35 自然层 → 8 标准层）、荷载折算规则（楼梯/隔墙/砌体）、材料与参数；
- 模型自检表（层数、墙厚、板厚、梁截面、荷载值、材料等级、地震/风参数）逐项核对。

### Phase 3 计算与结果采集（GSSAP）—— 每次必须重新计算，禁止复现旧结果
按 `workflow/02_compute.md`：
- 使用 Phase 2 记录的 `since`（建模开始时刻）；MCP `gscad_compute` 必须显式传 `since`，否则模型检查会 FAIL；
- 通过 MCP 工具 `gscad_compute` 或 `compute.run_gssap(prj)` 无头执行 `sscad64 → NSSlab64 /close → GSSap64 /c 1`；
- 调用 `provenance.create_manifest(prj, since=since, metrics=...)` 生成 `run_manifest.json`（schema `structcad-run-manifest/2`）：
  - 输出：9 个核心输出文件全部存在、非空、修改时间晚于 `since`（`outputs_ok`）；
  - 模型：`.prj`、`.gsp` 修改时间晚于 `since`，且至少有一个 `gsgen_*.cmd` 写于 `since` 之后（`model_ok`，证明本轮重建了模型）；
  - `fresh_ok = outputs_ok and model_ok` 必须为 True；旧模型 + 新计算 → `model_ok=False` → FAIL；
- 若 `fresh_ok=False`：输出旧/缺失 → 重算；模型旧（`model_ok=False`）→ 回 Phase 2 用 GsGen 重建模型再算；**不得**用历史 txt 或旧模型继续出图；
- `results.collect_metrics(prj)` 提取指标，对照 **结构红线**（位移角、周期比、剪重比、刚重比、刚度比、轴压比、超筋=0）；不满足 → 回 Phase 2 调模型重算，**不得带病出图**。

### Phase 4 交付物生成（顺序固定，每件生成后立即过门禁）
> **质量复现原则**：质量 = 表格标准 + 图准确 + 排版规范，由 `structcad` 生成函数与门禁保证，不靠复制旧工程脚本。
> 逐项对照见 `workflow/10_quality_map.md`；所有模板只含通用骨架与示例数据，AI 只填本项目的数据与文字。

| 顺序 | 交付物 | 标准文档 | 生成方式（通用模板 + 标准函数） |
| --- | --- | --- | --- |
| 1 | 02 计算书 PDF | `workflow/03_calc_book.md` | `report.Book` + `kv_table()` / `table()`（自动满宽 476.2pt）/ `gssap()` / `land_fig()`；模板 `templates/project/gen_calc.py` |
| 2 | 03 基础计算书 PDF（正文 + 附图） | `workflow/04_foundation.md` | 正文 `report.Book` + 标准表；附图用 `drawing` + `Book.land_fig`；模板 `gen_foundation.py` |
| 3 | 04 施工图 PDF（A2 多张） | `workflow/05_drawings.md` | `frame_sheet / axis_grid / View / draw_walls / draw_beams / draw_slabs / LabelPlacer / canvas_table / legend_frame`；模板 `gen_sheet.py` |
| 4 | 05 深化设计图 PDF（A2 多张） | `workflow/06_deepening.md` | 同上 + 预制构件/节点表 + 节点引注；模板 `gen_deepening.py` |
| 5 | 06 思考题解答 PDF | `workflow/07_questions.md` | `report.Book`，每题“分析过程 + 标准表 + 结论”；模板 `gen_questions.py` |
| 6 | 01 计算模型备份 ZIP | `workflow/02_compute.md` | 打包 `.prj/.gsp/` 各标准层数据/`gsgen_*.cmd`/GSSAP 输出 txt |

### Phase 5 自动 QA 门禁（必须全过）
`python -m structcad qa qa_spec.json`（等价于 `structcad.qa.gate_many`）。默认红线（见 `workflow/08_qa_gates.md`）：
- 文字互叠 hits = 0；出界/出框 = 0；空白页 = 0；低文字页 = 0；标点禁则违规 = 0；
- 目录页码错误 = 0（且目录条目数 > 0）；低填充页 = 0（正文页填充率 ≥ 55%，目标 ≥ 78%）；
- 页数 ≥ 预期（`min_pages`）；
- **图纸专项检查**（A2 图纸在 `qa_spec.json` 配 `"sheet": {"min_font": 4.5}`，混合 PDF 用 `"pages": [...]`）：
  图元/文字出内框 `frame_overflow = 0`、字号过小 `font_small = 0`（默认 <4.5pt）、图签字段缺失 `titleblock = []`；
- **溯源新鲜度**：`qa_spec.json` 配置 `"provenance": {"manifest": "run_manifest.json"}`，`provenance.verify_manifest` 必须 PASS（schema `/2`；9 个输出存在/非空/哈希未变/晚于 `since`；`.prj/.gsp` 晚于 `since` 且本轮有新 `gsgen_*.cmd`、模型哈希未变）。
**门禁不过，不进入下一件交付物。**

生成完成后可运行**客观评分**（纯规则、确定性，用于筛选与自检，标准见 `workflow/11_scoring.md`）：
```bash
python -m structcad score out/ --json --out score.json --md score.md
```
评分维度：交付完整性 20、版面规范 25、图纸规范 15、计算溯源 15、内容标准 15、文件与结构 10；等级 A ≥85 / B ≥70 / C ≥60 / D <60。
评分不替代人工目检，低于 70 分应定位失分项并修正后重新评分。

### Phase 6 目检迭代环（AI 视觉复核）
自动门禁只查“几何/文本”，还必须按 `workflow/08_qa_gates.md` 的目检清单渲染放大图检查：
1. `python -m structcad render out/xxx.pdf --pages N --dpi 170 --clip x0,y0,x1,y1 --out renders`
2. 逐项检查 6 类问题：文字压线/互叠、白底盖图、画超图框、标注被遮挡、图题分离/空白过多、图例/图签/对齐。
3. 发现问题 → **改生成脚本的根因**（避让算法/坐标/尺寸），不要只移动单个文字了事；重跑该文件 → 再过门禁 → 再放大复检。
4. 新问题类型写入 `workflow/09_lessons_learned.md`，形成团队资产。
5. 迭代上限：同一处连续 3 次修不好，回到数据结构/版式设计层重排，而不是继续微调。

### Phase 7 打包与提交
- 核对 `out/` 中正式文件（01～06），**内部说明文档（00_*）不得提交**；
- 核对命名、大小、格式（模型 zip、其余 PDF）、页数/张数（深化图 4 张、施工图 7 张等）；
- 用 `qa.gate_many` 再跑一次全量门禁并保存报告 JSON；
- 运行 `python -m structcad score out/ --out score.json --md score.md` 保存客观评分报告（建议 ≥80 分，A/B 级）；
- 按赛题平台/邮箱提交；提交后记录版本号与时间。

## 质量红线（速查）

| 项 | 红线 | 工具 |
| --- | --- | --- |
| 文本互叠/出界 | 0 | `structcad audit` / `qa` |
| 空白页/低文字页 | 0 | 同上 |
| 正文填充率 | ≥ 55%（目标 ≥ 78%） | 同上（`--fill-low`） |
| 标点禁则 | 0 | 同上 |
| 目录页码 | 0 错误 | 同上（`--toc N`） |
| 文字压图线 | 0（目检 170dpi） | `render` + 人工/AI 目检 |
| 图框 | 所有对象在内框内 | 目检 + `audit_overlap` offpage |
| 表格 | 满版心宽（A4 476.2pt） | 代码规则 |
| 字高 | 平面标注 ≥ 2.5mm 打印高度 | 设计时控制 |

## 禁止事项
- 不得臆造工程数据（荷载、参数、计算结果必须来自图纸/规范/本次 GSSAP 输出）。
- **不得复用历史结果**：不得直接使用旧工程的 GSSAP 输出 txt、旧 `out/` 成果、旧 `work/` JSON、旧生成脚本或旧 `.prj/.gsp` 模型；每次交付必须由本次 GsGen 重建模型 → 本次 GSSAP 计算 → 本次生成。
- **不得复用历史模型 / 脚本**：不得沿用已有 `.prj/.gsp` 只重跑计算（必须本轮用 GsGen 重建并产生新的 `gsgen_*.cmd`），不得复制旧工程的 `scripts/`、`work/`、`out/` 到新项目；`since` 必须在建模前记录，不得 `touch` / 复制文件伪造时间戳。
- 不得用白色矩形遮盖图形来“藏”文字（改用外侧文字 + 箭头引注）。
- 不得跳阶段出图（未计算/未过红线不得生成 02～06）；未生成 `run_manifest.json` 或 `fresh_ok=False`（含 `model_ok=False`）不得进入生成阶段。
- 不得为通过门禁而调高阈值或排除页面；只允许封面/目录等天然稀疏页在 spec 中显式豁免。
- 不得把 GSCAD 二进制（GsData64.dll/MFC）、许可、赛题原始资料提交到公开仓库。

## 参考
- 流程细则：`workflow/README.md` 及 `workflow/01～11`（质量项 → 代码/门禁/模板对照见 `workflow/10_quality_map.md`，客观评分见 `workflow/11_scoring.md`）
- 可运行骨架：`templates/project/`（`python templates/project/run_all.py` 一键生成 02～06 + 门禁）
- 工具 API：`README.md`、`structcad/*.py`
