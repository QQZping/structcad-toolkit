<div align="center">
  <img src="docs/assets/banner-zh.svg" alt="structcad-toolkit" width="100%">
  <br><br>
  <a href="README.en.md"><img src="https://img.shields.io/badge/Language-English-2563eb?style=for-the-badge" alt="English"></a>
  <img src="https://img.shields.io/badge/version-1.7.0-0ea5e9?style=for-the-badge" alt="version">
  <img src="https://img.shields.io/badge/Python-3.9%2B-3776ab?style=for-the-badge&logo=python&logoColor=white" alt="python">
  <img src="https://img.shields.io/badge/License-MIT-16a34a?style=for-the-badge" alt="license">
  <img src="https://img.shields.io/badge/MCP-10%20tools-7c3aed?style=for-the-badge" alt="mcp tools">
  <img src="https://img.shields.io/badge/Score-0--100-f59e0b?style=for-the-badge" alt="score">
  <img src="https://img.shields.io/github/actions/workflow/status/QQZping/structcad-toolkit/tests.yml?style=for-the-badge&label=CI" alt="CI">
  <br><br>
  <a href="#核心能力">核心能力</a> · <a href="#快速开始">快速开始</a> · <a href="#质量复现体系">质量体系</a> · <a href="#客观评分">客观评分</a> · <a href="#ai-标准工作流">工作流</a> · <a href="#mcp-服务">MCP</a> · <a href="#适配器">适配器</a> · <a href="#仓库结构">仓库结构</a>
</div>

<br>

**structcad-toolkit** 面向广厦 GSCAD / GSSAP 等结构计算软件的输出，提供从 GSSAP 文本解析、规范表格排版、施工图与深化图绘制、PDF 版面与图纸质量审计、计算新鲜度溯源、客观评分，到 MCP 工具服务的完整工具链，并提供交付物监理（`supervise`）与可选的经验参考（`workflow/`），用于检查生成文件的规格、版式、数据完整性与计算溯源。

> 本仓库仅包含工具代码与通用模板，**不包含**任何商业软件（GSCAD / GSSAP / Revit / AutoCAD）的二进制文件、动态链接库或许可文件。使用本工具的基础环境为：广厦 GSCAD、Autodesk Revit、AutoCAD 及 Python。

---

## 核心能力

<table>
<tr>
<td width="33%" valign="top">
<b>规范表格排版</b><br><br>
<sub><code>Book.table</code> / <code>Book.kv_table</code> / <code>Book.gssap</code> 自动把表格拉满版心 476.2pt：复合表头合并、合计行回填、灰底表头、跨页重复表头、字号自动缩放、<code>² ³</code> 字形回退。</sub>
</td>
<td width="33%" valign="top">
<b>图纸与避让引注</b><br><br>
<sub><code>frame_sheet</code> 标准图框与图签、<code>axis_grid</code> 三级尺寸轴网、墙体转角外延、梁板绘制、<code>LabelPlacer</code> 碰撞避让 + 箭头引注、图例、指北针、比例尺。</sub>
</td>
<td width="33%" valign="top">
<b>版面与图纸门禁</b><br><br>
<sub><code>audit</code> / <code>qa</code> 检查文字互叠、越界、空白页、低文字页、填充率、标点禁则、目录页码，以及图纸出框、最小字号、图签字段完整性。</sub>
</td>
</tr>
<tr>
<td width="33%" valign="top">
<b>计算新鲜度溯源</b><br><br>
<sub><code>provenance</code> 生成并复核 <code>run_manifest.json</code>（schema <code>/2</code>），证明模型与 9 个核心 GSSAP 输出均为本轮重建/重算产生，拒绝旧模型 + 新计算。</sub>
</td>
<td width="33%" valign="top">
<b>客观评分 0–100</b><br><br>
<sub><code>score</code> 以纯规则、确定性方式对交付物目录打分：完整性 20、版面 25、图纸 15、溯源 15、内容 15、结构 10，输出 A/B/C/D 等级，用于筛选生成结果。</sub>
</td>
<td width="33%" valign="top">
<b>交付物监理 supervise</b><br><br>
<sub><code>supervise</code> 一次汇总文件规格、版面/图纸、占位符与指标核对、计算溯源、客观评分；<code>SKILL.md</code> 是能力目录，<code>workflow/</code> 是可选参考笔记，<code>templates/project/</code> 提供可运行示例。</sub>
</td>
</tr>
</table>

