# structcad-toolkit

**结构计算书自动化与 PDF 版面质检工具集** —— 面向广厦 GSCAD / GSSAP 等结构计算软件输出，
提供「文本解析 → 规范表格排版 → PDF 版面自动审计 → 计算新鲜度溯源 → MCP 工具服务」的一体化工具链。

A toolkit for Chinese structural calculation deliverables:

- **GSSAP parser** — turn fixed-width GBK text reports into structured JSON / ReportLab tables
  (key-value blocks, multi-row merged headers, stacked two-row records, `合计` total rows, modal blocks).
- **ReportLab CJK book builder** — A4/landscape engineering documents with running header/footer,
  cover, detailed TOC with dot leaders and real page numbers, kinsoku (禁则) handling, full-width tables.
- **PDF layout QA** — automated checks for text overlap/out-of-bounds, blank or low-text pages,
  page fill ratio, kinsoku violations, and TOC printed-vs-actual page mismatches. Optional drawing-sheet
  checks (`--sheet` / `qa_spec` `"sheet"`): border containment (`frame_overflow`), minimum font size
  (`font_small`, default 4.5pt) and title-block field presence (`titleblock`).
- **Quality layer (tables / drawings / layout)** — `Book.table` & `Book.kv_table` auto-stretch every
  table to the 476.2pt body width; `drawing.LabelPlacer` places callouts outside geometry with arrows
  and collision avoidance; `templates/project/` ships five generic generators (02/03/04/05/06) so new
  content gets the same table/drawing/layout standards without copying old project scripts.
  See [`workflow/10_quality_map.md`](workflow/10_quality_map.md).
- **Provenance / freshness gate** — `run_manifest.json` hashes the model files and the 9 core GSSAP
  outputs, and proves *both* the model (`.prj/.gsp` rebuilt after `since` with a new `gsgen_*.cmd`)
  and every output were produced *after* the modeling start time (`since`). `fresh_ok = outputs_ok
  and model_ok`; the QA gate re-verifies existence / non-empty / mtime / SHA-256, so stale outputs
  or an old model reused with a new compute can never pass.
- **MCP server** — exposes the above as Model Context Protocol tools (`pdf_audit`, `pdf_render`,
  `gssap_parse`, `docx_review`, `provenance_manifest`, `provenance_verify`, plus optional Windows
  adapters `uia_agent`, `gscad_compute`).
- **AI workflow standard** — `SKILL.md` + `workflow/01～09` encode the full "zero → review → submit"
  process (phases, drawing/layout rules, numeric QA gates, pitfalls catalogue) so an AI agent can run
  it without inventing typography; `templates/project/` is a runnable scaffold (`python run_all.py`).
- **Optional adapters** — an elevated Windows UI automation agent (for high-integrity CAD windows),
  a headless GSCAD compute pipeline (`sscad64 → NSSlab64 → GSSAP`) with a shipped `GsGen.exe` that
  borrows runtime DLLs from the local GSCAD install (no Visual Studio needed), and a headless
  AutoCAD DWG → DXF → JSON extractor.

> 本项目只包含工具代码，**不包含**任何商业软件（GSCAD / GSSAP / Revit / AutoCAD）的二进制或许可文件。
> 用户基础环境只需要：**广厦 GSCAD + Autodesk Revit + AutoCAD + Python**。

---

## 安装

```bash
git clone https://github.com/<your-name>/structcad-toolkit.git
cd structcad-toolkit
pip install -e .              # 或 pip install -r requirements.txt
pip install -e ".[cad]"       # 可选：AutoCAD DWG/DXF 提取需要 ezdxf
```

依赖：Python ≥ 3.9、`reportlab`、`pymupdf`、`python-docx`；Windows UI 适配器另需 `pillow`；
DWG 提取适配器另需 `ezdxf`。

中文字体：默认自动查找 Windows 的 `simhei.ttf / simsun.ttc / simfang.ttf / simkai.ttf`；
Linux / macOS 可通过环境变量 `STRUCTCAD_FONT_DIR=/path/to/fonts` 指定字体目录
（需包含同名 TTF，找不到时回退到 ReportLab 内置 CID 字体 `STSong-Light`）。

## 快速开始（CLI）

