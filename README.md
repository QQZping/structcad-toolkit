# structcad-toolkit

简体中文 | [English](README.en.md)

**面向结构工程计算书与施工图的自动化排版、质量门禁与可追溯计算工具集**

structcad-toolkit 面向广厦 GSCAD / GSSAP 等结构计算软件的输出，提供从 GSSAP 文本解析、规范表格排版、施工图与深化图绘制、PDF 版面与图纸质量审计、计算新鲜度溯源，到 MCP 工具服务的完整工具链，并将结构设计交付物的固定流程、版式标准与常见问题固化为可执行的 AI 工作流（SKILL + workflow + templates）。

> 本仓库仅包含工具代码与通用模板，**不包含**任何商业软件（GSCAD / GSSAP / Revit / AutoCAD）的二进制文件、动态链接库或许可文件。使用本工具的基础环境为：广厦 GSCAD、Autodesk Revit、AutoCAD 及 Python。

---

## 目录

- [功能特性](#功能特性)
- [环境要求与安装](#环境要求与安装)
- [快速开始](#快速开始)
- [质量复现体系](#质量复现体系)
- [AI 标准工作流](#ai-标准工作流)
- [计算新鲜度与溯源](#计算新鲜度与溯源)
- [MCP 服务](#mcp-服务)
- [仓库结构](#仓库结构)
- [适配器](#适配器)
- [环境变量](#环境变量)
- [测试](#测试)
- [设计说明与已知限制](#设计说明与已知限制)
- [许可与合规](#许可与合规)

---

## 功能特性

- **GSSAP 文本解析**：将定宽 GBK 报表解析为结构化 JSON 或 ReportLab 表格，支持键值块、多级表头合并、两行交错记录、`合计` 行回填与振型模态块处理。
- **规范表格排版**：`Book.table` / `Book.kv_table` 自动将表格拉伸至版心满宽（A4 为 476.2pt），统一灰底表头、网格线、跨页重复表头及 `² ³` 字形回退。
- **中文文档构建**：`report.Book` 提供封面、两遍构建的详细目录（点线连续、真实页码）、页眉页脚、标点禁则补丁与横向图页。
- **工程图纸绘制**：`drawing` 模块提供标准图框与图签、三级尺寸轴网、墙体转角外延、梁板绘制、碰撞避让引注（`LabelPlacer`）、图例、指北针、比例尺与图面表格。
- **PDF 版面与图纸质检**：`audit` / `qa` 检查文字互叠、越界、空白页、低文字页、页面填充率、标点禁则、目录页码，以及图纸图框越界、最小字号与图签字段完整性。
- **计算新鲜度与溯源**：`provenance` 生成并复核 `run_manifest.json`，证明模型（`.prj/.gsp` 与新建模命令）与 9 个核心 GSSAP 输出均产生于本次建模开始时刻之后。
- **MCP 工具服务**：以 stdio 方式实现 Model Context Protocol，提供 8 个工具，无需第三方 MCP SDK。
- **AI 工作流标准**：`SKILL.md` 与 `workflow/01～10` 固化从资料解析到交付提交的完整流程；`templates/project/` 提供 02～06 五类可运行通用模板。
- **可选适配器**：Windows 提权 UI 自动化代理、广厦 GSCAD 无头计算管线（随附 `GsGen.exe`，运行库自举）、AutoCAD DWG 无头提取。

## 环境要求与安装

基础环境：

- Python ≥ 3.9
- 广厦 GSCAD / GSSAP（正版授权，用于建模与计算）
- Autodesk Revit、AutoCAD（用于图纸与深化设计）
- 中文字体：默认自动查找 Windows 的 `simhei.ttf`、`simsun.ttc`、`simfang.ttf`、`simkai.ttf`；Linux / macOS 可通过环境变量 `STRUCTCAD_FONT_DIR` 指定字体目录（需包含同名 TTF，缺失时回退至 ReportLab 内置 CID 字体 `STSong-Light`）

安装：

```bash
git clone https://github.com/<your-name>/structcad-toolkit.git
cd structcad-toolkit
pip install -e .                 # 或 pip install -r requirements.txt
pip install -e ".[cad]"          # 可选：AutoCAD DWG/DXF 提取（ezdxf）
pip install -e ".[uia]"          # 可选：Windows UI 自动化代理（pillow）
```

核心依赖：`reportlab`、`pymupdf`、`python-docx`。

## 快速开始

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

# 9) 启动 MCP stdio 服务
python -m structcad mcp

# 10) 运行通用项目模板（生成 02～06 五件 PDF 并执行门禁）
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
| 表格标准 | `Book.table` / `Book.kv_table` 自动满宽 476.2pt；`Book.gssap` 解析 GSSAP 文本为规范表（复合表头、合计行、自动缩字号、跨页重复表头）；`canvas_table` 灰底表头、自动换行、`²³` 切宋体 | 单元测试断言列宽和为 476.2pt；版面审计 |
| 图准确 | `frame_sheet` 标准图框与图签；`axis_grid` 三级尺寸与错列轴号；`wall_rects` 转角外延；`draw_walls / draw_beams / draw_slabs`；`LabelPlacer` 碰撞避让与箭头引注；`legend_frame / north / scalebar`；`inner_frame_rect` 内框边界 | `qa` 的 `sheet` 检查：`frame_overflow = 0`、`font_small = 0`（默认 < 4.5pt）、`titleblock` 字段齐全；`overlap = 0` |
| 排版规范 | `report.Book` 两遍构建详细目录（点线连续、真实页码）、标点禁则补丁、页眉页脚、横向图页 | `qa`：`overlap / offpage / blank / text_low / fill_low / kinsoku / toc / min_pages` |

`templates/project/` 提供五个可运行通用模板，仅含骨架代码与示例数据：

| 模板 | 交付物 | 演示要点 |
| --- | --- | --- |
| `gen_calc.py` | 02 计算书 | 满宽键值表、GSSAP 表格化、横向图页、指标汇总表 |
| `gen_foundation.py` | 03 基础计算书 | 岩土层表、承台验算表、横向桩位布置图 |
| `gen_sheet.py` | 04 施工图（A2） | 结构设计总说明、墙柱平法平面、`LabelPlacer` 引注、墙柱表、图例 |
| `gen_deepening.py` | 05 深化设计图（A2） | 预制构件布置、节点引注、构件表、节点构造表 |
| `gen_questions.py` | 06 思考题解答 | 每题“分析过程 + 标准表 + 结论” |

## AI 标准工作流

安装三款基础软件与 Python 并安装本仓库后，AI 代理按 [`SKILL.md`](SKILL.md) 的 Phase 0～7 顺序执行：

1. **Phase 0 环境自检**：运行 `python adapters/gscad/prepare_gsgen.py` 从本机 GSCAD 复制 `GsGen.exe` 运行库；启动提权 UI 代理；确认软件许可；新建空项目目录（禁止复用旧工程脚本、中间数据与模型）。
2. **Phase 1 资料解析**：用 `adapters/autocad/dwg_extract.py` 将赛题 DWG 无头转换为 DXF 并提取图层、文字、线、多段线、块参照，整理为 `project.json` 与 `data/*.json`。
3. **Phase 2 建模**：记录建模开始时刻 `since`，使用 `adapters/gscad/model.py` 与 `GsGen.exe` 从零生成 `.prj/.gsp` 及新的 `gsgen_*.cmd`。
4. **Phase 3 计算与溯源**：运行无头 GSSAP 计算，生成 `run_manifest.json`；`fresh_ok = outputs_ok and model_ok` 必须为 `True`，并满足结构红线（位移角、周期比、剪重比、刚重比、刚度比、轴压比、超筋超限警告为 0）。
5. **Phase 4 交付物生成**：基于通用模板与标准函数依次生成 02～06 与 01 模型备份 ZIP。
6. **Phase 5 自动门禁**：执行 `python -m structcad qa qa_spec.json`，覆盖版面检查、图纸 `sheet` 检查与 `provenance` 溯源复核。
7. **Phase 6 目检迭代**：以 170dpi 渲染放大图进行视觉复核，按根因修改生成脚本并重新生成。
8. **Phase 7 打包提交**：核对命名、页数、张数与提交范围。

流程细则位于 `workflow/`：

| 文档 | 内容 |
| --- | --- |
| `01_modeling.md` | 资料解析、建模标准、参数与模型自检 |
| `02_compute.md` | 无头计算、完成证据、新鲜度溯源、结构红线、模型备份 |
| `03_calc_book.md` | 计算书章节结构、版式规范、图表规则、补白策略 |
| `04_foundation.md` | 基础计算书正文与 A2 附图标准 |
| `05_drawings.md` | 施工图制图标准、标注避让算法与自检清单 |
| `06_deepening.md` | 深化设计图几何正确性、标注与自检清单 |
| `07_questions.md` | 思考题答题框架与版式 |
| `08_qa_gates.md` | 自动门禁、目检清单与迭代环 |
| `09_lessons_learned.md` | 常见问题目录（症状 → 根因 → 修法） |
| `10_quality_map.md` | 质量复现对照表（标准 → 代码 → 门禁 → 模板） |

## 计算新鲜度与溯源

每次交付必须由本机从零重建模型并重新运行 GSSAP，不得复用历史模型或历史输出。`structcad.provenance` 以 schema `structcad-run-manifest/2` 生成 `run_manifest.json`：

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
assert man["fresh_ok"], "输出或模型不是本轮产生的，禁止出图"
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

## 仓库结构

```text
structcad-toolkit/
├─ SKILL.md                   # AI Skill 定义：Phase 0～7 固定流程、质量红线与禁止事项
├─ AGENTS.md                  # 面向 AI 编码代理的仓库须知
├─ workflow/                  # 流程细则 01～10
├─ templates/project/         # 可运行通用模板（project.json、data/、gen_*.py、qa_spec.json、run_all.py）
├─ structcad/                 # 核心 Python 包
│  ├─ gssap.py                #   GSSAP 文本解析与 ReportLab 表格流
│  ├─ report.py               #   ReportLab 中文文档构建器（Book / 目录点线 / 禁则补丁）
│  ├─ drawing.py              #   2D 结构绘图工具（图框 / 轴网 / 墙梁板 / LabelPlacer / 表格 / 图例）
│  ├─ audit.py                #   PDF 版面与图纸质检
│  ├─ qa.py                   #   标准 QA 门禁（版面 + sheet + provenance）
│  ├─ provenance.py           #   计算新鲜度与溯源
│  ├─ render.py               #   PDF 页面渲染与文字预览
│  ├─ docx_review.py          #   Word 审阅意见提取
│  ├─ mcp_server.py           #   MCP stdio 服务（8 个工具）
│  ├─ _fitz.py                #   PyMuPDF 导入封装
│  └─ __main__.py             #   命令行入口
├─ adapters/
│  ├─ uia_agent/              # Windows 提权 UI 自动化代理（HTTP 127.0.0.1:8765）
│  ├─ gscad/                  # 广厦 GSCAD 无头计算管线、GsGen 客户端与运行库自举脚本
│  └─ autocad/                # AutoCAD accoreconsole 无头 DWG→DXF→JSON 提取
├─ examples/                  # 示例 GSSAP 文本与一键演示脚本
├─ tests/                     # 冒烟测试（unittest）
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

CI（`.github/workflows/tests.yml`）在 `windows-latest` 与 `ubuntu-latest` 上对 Python 3.10、3.12 执行全量测试，安装命令为 `pip install -e ".[cad]"`。测试覆盖文本解析、文档构建与版面审计、图纸质量门禁、MCP 握手与工具调用、计算新鲜度与模型新鲜度、DXF 提取及模板全流程生成。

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