**更多能力**

- **GSSAP 文本解析**：将定宽 GBK 报表解析为结构化 JSON 或 ReportLab 表格，支持键值块、多级表头合并、两行交错记录、`合计` 行回填与振型模态块处理。
- **中文文档构建**：`report.Book` 提供封面、两遍构建的详细目录（点线连续、真实页码）、页眉页脚、标点禁则补丁与横向图页。
- **MCP 工具服务**：以 stdio 方式实现 Model Context Protocol，提供 10 个工具，无需第三方 MCP SDK。
- **可选适配器**：Windows 提权 UI 自动化代理、广厦 GSCAD 无头计算管线（随附 `GsGen.exe`，运行库自举）、AutoCAD DWG 无头提取。

## 快速开始

### 环境要求与安装

基础环境：Python ≥ 3.9、广厦 GSCAD / GSSAP（正版授权）、Autodesk Revit、AutoCAD。中文字体默认自动查找 Windows 的 `simhei.ttf`、`simsun.ttc`、`simfang.ttf`、`simkai.ttf`；Linux / macOS 可通过环境变量 `STRUCTCAD_FONT_DIR` 指定字体目录（缺失时回退至 ReportLab 内置 CID 字体 `STSong-Light`）。

```bash
git clone https://github.com/<your-name>/structcad-toolkit.git
cd structcad-toolkit
pip install -e .                 # 或 pip install -r requirements.txt
pip install -e ".[cad]"          # 可选：AutoCAD DWG/DXF 提取（ezdxf）
pip install -e ".[uia]"          # 可选：Windows UI 自动化代理（pillow）
```

核心依赖：`reportlab`、`pymupdf`、`python-docx`。

### 命令行

```bash
# 1) PDF 版面审计（互叠 / 越界 / 空白页 / 填充率 / 标点禁则 / 目录页码）
python -m structcad audit out/02_计算书.pdf --toc 1
python -m structcad audit out/02_计算书.pdf --toc 1 --json > audit.json

# 2) 图纸专项检查（不出图框 / 字号下限 / 图签字段）
python -m structcad audit out/04_施工图.pdf --sheet --min-font 4.5

# 3) 解析 GSSAP 文本输出为 JSON
python -m structcad parse examples/gssap_sample.txt -o sample.json

# 4) 渲染 PDF 页面或局部放大图
python -m structcad render out/02_计算书.pdf --pages 1,2 --dpi 110 --out renders
python -m structcad render out/02_计算书.pdf --pages 13 --dpi 170 --clip 0.14,0.10,0.48,0.36 --out renders

# 5) 提取 Word 审阅意见（文字与截图，按正文顺序）
python -m structcad docx review.docx --out review_out

# 6) 页面文字预览
python -m structcad outline out/02_计算书.pdf

# 7) 计算新鲜度：生成与复核 run_manifest.json
python -m structcad manifest C:\GSCAD\PRJ\T_Tower\Tower.prj --since 1766100000 --metrics metrics.json
python -m structcad verify C:\GSCAD\PRJ\T_Tower\run_manifest.json

# 8) 标准 QA 门禁（按 qa_spec.json 批量检查，可同时复核 provenance）
python -m structcad qa qa_spec.json

# 9) 客观评分（0～100，纯规则确定性；可输出 JSON / Markdown 报告）
python -m structcad score out/
python -m structcad score out/ --json --out score.json --md score.md
python -m structcad score out/ --min-score 70

# 10) 交付物监理：文件规格 + 版面/图纸 + 文字碰撞 + 占位符 + 数据核对/溯源 + 计算溯源 + 评分
python -m structcad supervise out/ --spec qa_spec.json
python -m structcad supervise out/ --spec qa_spec.json --sources out,data,"C://GSCAD//PRJ//T9_ZP"
python -m structcad supervise out/ --json --out supervise.json

# 11) 启动 MCP stdio 服务
python -m structcad mcp

# 12) 运行通用项目模板（生成 02～06 五件 PDF 并执行检查）
python templates/project/run_all.py
```