```bash
# 1) 审计 PDF 版面（互叠 / 空白页 / 填充率 / 标点禁则 / 目录页码）
python -m structcad audit out/02_计算书.pdf --toc 1
python -m structcad audit out/02_计算书.pdf --toc 1 --json > audit.json
# 图纸专项检查（不出图框 / 字号下限 / 图签字段）
python -m structcad audit out/04_施工图.pdf --sheet --min-font 4.5

# 2) 解析 GSSAP 文本输出为 JSON
python -m structcad parse examples/gssap_sample.txt -o sample.json

# 3) 渲染 PDF 页面 / 局部放大图
python -m structcad render out/02_计算书.pdf --pages 1,2 --dpi 110 --out renders
python -m structcad render out/02_计算书.pdf --pages 13 --dpi 170 --clip 0.14,0.10,0.48,0.36 --out renders

# 4) 提取 Word 审阅意见（文字 + 截图，按正文顺序）
python -m structcad docx review.docx --out review_out

# 5) 页面文字预览
python -m structcad outline out/02_计算书.pdf

# 6) 计算新鲜度：生成 / 复核 run_manifest.json（本轮重建模型 + 新算 GSSAP 的证据）
python -m structcad manifest C:\GSCAD\PRJ\T_Tower\Tower.prj --since 1766100000 --metrics metrics.json
python -m structcad verify C:\GSCAD\PRJ\T_Tower\run_manifest.json

# 7) 标准 QA 门禁（按 qa_spec.json 批量检查，可同时复核 provenance）
python -m structcad qa qa_spec.json

# 8) 启动 MCP stdio 服务
python -m structcad mcp

# 9) 运行可运行项目模板（生成计算书 + A2 图纸 + 门禁）
python templates/project/run_all.py
```

## AI 标准工作流（推荐用法）

安装好三款软件（广厦 GSCAD/GSSAP、Autodesk Revit、AutoCAD）+ Python 并 `pip install -e .` 后，
让 AI 代理按下面的固定流程执行即可，无需临场设计版式：

1. AI 读取 [`SKILL.md`](SKILL.md)（含 frontmatter 的 skill 定义，可直接作为 AI Skill 使用）与 `workflow/`；
2. Phase 0 环境自检：`python adapters/gscad/prepare_gsgen.py`（从本机 GSCAD 复制运行库到随附
   `GsGen.exe` 旁）、启动提权 UI 代理、确认许可；
3. 复制 `templates/project/` 为项目目录，用 `adapters/autocad/dwg_extract.py` 把赛题 DWG 转成
   `plan_raw.json`，再把图纸/地勘/模型参数整理进 `project.json`、`data/*.json`；
4. 按 Phase 0～7 执行：建模前记录 `since` → 用 GsGen 从零重建模型（新的 `gsgen_*.cmd`）→
   **本次重新运行 GSSAP**（结构红线全过 + `run_manifest.json` `fresh_ok=True`，即 `outputs_ok` 且
   `model_ok`）→ 依次生成 02/03/04/05/06/01 → 每件过 `python -m structcad qa qa_spec.json`
   → 170dpi 放大目检 → 修根因 → 重新生成；
5. 所有版式规则（版心 476.2pt、满宽表格、目录点线、禁则、图框/图签/轴网/箭头引注）与
   数值门禁（互叠 0、空白 0、低填充 0、禁则 0、目录页码 0 错误、provenance PASS）已内置，
   不依赖人工调参。

> 说明：仓库提供的是 **工具 + 标准 + 模板 + 门禁**。项目数据（图纸、地勘、模型、GSSAP 输出）
> 必须由 AI 从赛题资料中提取或由用户提供，且计算结果必须由本机**本次重新计算**得到；
> AI 不能凭空生成工程数据，也不能复用历史工程的输出。

### 质量复现：表格标准 / 图准确 / 排版规范

| 维度 | 自动保证（生成代码） | 机器门禁 |
| --- | --- | --- |
| 表格标准 | `Book.table` / `Book.kv_table` 自动满宽 476.2pt；`Book.gssap` 解析 GSSAP 文本为规范表（复合表头/合计行/自动缩字号/跨页重复表头）；`canvas_table` 表头灰底、换行、`²³` 切宋体 | 单测断言列宽和 = 476.2pt；版面 `audit` |
| 图准确 | `frame_sheet` / `axis_grid` / `wall_rects` / `draw_walls|beams|slabs` / `LabelPlacer`（文字外置 + 箭头避让 + 不白底盖图）/ `legend_frame` / `north` / `scalebar` / `inner_frame_rect` | `qa` 的 `sheet`：`frame_overflow=0`、`font_small=0`、`titleblock=[]`；`overlap=0` |
| 排版规范 | `report.Book` 两遍构建详细目录点线 + 真实页码、禁则补丁、页眉页脚、`land_fig`；补白规则 | `qa`：`overlap/offpage/blank/text_low/fill_low/kinsoku/toc/min_pages` |

