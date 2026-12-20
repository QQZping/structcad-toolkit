---
name: structcad-deliverables
description: 结构交付物监理与工具箱（可选）。检查已生成的 PDF/图纸/交付目录：文件规格与命名、文字重叠/出框/空白页/低填充页/标点禁则/目录页码、占位符与 NaN 等未完成痕迹、关键指标与 GSSAP 结果是否对得上、模型与计算是否为本次新产生（run_manifest.json），并给出 0–100 客观评分；同时提供 GSSAP 文本解析、报告排版、图纸绘制、GSCAD 建模/无头计算、DWG 提取等基础工具。用户提到“检查/监理/验收/排版问题/数据对不对/有没有偷工减料/是否用了旧结果/评分”或需要生成计算书、施工图、深化图时可按需取用。
---

# structcad-toolkit —— 监理检查 + 基础工具

这是一组**只读检查**和**基础工具**，不是流程。每项能力都可以单独调用：用不用、先做什么、阈值取多少，由使用者决定；检查只报告事实（哪里有问题、证据是什么），不替使用者做决定，也不修改任何文件。

## 一、监理检查（读文件、出报告）

| 检查 | 入口 | 查什么 |
| --- | --- | --- |
| 交付目录总检 | `python -m structcad supervise out/ --spec qa_spec.json [--sources 路径] [--no-strict]`<br>`supervise.supervise(dir, spec=...)` | 一次汇总下面全部检查，返回 `ok` 与逐项 `checks`（`pass` / `warn` / `fail` / `skip` + 明细） |
| 文件规格 | `supervise` 的 `files` 项 | 01～06 是否齐全、是否 `0X_*` 命名、是否为空/损坏、PDF 能否打开、ZIP 是否完整且含 README |
| 版面与图纸 | `python -m structcad audit x.pdf --toc 1 [--sheet]`<br>`audit.audit_all()` / `qa.gate()` | 文字互叠、出界、空白页、低文字页、低填充页、标点禁则、目录页码；图纸：出框、字号过小、图签字段缺失 |
| 文字与图元碰撞 | `supervise` 的 `collision` 项<br>`audit.audit_collision()` | 文字压线（表格线、尺寸线、轴线、梁墙线穿过文字）、文字压在深色填充上（黑底/墙填充，不可读）、文字压图片、文字之间轻微重叠（错位） |
| 内容完整性 | `supervise` 的 `integrity` 项<br>`supervise.scan_text()` | 占位/失败痕迹：TODO、TBD、待补充/待定、占位、省略、???、`nan`/`-nan(ind)`、`#REF!` 等；并核对计算书里的关键指标（总层数、总重力、T1、周期比）能否与本次 GSSAP 指标对上 |
| 数据一致性/溯源 | `supervise` 的 `data` 项<br>`structcad.data_audit` | 指标核对（T1、总重力、周期比、总层数、层间位移角必须等于本次 GSSAP metrics，不一致直接判 fail）；同一指标多处数值冲突；带单位数字与 `1/N` 位移角在 GSSAP 输出 / `data/*.json` 中找不到（疑似编造） |
| 计算溯源 | `python -m structcad verify run_manifest.json`<br>`provenance.verify_manifest()` | 模型是否本轮重建（新的 `gsgen_*.cmd`）、9 个 GSSAP 输出是否晚于 `since` 且哈希未变——用来发现“旧模型/旧结果套新壳” |
| 客观评分 | `python -m structcad score out/`<br>`score.score_dir()` | 六维度 0–100：完整性 20、版面 25、图纸 15、溯源 15、内容 15、结构 10；纯规则、可复现，用于筛选与对比 |
| 目检辅助 | `python -m structcad render x.pdf --pages N --dpi 170 [--clip ...]` | 渲染页面或局部为 PNG，供人或视觉模型放大查看 |

`supervise` 的判定口径：任一检查 `fail` → `ok=false`；`warn` 只提示不阻断。**默认严格**：填充率 55%、仅封面/目录豁免、碰撞 0 容忍（不沿用 `qa_spec.json` 里放宽的阈值；`--no-strict` 才改用 spec 阈值）；`qa_spec.json` 只提供每文件的 `toc_pages` / `min_pages` / `sheet`。`--sources` 可显式指定数字溯源的源数据（默认自动取项目 `data/`、metrics 与 GSSAP 工程目录）。所有检查只读，不写文件。

## 二、基础工具（解析、排版、绘图、建模、计算）

| 能力 | 入口 |
| --- | --- |
| GSSAP 文本解析 | `structcad.gssap`；`python -m structcad parse x.txt` |
| 中文报告排版 | `structcad.report.Book`：封面、两遍构建目录、标题/段落/表格、`kv_table`、`gssap` 表格、`land_fig` 横向插图 |
| 结构图纸绘制 | `structcad.drawing`：`frame_sheet`、`axis_grid`、`View`、`draw_walls`、`draw_beams`、`draw_slabs`、`LabelPlacer`、`canvas_table`、`legend_frame` |
| GSCAD 建模 | `adapters/gscad/model.py` 的 `Model`（写 `gsgen_*.cmd` 并调用 `GsGen.exe`） |
| GSSAP 无头计算 | `adapters/gscad/compute.py`、`pipeline.py`、`results.py` |
| DWG → JSON | `adapters/autocad/dwg_extract.py`（`accoreconsole` + ezdxf；块属性在 `inserts[].attribs`） |
| 提权 UI 代理（Windows） | `adapters/uia_agent/`；`python -m structcad agent ping` |
| MCP 服务 | `python -m structcad mcp`（stdio，10 个工具，见 `README.md`） |

## 三、已知引擎限制（事实，不是规定）

- 板短边 ≤ 2.0 m 时 GSSAP 会停在 7% 弹 `nFreeDOF=0`；`Model.slab` 因此校验短边 > 2.05 m、顶点 ≤ 14（≥16 会堆损坏 `0xC0000374`）。
- GSSAP 退出码 `0xC0000409` 多为 `GSP分解失败 -20/-21`（相邻层墙/梁/板几何不自洽）；`model.RC_NOTES` 有释义。
- 崩溃后 `<prj>/Back` 会触发“工程恢复”对话框；`pipeline` 启动前会清掉它，`hidden_run` 对同一弹窗点击 >10 次判 `dialog_stuck`。
- `OK AXIS 0` 属正常；轴线只是辅助信息。
- 层 z 约定：第 k 层竖构件 `z∈[-h,0]`，`z=0` 的板是层顶（第 k+1 层楼面）；顶层单独给板或不给板。
- 34 层模型 GSSAP 约需 7~10 分钟，`run_gssap(timeout=...)` 可按层数取 600~1500 s。
- 非高完整性进程里 `ui("run")` 会返回 rc=5 且无输出；需用计划任务 `StructCadUiaAgent` 启动的代理。

## 四、参考（可选）

- `workflow/01～11`：某类结构竞赛交付物的经验笔记与常用版式标准（章节结构、图签字段、填充率、踩坑记录）。参考做法，不是必须遵循的流程。
- `templates/project/`：可运行示例（`project.json`、`data/`、`gen_*.py`、`qa_spec.json`、`run_all.py`）。
- `README.md`：完整 API、MCP 工具与适配器说明。