### 示例代码

```python
from structcad import report, audit

bk = report.Book("out/demo.pdf", title="示例计算书", header="示例工程  计算书")
bk.cover([("示例计算书", 24, report.HEI)], [("结构计算", 14, report.SONG)], "2026")
bk.h1("1  结构总信息")
bk.p("以下数据来自 GSSAP 输出，已自动整理为规范表格。")
bk.kv_table([("结构形式", "剪力墙结构"), ("抗震设防烈度", "6 度（0.05g）")])
with open("examples/gssap_sample.txt", "rb") as f:
    bk.gssap(f.read().decode("gbk", "replace"))
bk.build()

res = audit.audit_all("out/demo.pdf", toc_pages=1)
print(audit.format_report(res))
```

完整示例见 [`examples/make_demo.py`](examples/make_demo.py)。

## 质量复现体系

本工具的目标是让**新项目的新内容**自动达到统一的质量标准，而非复现历史项目的文章或脚本。质量标准分为三个维度，均对应生成代码与机器门禁，逐项对照见 [`workflow/10_quality_map.md`](workflow/10_quality_map.md)。

| 维度 | 自动保证（生成代码） | 机器门禁 |
| --- | --- | --- |
| **表格标准** | `Book.table` / `Book.kv_table` 自动满宽 476.2pt；`Book.gssap` 解析 GSSAP 文本为规范表（复合表头、合计行、自动缩字号、跨页重复表头）；`canvas_table` 灰底表头、自动换行、`²³` 切宋体 | 单元测试断言列宽和为 476.2pt；版面审计 |
| **图准确** | `frame_sheet` 标准图框与图签；`axis_grid` 三级尺寸与错列轴号；`wall_rects` 转角外延；`draw_walls / draw_beams / draw_slabs`；`LabelPlacer` 碰撞避让与箭头引注；`legend_frame / north / scalebar`；`inner_frame_rect` 内框边界 | `qa` 的 `sheet` 检查：`frame_overflow = 0`、`font_small = 0`（默认 < 4.5pt）、`titleblock` 字段齐全；`overlap = 0` |
| **排版规范** | `report.Book` 两遍构建详细目录（点线连续、真实页码）、标点禁则补丁、页眉页脚、横向图页 | `qa`：`overlap / offpage / blank / text_low / fill_low / kinsoku / toc / min_pages` |

`templates/project/` 提供五个可运行通用模板，仅含骨架代码与示例数据：

| 模板 | 交付物 | 演示要点 |
| --- | --- | --- |
| `gen_calc.py` | 02 计算书 | 满宽键值表、GSSAP 表格化、横向图页、指标汇总表 |
| `gen_foundation.py` | 03 基础计算书 | 岩土层表、承台验算表、横向桩位布置图 |
| `gen_sheet.py` | 04 施工图（A2） | 结构设计总说明、墙柱平法平面、`LabelPlacer` 引注、墙柱表、图例 |
| `gen_deepening.py` | 05 深化设计图（A2） | 预制构件布置、节点引注、构件表、节点构造表 |
| `gen_questions.py` | 06 思考题解答 | 每题“分析过程 + 标准表 + 结论” |

## 客观评分