逐项对照（标准 → 代码 → 门禁 → 模板示例）见 [`workflow/10_quality_map.md`](workflow/10_quality_map.md)；
[`templates/project/`](templates/project/) 提供 02～06 五个可运行通用模板（`gen_calc.py`、`gen_foundation.py`、`gen_sheet.py`、`gen_deepening.py`、`gen_questions.py`），只含通用骨架与示例数据，AI 只填本项目数据与文字。

### Python API 示例

```python
from structcad import report, gssap, audit

# 生成一份带目录、满宽表格、GSSAP 解析表格的 PDF
bk = report.Book("out/demo.pdf", title="示例计算书", header="示例工程  计算书")
bk.cover([("示例计算书", 24, report.HEI)], [("结构计算", 14, report.SONG)], "2026")
bk.h1("1  结构总信息")
bk.p("以下数据来自 GSSAP 输出，已自动整理为规范表格。")
with open("examples/gssap_sample.txt", "rb") as f:
    bk.gssap(f.read().decode("gbk", "replace"))
bk.build()

# 自动审计
res = audit.audit_all("out/demo.pdf", toc_pages=1)
print(audit.format_report(res))
```

完整可运行示例见 [`examples/make_demo.py`](examples/make_demo.py)。

### 新鲜度 / 溯源示例

```python
import time
from structcad import provenance

since = time.time()                      # 运行 GsGen 建模之前记录
# ... GsGen 从零重建 .prj/.gsp（产生新的 gsgen_*.cmd）...
# ... 运行 compute.run_gssap(prj) ...
man = provenance.create_manifest(prj, since=since, metrics=metrics)
# fresh_ok = outputs_ok and model_ok：旧模型只重跑计算会得到 model_ok=False
assert man["fresh_ok"], "输出或模型不是本轮产生的，禁止出图"

rep = provenance.verify_manifest(man["manifest_path"])
print(provenance.format_report(rep))     # provenance: PASS / FAIL
```

## MCP 工具服务

`python -m structcad mcp` 在 stdio 上实现 MCP（JSON-RPC 2.0，换行分隔），无需额外 SDK。
客户端配置示例（Trae / Cursor / Claude Desktop 等支持 stdio MCP 的环境）：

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
| `pdf_audit` | PDF 版面全套审计，返回 JSON（overlap / blank / fill / kinsoku / toc） | `pdf`, `toc_pages?`, `fill_low?` |
| `pdf_render` | 渲染页面或裁剪区域为 PNG；或仅列出页面文字预览 | `pdf`, `pages?`, `out_dir?`, `dpi?`, `clip?`, `outline_only?` |
| `gssap_parse` | 解析 GSSAP 定宽文本为结构化 JSON（标题/键值/表格/合计行） | `path`, `encoding?`, `keep_modesum?` |
| `docx_review` | 提取 `.docx` 审阅意见：段落顺序、内嵌图片、表格，并可导出图片 | `docx`, `out_dir?` |
| `uia_agent` | 可选：调用提权 Windows UI 自动化代理（点击/键盘/截图/启动进程等） | `op`, `url?` + 各 op 参数 |
| `gscad_compute` | 可选：对 `.prj` 运行无头 GSCAD 计算管线、收集指标，并以 `since` 生成 `run_manifest.json`；返回 `ok`（计算成功且 `fresh_ok`）、`fresh_ok`、`outputs_ok`、`model_ok`、`model`、`manifest` | `prj`, `timeout?`, `manifest_out?`, `since?`（建模前记录的 epoch/ISO；不传默认取调用时刻） |
| `provenance_manifest` | 生成 `run_manifest.json`：哈希模型文件与 9 个核心 GSSAP 输出，判定输出是否存在/非空/晚于 `since`，且 `.prj/.gsp` 晚于 `since` 并有新 `gsgen_*.cmd`（旧模型复用 → `fresh_ok=False`） | `prj`, `since?`, `out?`, `note?` |
| `provenance_verify` | 复核 `run_manifest.json`：schema `/2`、`fresh_ok`/`model_ok`、输出与模型仍存在、哈希未变、mtime ≥ `since`（拒绝旧结果/旧模型/事后替换） | `manifest` |