`python -m structcad score <dir>` 将交付物目录（`01_*.zip` 与 `02..06_*.pdf`，可附 `run_manifest.json`）换算为 0～100 分，用于横向筛选不同模型或不同轮次的生成结果。评分只依赖可测量事实，不使用 LLM 或主观判断，同一批文件重复评分结果一致。

| 维度 | 分值 | 评分内容 |
| --- | ---: | --- |
| 交付完整性 | 20 | 01～06 六件交付物存在、非空、ZIP 可读（01=3、02=4、03=3、04=4、05=3、06=3） |
| 版面规范 | 25 | 文字互叠 6、文字越界 3、空白页 4、低文字页 3、低填充页 4、标点禁则 2、目录页码 3 |
| 图纸规范 | 15 | A2/A1 图纸页：图元不出框 5、字号下限 4、图签字段 4、图面内容 2 |
| 计算溯源 | 15 | `run_manifest.json` 可读 3、schema `/2` 2、`fresh_ok` 且 `model_ok` 4、`verify_manifest` 4、`metrics` 2 |
| 内容标准 | 15 | 02 关键词/数值密度/目录/页数 5；03 关键词/页数 3；04 关键词/页数 3；05 关键词 2；06 题号/结论 2 |
| 文件与结构 | 10 | 文件命名 4、PDF 标题元数据 2、页数达标 2、01 模型包完整性 2 |

> **等级划分**：`A ≥ 85` · `B ≥ 70` · `C ≥ 60` · `D < 60`；默认通过阈值 60（`--min-score` 可调，低于阈值返回退出码 1）。

评分阈值、页数与关键词要求可通过 `--spec score_spec.json` 覆盖，完整扣分公式与配置示例见 [`workflow/11_scoring.md`](workflow/11_scoring.md)。

```json
{
  "min_pages": {"02": 40, "03": 12, "04": 7, "05": 4, "06": 8},
  "required_text": {"02": ["周期", "位移", "地震", "风", "超筋", "结论"]},
  "manifest": "run_manifest.json"
}
```

## 监理检查（supervise）与可选参考

`python -m structcad supervise out/ --spec qa_spec.json` 把各项只读检查汇总为一份报告，每项给出 `pass` / `warn` / `fail` / `skip` 与明细；它不修改文件，也不规定生成顺序：

| 检查项 | 查什么 | 对应工具 |
| --- | --- | --- |
| `files` 文件规格 | 01～06 是否齐全、`0X_*` 命名、空文件/损坏、PDF 可打开、ZIP 完整且含 README | `supervise` |
| `layout` 版面与图纸 | 文字互叠、出界、空白页、低文字页、低填充页、标点禁则、目录页码；图纸出框、字号、图签字段 | `audit` / `qa` |
| `collision` 文字与图元碰撞 | 文字压线（表格线/尺寸线/轴线/梁墙线穿过文字）、文字压在深色填充上（不可读）、文字压图片、文字之间轻微重叠（错位） | `audit.audit_collision` |
| `integrity` 内容完整性 | 占位/失败痕迹（TODO、待补充、占位、???、`nan`、`#REF!` 等）；计算书关键指标能否与本次 GSSAP 指标对上 | `supervise.scan_text` |
| `data` 数据一致性/溯源 | 指标核对（T1、总重力、周期比、总层数、层间位移角必须等于本次 GSSAP metrics）、同指标多处数值冲突、带单位数字与 `1/N` 位移角在 GSSAP 输出/`data/*.json` 中找不到（疑似编造） | `data_audit` |
| `provenance` 计算溯源 | 模型是否本轮重建（新 `gsgen_*.cmd`）、GSSAP 输出是否晚于 `since`、哈希是否变化 | `provenance` |
| `score` 客观评分 | 六维度 0–100 分与 A/B/C/D 等级 | `score` |

判定口径：任一检查 `fail` 则 `ok=false`；`warn` 只提示不阻断。默认严格：填充率 55%、仅封面/目录豁免、碰撞 0 容忍（不沿用 `qa_spec.json` 中放宽的阈值，`--no-strict` 可切回）；`--sources` 可显式指定数字溯源的源数据，默认自动取项目 `data/`、metrics 与 GSSAP 工程目录。

`SKILL.md` 是面向 AI 助手的能力目录（工具入口 + 已知引擎限制），不规定执行顺序。`workflow/` 是可选的经验笔记，记录某类交付物的章节结构、版式尺寸、图签字段与踩坑修复；`templates/project/` 提供 02～06 五个可运行示例：

| 文档 | 内容 |
| --- | --- |
| [`01_modeling.md`](workflow/01_modeling.md) | 资料解析、建模经验、参数与模型自检项 |
| [`02_compute.md`](workflow/02_compute.md) | 无头计算、完成证据、新鲜度溯源、结构指标参考、模型备份 |
| [`03_calc_book.md`](workflow/03_calc_book.md) | 计算书章节结构、版式规范、图表规则、补白策略 |
| [`04_foundation.md`](workflow/04_foundation.md) | 基础计算书正文与 A2 附图经验 |
| [`05_drawings.md`](workflow/05_drawings.md) | 施工图制图标准、标注避让算法与自检清单 |
| [`06_deepening.md`](workflow/06_deepening.md) | 深化设计图几何正确性、标注与自检清单 |
| [`07_questions.md`](workflow/07_questions.md) | 思考题答题框架与版式 |
| [`08_qa_gates.md`](workflow/08_qa_gates.md) | 自动检查项、目检清单与常见问题 |
| [`09_lessons_learned.md`](workflow/09_lessons_learned.md) | 常见问题目录（症状 → 根因 → 修法） |
| [`10_quality_map.md`](workflow/10_quality_map.md) | 质量项对照表（标准 → 代码 → 检查 → 模板） |
| [`11_scoring.md`](workflow/11_scoring.md) | 客观评分标准（六维度 0～100 分、扣分公式、等级阈值） |

## 计算新鲜度与溯源

`structcad.provenance` 记录并复核一次计算是否为本轮新产生（模型重建 + 输出重算），用于识别复用的旧模型或旧输出；以 schema `structcad-run-manifest/2` 生成 `run_manifest.json`：

- **输出新鲜度（`outputs_ok`）**：9 个核心 GSSAP 输出（`_结构信息.txt`、`_周期和地震作用.txt`、`_结构位移.txt`、`_水平力效应验算.txt`、`_超筋超限警告.txt`、`_梁柱坐标.txt`、`_调整后基本组合内力.txt`、`_墙柱底内力包络.txt`、`_gsp_design.db`）全部存在、非空，且修改时间晚于 `since`。
- **模型新鲜度（`model_ok`）**：`.prj`、`.gsp` 存在、非空且修改时间晚于 `since`，并且至少存在一个写于 `since` 之后的 `gsgen_*.cmd`。
- **综合结论**：`fresh_ok = outputs_ok and model_ok`；清单同时记录模型文件与输出的 SHA-256、指标与 QA 报告。
- **复核**：`verify_manifest` 检查 schema、`fresh_ok`、`model_ok`、文件存在性、非空、哈希一致性与时间戳；旧版 `/1` 清单直接判定失败。

```python
import time
from structcad import provenance

since = time.time()                      # 运行 GsGen 建模之前记录
# ... GsGen 从零重建 .prj/.gsp（产生新的 gsgen_*.cmd）...
# ... compute.run_gssap(prj) ...
man = provenance.create_manifest(prj, since=since, metrics=metrics)
assert man["fresh_ok"], "输出或模型不是本轮产生的"
rep = provenance.verify_manifest(man["manifest_path"])
print(provenance.format_report(rep))
```

在 `qa_spec.json` 顶层配置 `"provenance": {"manifest": "run_manifest.json"}` 后，QA 门禁会同时复核上述条件。