## 仓库结构

```
structcad-toolkit/
├─ SKILL.md                   # AI Skill 定义：8 阶段固定流程 + 5 道门禁 + 目检迭代环
├─ AGENTS.md                  # 给 AI 编码代理的仓库须知
├─ workflow/                  # 固定流程细则 01～10（建模/计算/计算书/基础/施工图/深化/思考题/门禁/踩坑/质量对照）
├─ templates/project/         # 可运行通用模板（project.json + data + gen_calc/foundation/sheet/deepening/questions + qa_spec + run_all）
├─ structcad/                 # 核心 Python 包（跨平台，仅依赖 Python + 三个 pip 包）
│  ├─ gssap.py                #   GSSAP 文本解析 + ReportLab 表格流式对象
│  ├─ report.py               #   ReportLab 中文文档构建器（Book / 目录点线 / 禁则补丁）
│  ├─ drawing.py              #   2D 结构绘图工具（图框/图签/轴网/墙梁板/LabelPlacer 避让引注/表格/图例）
│  ├─ audit.py                #   PDF 版面质检（overlap/blank/fill/kinsoku/toc + font/frame/titleblock 图纸检查）
│  ├─ qa.py                   #   标准 QA 门禁（按 spec 批量判定 PASS/FAIL，含 sheet 图纸检查与 provenance 复核）
│  ├─ provenance.py           #   计算新鲜度/溯源（run_manifest.json 生成与复核）
│  ├─ render.py               #   PDF 页面渲染与文字预览
│  ├─ docx_review.py          #   Word 审阅意见提取
│  ├─ mcp_server.py           #   MCP stdio 服务（8 个工具）
│  └─ __main__.py             #   命令行入口（audit/render/outline/parse/docx/qa/manifest/verify/mcp/agent）
├─ adapters/
│  ├─ uia_agent/              # Windows 提权 UI 自动化代理（HTTP 127.0.0.1:8765）
│  ├─ gscad/                  # 广厦 GSCAD 无头计算管线 + GsGen 客户端 + prepare_gsgen.py（运行库自举）
│  └─ autocad/                # AutoCAD accoreconsole 无头 DWG→DXF→JSON 提取（dwg_extract.py）
├─ examples/                  # 示例 GSSAP 文本与一键演示脚本
├─ tests/                     # 冒烟测试（unittest：解析/排版/审计/门禁/模板/MCP/溯源）
├─ pyproject.toml / requirements.txt
└─ LICENSE (MIT)
```

## 适配器（可选，Windows）

- **`adapters/uia_agent`**：以最高权限运行的计划任务 + 本地 HTTP 代理，解决 Windows UIPI
  下普通进程无法向高完整性窗口（GSCAD、GSSAP、Revit 等）发送点击/键盘的问题。
  提供 `windows / screenshot / click / drag / key / type / paste / focus / spawn / run / kill` 等操作。
  使用前在**管理员 PowerShell** 中运行：
  ```powershell
  .\adapters\uia_agent\ensure_agent.ps1
  ```
  然后 `python -m structcad agent ping` 或 `python -m structcad agent windows` 验证。
  详见 [`adapters/uia_agent/README.md`](adapters/uia_agent/README.md)。

- **`adapters/gscad`**：广厦 GSCAD 无头计算管线（`sscad64` 预处理 → `NSSlab64 /close` → `GSSap64 /c 1`，
  隐藏桌面运行、进度证据判定完成、确定性清理进程、结果指标采集）与 `GsGen` 建模命令客户端。
  需要本机安装正版广厦 GSCAD 并设置环境变量 `GSCAD_HOME`（默认 `C:\GSCAD`）。
  **无需 Visual Studio**：仓库随附由 `gsgen/*.cs` 编译好的 `gsgen/bin/GsGen.exe`，首次使用运行
  ```powershell
  python adapters\gscad\prepare_gsgen.py
  ```
  脚本会从本机 GSCAD 安装目录复制 `GsData64.dll` 与 `Microsoft.VC90.MFC\mfc90*.dll` 到 `GsGen.exe` 旁
  并打印 `READY`（仓库不随附 GSCAD DLL，`.gitignore` 已忽略这些 DLL）。
  详见 [`adapters/gscad/README.md`](adapters/gscad/README.md)。