## MCP 服务

`python -m structcad mcp` 在标准输入输出上实现 MCP（JSON-RPC 2.0，换行分隔），无需额外 SDK。客户端配置示例：

```json
{
  "mcpServers": {
    "structcad": {
      "command": "python",
      "args": ["-m", "structcad", "mcp"],
      "cwd": "/path/to/structcad-toolkit"
    }
  }
}
```

| 工具 | 作用 | 主要参数 |
| --- | --- | --- |
| `pdf_audit` | PDF 版面审计（overlap / blank / fill / kinsoku / toc） | `pdf`, `toc_pages?`, `fill_low?`, `text_low_min?`, `ignore_low_pages?` |
| `pdf_render` | 渲染页面或裁剪区域为 PNG；或列出页面文字预览 | `pdf`, `pages?`, `out_dir?`, `tag?`, `dpi?`, `clip?`, `outline_only?` |
| `gssap_parse` | 解析 GSSAP 定宽文本为结构化 JSON | `path`, `encoding?`, `keep_modesum?` |
| `docx_review` | 提取 `.docx` 审阅意见、内嵌图片与表格 | `docx`, `out_dir?` |
| `uia_agent` | 调用提权 Windows UI 自动化代理 | `op`, `url?` 及各操作参数 |
| `gscad_compute` | 运行无头 GSCAD 计算管线，收集指标并以 `since` 生成 `run_manifest.json` | `prj`, `timeout?`, `manifest_out?`, `since?` |
| `provenance_manifest` | 生成 `run_manifest.json`，判定输出与模型是否均为本轮产生 | `prj`, `since?`, `out?`, `note?` |
| `provenance_verify` | 复核 `run_manifest.json` | `manifest` |
| `deliverable_score` | 对交付物目录做 0～100 客观评分，返回 JSON 报告 | `dir`, `spec?`, `manifest?`, `min_score?` |
| `deliverable_supervise` | 交付物监理：文件规格 + 版面/图纸 + 文字碰撞 + 占位符 + 数据核对/溯源 + 计算溯源 + 评分，返回逐项状态与明细 | `dir`, `spec?`, `base?`, `manifest?`, `metrics?`, `sources?`, `strict?`, `min_score?` |

## 仓库结构

```text
structcad-toolkit/
├─ SKILL.md                   # 能力目录：监理检查 + 基础工具 + 已知引擎限制（不规定流程）
├─ AGENTS.md                  # 仓库说明（目录、常用命令、约定）
├─ workflow/                  # 可选参考笔记 01～11（经验与版式标准）
├─ templates/project/         # 可运行通用模板（project.json、data/、gen_*.py、qa_spec.json、run_all.py）
├─ structcad/                 # 核心 Python 包
│  ├─ gssap.py                #   GSSAP 文本解析与 ReportLab 表格流
│  ├─ report.py               #   ReportLab 中文文档构建器（Book / 目录点线 / 禁则补丁）
│  ├─ drawing.py              #   2D 结构绘图工具（图框 / 轴网 / 墙梁板 / LabelPlacer / 表格 / 图例）
│  ├─ audit.py                #   PDF 版面与图纸质检（互叠/碰撞/空白/填充/禁则/目录/图框/字号/图签）
│  ├─ qa.py                   #   按 qa_spec.json 批量检查（版面 + sheet + provenance）
│  ├─ data_audit.py           #   数字一致性/溯源（指标核对、冲突、未溯源数字）
│  ├─ supervise.py            #   交付物监理（文件规格/版面/完整性/溯源/评分 汇总）
│  ├─ provenance.py           #   计算新鲜度与溯源
│  ├─ score.py                #   客观评分（六维度 0～100 分）
│  ├─ render.py               #   PDF 页面渲染与文字预览
│  ├─ docx_review.py          #   Word 审阅意见提取
│  ├─ mcp_server.py           #   MCP stdio 服务（10 个工具）
│  ├─ _fitz.py                #   PyMuPDF 导入封装
│  └─ __main__.py             #   命令行入口
├─ adapters/
│  ├─ uia_agent/              # Windows 提权 UI 自动化代理（HTTP 127.0.0.1:8765）
│  ├─ gscad/                  # 广厦 GSCAD 无头计算管线、GsGen 客户端与运行库自举脚本
│  └─ autocad/                # AutoCAD accoreconsole 无头 DWG→DXF→JSON 提取
├─ docs/assets/               # README 横幅等静态资源
├─ examples/                  # 示例 GSSAP 文本与一键演示脚本
├─ tests/                     # 单元测试（unittest）
├─ .github/workflows/tests.yml
├─ pyproject.toml / requirements.txt
├─ README.md / README.en.md
└─ LICENSE (MIT)
```

## 适配器

适配器均为 Windows 专用，与核心包解耦；未启用时核心 CLI 与 MCP 服务仍可正常使用。

### `adapters/uia_agent`

以最高权限运行的计划任务与本地 HTTP 代理，用于在 Windows UIPI 下操作高完整性窗口（GSCAD、GSSAP、Revit 等）。提供 `windows / screenshot / click / drag / key / type / paste / focus / spawn / run / kill / procs` 等操作。使用前在管理员 PowerShell 中执行：

```powershell
.\adapters\uia_agent\ensure_agent.ps1
python -m structcad agent ping
```

详见 [`adapters/uia_agent/README.md`](adapters/uia_agent/README.md)。

### `adapters/gscad`

广厦 GSCAD 无头计算管线（`sscad64` 预处理 → `NSSlab64 /close` → `GSSap64 /c 1`）、结果指标采集与 `GsGen` 建模客户端。需要本机安装正版广厦 GSCAD 并设置 `GSCAD_HOME`（默认 `C:\GSCAD`）。仓库随附由 `gsgen/*.cs` 编译的 `gsgen/bin/GsGen.exe`，无需 Visual Studio；首次使用执行：

```powershell
python adapters\gscad\prepare_gsgen.py
```

脚本会从本机 GSCAD 安装目录复制 `GsData64.dll` 与 `Microsoft.VC90.MFC\mfc90*.dll` 至 `GsGen.exe` 同目录并校验输出 `READY`。仓库不随附任何 GSCAD DLL。详见 [`adapters/gscad/README.md`](adapters/gscad/README.md)。

### `adapters/autocad`

通过本机 AutoCAD 的 `accoreconsole.exe` 将 DWG 无头转换为 DXF，再使用 `ezdxf` 提取图层、文字、直线、多段线、圆与块参照为 `plan_raw.json`：

```powershell
pip install -e ".[cad]"
python adapters\autocad\dwg_extract.py 平面图.dwg --out plan_raw.json --summary
```

自动查找 `C:\Program Files\Autodesk\AutoCAD *\accoreconsole.exe`，也可通过 `--acad-home` 或环境变量 `AUTOCAD_HOME` 指定。详见 [`adapters/autocad/README.md`](adapters/autocad/README.md)。

## 环境变量

| 变量 | 说明 | 默认值 |
| --- | --- | --- |
| `STRUCTCAD_FONT_DIR` | 中文字体目录（`simhei.ttf` 等） | 自动查找 `%WINDIR%\Fonts` 等 |
| `STRUCTCAD_WORK` | 适配器工作目录（日志、结果、截图） | `~/.structcad` |
| `STRUCTCAD_UIA_URL` | UI 代理地址 | `http://127.0.0.1:8765` |
| `STRUCTCAD_UIA_PORT` | UI 代理监听端口 | `8765` |
| `STRUCTCAD_UIA_TASK` | 计划任务名 | `StructCadUiaAgent` |
| `STRUCTCAD_PYTHON` | 提权代理使用的 Python | `sys.executable` / `pythonw.exe` |
| `GSCAD_HOME` | GSCAD 安装目录 | `C:\GSCAD` |
| `STRUCTCAD_GSGEN` | `GsGen.exe` 路径 | `adapters/gscad/gsgen/bin/GsGen.exe` |
| `STRUCTCAD_PRJ` | 激活许可时使用的 `.prj` | `GSCAD_HOME\PRJ` 下第一个 `.prj` |
| `AUTOCAD_HOME` | AutoCAD 安装目录（`accoreconsole.exe` 所在） | 自动查找 `AutoCAD *` |