- **`adapters/autocad`**：用本机 AutoCAD 的 `accoreconsole.exe` 无头把 `.dwg` 转为 `.dxf`，再用 `ezdxf`
  提取图层、文字、直线、多段线、圆、块参照为 `plan_raw.json`，供 AI 映射为轴网/墙/梁/板/房间数据。
  ```powershell
  pip install -e ".[cad]"
  python adapters\autocad\dwg_extract.py 平面图.dwg --out plan_raw.json --summary
  ```
  自动查找 `C:\Program Files\Autodesk\AutoCAD *\accoreconsole.exe`，也可用 `--acad-home` 或环境变量
  `AUTOCAD_HOME` 指定。详见 [`adapters/autocad/README.md`](adapters/autocad/README.md)。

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
| `STRUCTCAD_PRJ` | 激活许可时使用的 `.prj` | `GSCAD_HOME\PRJ` 下第一个 |
| `AUTOCAD_HOME` | AutoCAD 安装目录（`accoreconsole.exe` 所在） | 自动查找 `AutoCAD *` |

## 设计说明与已知限制

- **新鲜度是硬门禁**：`structcad.provenance`（schema `structcad-run-manifest/2`）以 `since`（建模开始时刻）为基准，
  同时检查：① 9 个核心 GSSAP 输出存在、非空、mtime 晚于 `since`（`outputs_ok`）；② `.prj/.gsp` 存在、非空、
  mtime 晚于 `since`，且至少有一个 `gsgen_*.cmd` 写于 `since` 之后（`model_ok`，证明本轮用 GsGen 重建了模型）。
  `fresh_ok = outputs_ok and model_ok`，并记录模型文件与输出的 SHA-256；`qa_spec.json` 配置
  `"provenance": {"manifest": "run_manifest.json"}` 后，QA 门禁会复核这些条件（旧版 `/1` 清单直接 FAIL）。
  这能阻止“旧模型 + 新计算”或复用旧输出，但**不能替代**正确的许可与真实的 GSCAD 运行——`fresh_ok=False`
  时应检查 `compute.license_state()`、`model_ok` 与计算日志并重跑。
- **`report.Book` 两遍构建**：第一遍生成带空页码的 PDF，再用 PyMuPDF 扫描各标题首次出现页，
  第二遍写入真实页码；因此目录页码与正文一致，但生成耗时为普通构建的两倍。
- **`gssap.py` 的列归属**按显示列宽（CJK=2、ASCII=1）最大重叠推断，适用于等宽文本报表；
  若上游改了报表格式，可能需要调整 `build_table` / `parse_gssap` 的启发式规则。
- **`audit.py` 的 overlap 检查**基于 PyMuPDF 的 span 包围盒，个别含全角括号/西文混排的标题
  可能产生“包围盒相交但视觉不相交”的误报，需结合 `pdf_render` 放大目检确认。
- **`audit_fill`** 以页面底部内容位置估算填充率，封面、目录等页面天然偏低，可按需设置阈值或排除。
- **`uia_agent`** 仅限 Windows，且以高权限运行——请仅在受信任的本机环境使用，不要把 8765 端口暴露到公网。
- **`adapters/gscad`** 依赖商业软件与许可，仓库不附带任何 GSCAD 二进制/DLL/许可文件
  （`GsGen.exe` 为本仓库源码编译产物，运行所需的 `GsData64.dll`/MFC DLL 由 `prepare_gsgen.py`
  从用户本机 GSCAD 复制）；`compute.ensure_license()` 中的云许可登录逻辑仅作示例，请按自己的许可方式调整。
- **`adapters/autocad`** 需要本机安装 AutoCAD 与 `ezdxf`；`accoreconsole` 以 `/l en-US` 启动，
  若本机语言包不同可改 `dwg_to_dxf()` 中的参数；提取结果是通用实体清单，图层→构件的语义映射
  仍需按 `workflow/01_modeling.md` 完成。
- 本工具链最初用于第九届全国大学生结构设计信息技术大赛（A 类）交付物制作，
  覆盖计算书、基础计算书、平法施工图、深化设计图与思考题解答的生成与质检。

## 许可

[MIT](LICENSE)