## 测试

```bash
python -m unittest discover -s tests -v
python examples/make_demo.py
python templates/project/run_all.py
```

CI（[`.github/workflows/tests.yml`](.github/workflows/tests.yml)）在 `windows-latest` 与 `ubuntu-latest` 上对 Python 3.10、3.12 执行全量测试，安装命令为 `pip install -e ".[cad]"`。测试覆盖文本解析、文档构建与版面审计、图纸质量门禁、MCP 握手与工具调用、计算新鲜度与模型新鲜度、客观评分（空目录 0 分、溯源满分、模板输出与 CLI 退出码）、DXF 提取及模板全流程生成。

## 设计说明与已知限制

- **新鲜度门禁**：`provenance` 以 `since` 为基准，同时校验 9 个输出与模型文件（`.prj/.gsp` 及新建 `gsgen_*.cmd`），可阻止“旧模型 + 新计算”或复用旧输出；该机制不能替代有效的软件许可与真实的 GSCAD 运行。`fresh_ok=False` 时应检查 `compute.license_state()`、`model_ok` 与计算日志。
- **`report.Book` 两遍构建**：第一遍生成带空页码的 PDF，扫描标题实际页码后第二遍写入真实页码，生成耗时约为普通构建的两倍。
- **GSSAP 解析启发式**：列归属按显示列宽（CJK 计 2、ASCII 计 1）最大重叠推断，适用于等宽文本报表；上游报表格式变更时需调整 `gssap.py` 规则。
- **重叠检查误报**：`audit_overlap` 基于文本 span 包围盒，个别全角括号与西文混排标题可能产生包围盒相交但视觉不相交的误报，应结合 `render` 放大目检确认。
- **填充率**：`audit_fill` 以页面底部内容位置估算，封面、目录等天然稀疏页可在 `qa_spec.json` 中显式豁免。
- **UI 代理安全**：`uia_agent` 仅限 Windows 且以高权限运行，仅应在受信任的本机环境使用，不应将 8765 端口暴露到公网。
- **商业软件与许可**：`adapters/gscad` 依赖商业软件与授权，仓库不附带任何 GSCAD 二进制、DLL 或许可文件；`compute.ensure_license()` 中的云许可登录逻辑仅作示例。
- **AutoCAD 语言包**：`accoreconsole` 默认以 `/l en-US` 启动，若本机语言包不同需调整 `dwg_to_dxf()` 参数；提取结果为通用实体清单，图层到构件的语义映射需按 `workflow/01_modeling.md` 完成。

## 许可与合规

本项目基于 [MIT](LICENSE) 许可开源。

- 请遵守广厦软件及相关商业软件许可协议，不得将 GSCAD 的二进制文件、DLL 或授权文件提交到本仓库；
- 仓库随附的 `GsGen.exe` 为本仓库源码（`adapters/gscad/gsgen/*.cs`）的编译产物，运行所需运行库由用户从本机 GSCAD 复制；
- 本工具链最初用于第九届全国大学生结构设计信息技术大赛（A 类）交付物制作，覆盖计算书、基础计算书、平法施工图、深化设计图与思考题解答的生成与质检。

<div align="center">
<br>
<sub>MIT License · structcad-toolkit · 结构工程交付物自动化工具链</sub>
</div>
