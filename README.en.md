# structcad-toolkit

[简体中文](README.md) | English

**An automated typesetting, quality-gating and provenance toolkit for structural calculation reports and construction drawings**

structcad-toolkit targets the output of structural analysis software such as Glodon GSCAD / GSSAP. It provides an integrated toolchain covering GSSAP text parsing, standard table typesetting, construction and prefabrication drawing generation, PDF layout and drawing quality auditing, computation provenance verification, and an MCP tool server. It also codifies the fixed workflow, layout standards and common pitfalls of structural design deliverables into an executable AI workflow (SKILL + workflow + templates).

> This repository contains tool code and generic templates only. It does **not** include any binaries, dynamic-link libraries or license files of commercial software (GSCAD / GSSAP / Revit / AutoCAD). The base environment required to use this toolkit is: GSCAD, Autodesk Revit, AutoCAD and Python.

---

## Table of Contents

- [Features](#features)
- [Requirements and Installation](#requirements-and-installation)
- [Quick Start](#quick-start)
- [Quality Reproduction System](#quality-reproduction-system)
- [Standard AI Workflow](#standard-ai-workflow)
- [Computation Provenance](#computation-provenance)
- [MCP Server](#mcp-server)
- [Repository Structure](#repository-structure)
- [Adapters](#adapters)
- [Environment Variables](#environment-variables)
- [Testing](#testing)
- [Design Notes and Known Limitations](#design-notes-and-known-limitations)
- [License and Compliance](#license-and-compliance)

---

## Features

- **GSSAP text parser** — converts fixed-width GBK reports into structured JSON or ReportLab tables, supporting key-value blocks, merged multi-level headers, stacked two-row records, `合计` total rows and modal blocks.
- **Standard table typesetting** — `Book.table` and `Book.kv_table` automatically stretch tables to the full body width (476.2pt on A4), with gray headers, grid lines, repeated header rows across pages and automatic glyph fallback for `² ³`.
- **CJK document builder** — `report.Book` provides covers, a two-pass detailed table of contents (continuous dot leaders with real page numbers), running headers and footers, kinsoku punctuation handling and landscape figure pages.
- **Engineering drawing toolkit** — the `drawing` module provides standard frames and title blocks, three-level dimensioned axis grids, junction-aware wall rendering, beam and slab drawing, collision-aware callout placement (`LabelPlacer`), legends, north arrows, scale bars and sheet tables.
- **PDF layout and drawing QA** — `audit` and `qa` check text overlap, out-of-bounds objects, blank or low-text pages, page fill ratio, kinsoku violations and TOC page numbers, as well as drawing-sheet border containment, minimum font size and title-block completeness.
- **Computation provenance** — `provenance` creates and verifies `run_manifest.json`, proving that both the model (`.prj/.gsp` and a newly written modeling command) and the 9 core GSSAP outputs were produced after the modeling start time.
- **MCP server** — implements the Model Context Protocol over stdio with 8 tools and no third-party MCP SDK dependency.
- **AI workflow standard** — `SKILL.md` and `workflow/01–10` codify the complete process from data extraction to delivery; `templates/project/` provides five runnable generic templates for deliverables 02–06.
- **Optional adapters** — an elevated Windows UI automation agent, a headless GSCAD compute pipeline (with a shipped `GsGen.exe` that bootstraps its runtime from the local GSCAD installation), and a headless AutoCAD DWG extractor.

## Requirements and Installation

Base environment:

- Python ≥ 3.9
- GSCAD / GSSAP (licensed, for modeling and analysis)
- Autodesk Revit and AutoCAD (for drawings and prefabrication detailing)
- CJK fonts: Windows `simhei.ttf`, `simsun.ttc`, `simfang.ttf` and `simkai.ttf` are located automatically. On Linux / macOS, set `STRUCTCAD_FONT_DIR` to a directory containing the same TTF files; otherwise ReportLab falls back to the built-in CID font `STSong-Light`.

Installation:

```bash
git clone https://github.com/<your-name>/structcad-toolkit.git
cd structcad-toolkit
pip install -e .                 # or pip install -r requirements.txt
pip install -e ".[cad]"          # optional: AutoCAD DWG/DXF extraction (ezdxf)
pip install -e ".[uia]"          # optional: Windows UI automation agent (pillow)
```

Core dependencies: `reportlab`, `pymupdf`, `python-docx`.

## Quick Start

### Command Line

```bash
# 1) Audit PDF layout (overlap / out-of-bounds / blank pages / fill / kinsoku / TOC)
python -m structcad audit out/02_计算书.pdf --toc 1
python -m structcad audit out/02_计算书.pdf --toc 1 --json > audit.json

# 2) Drawing-sheet checks (border containment / minimum font size / title block)
python -m structcad audit out/04_施工图.pdf --sheet --min-font 4.5

# 3) Parse GSSAP text output to JSON
python -m structcad parse examples/gssap_sample.txt -o sample.json

# 4) Render PDF pages or clipped regions
python -m structcad render out/02_计算书.pdf --pages 1,2 --dpi 110 --out renders
python -m structcad render out/02_计算书.pdf --pages 13 --dpi 170 --clip 0.14,0.10,0.48,0.36 --out renders

# 5) Extract Word review comments (text and images in document order)
python -m structcad docx review.docx --out review_out

# 6) Preview page text
python -m structcad outline out/02_计算书.pdf

# 7) Create and verify run_manifest.json (computation provenance)
python -m structcad manifest C:\GSCAD\PRJ\T_Tower\Tower.prj --since 1766100000 --metrics metrics.json
python -m structcad verify C:\GSCAD\PRJ\T_Tower\run_manifest.json

# 8) Standard QA gate (batch checks from qa_spec.json, optional provenance verification)
python -m structcad qa qa_spec.json

# 9) Start the MCP stdio server
python -m structcad mcp

# 10) Run the generic project template (generates deliverables 02–06 and runs the QA gate)
python templates/project/run_all.py
```

### Example

```python
from structcad import report, audit

bk = report.Book("out/demo.pdf", title="Demo Calculation Book", header="Demo Project  Calculation Book")
bk.cover([("Calculation Book", 24, report.HEI)], [("Structural Analysis", 14, report.SONG)], "2026")
bk.h1("1  General Structural Information")
bk.p("The following data is parsed from GSSAP output and typeset as standard tables.")
bk.kv_table([("Structural system", "Shear wall"), ("Seismic intensity", "6 (0.05g)")])
with open("examples/gssap_sample.txt", "rb") as f:
    bk.gssap(f.read().decode("gbk", "replace"))
bk.build()

res = audit.audit_all("out/demo.pdf", toc_pages=1)
print(audit.format_report(res))
```

A complete runnable example is provided in [`examples/make_demo.py`](examples/make_demo.py).

## Quality Reproduction System

The goal of this toolkit is to ensure that **new content in a new project** automatically meets a uniform quality standard, rather than reproducing historical articles or scripts. Quality is divided into three dimensions, each backed by generation code and machine-enforced gates. A clause-by-clause mapping is provided in [`workflow/10_quality_map.md`](workflow/10_quality_map.md).

| Dimension | Guaranteed by generation code | Machine-enforced gate |
| --- | --- | --- |
| Table standards | `Book.table` / `Book.kv_table` stretch to the full 476.2pt body width; `Book.gssap` converts GSSAP text into standard tables (merged headers, total rows, auto font scaling, repeated headers); `canvas_table` provides gray headers, wrapping and `²³` glyph fallback | Unit test asserts column widths sum to 476.2pt; layout audit |
| Drawing accuracy | `frame_sheet` standard frame and title block; `axis_grid` three-level dimensions and staggered bubbles; `wall_rects` junction extension; `draw_walls / draw_beams / draw_slabs`; `LabelPlacer` collision-aware arrow callouts; `legend_frame / north / scalebar`; `inner_frame_rect` border | `qa` `sheet` checks: `frame_overflow = 0`, `font_small = 0` (default < 4.5pt), complete `titleblock` fields; `overlap = 0` |
| Layout standards | `report.Book` two-pass detailed TOC (continuous dot leaders, real page numbers), kinsoku patch, headers and footers, landscape figure pages | `qa`: `overlap / offpage / blank / text_low / fill_low / kinsoku / toc / min_pages` |

`templates/project/` provides five runnable generic templates containing only skeleton code and sample data:

| Template | Deliverable | Demonstrated standards |
| --- | --- | --- |
| `gen_calc.py` | 02 Calculation book | Full-width key-value tables, GSSAP table conversion, landscape figure page, indicator summary table |
| `gen_foundation.py` | 03 Foundation calculation book | Soil layer table, pile cap verification table, landscape pile layout figure |
| `gen_sheet.py` | 04 Construction drawings (A2) | General notes, wall/column plan, `LabelPlacer` callouts, wall-column schedule, legend |
| `gen_deepening.py` | 05 Prefabrication drawings (A2) | Precast component layout, joint callouts, component schedule, joint detail table |
| `gen_questions.py` | 06 Question answers | Analysis process + standard tables + conclusion for each question |

## Standard AI Workflow

After installing the three base applications, Python and this repository, an AI agent follows Phase 0–7 in [`SKILL.md`](SKILL.md):

1. **Phase 0 — Environment check**: run `python adapters/gscad/prepare_gsgen.py` to copy the GsGen runtime from the local GSCAD installation; start the elevated UI agent; confirm software licenses; create an empty project directory (do not reuse scripts, intermediate data or models from other projects).
2. **Phase 1 — Data extraction**: use `adapters/autocad/dwg_extract.py` to convert project DWG files to DXF headlessly and extract layers, texts, lines, polylines and block references into `project.json` and `data/*.json`.
3. **Phase 2 — Modeling**: record the modeling start time `since`, then use `adapters/gscad/model.py` and `GsGen.exe` to build `.prj/.gsp` from scratch and write a new `gsgen_*.cmd`.
4. **Phase 3 — Analysis and provenance**: run the headless GSSAP pipeline and create `run_manifest.json`; `fresh_ok = outputs_ok and model_ok` must be `True`, and structural limits must be satisfied (drift ratio, period ratio, shear-weight ratio, stiffness-to-weight ratio, stiffness ratio, axial compression ratio, zero rebar/warning items).
5. **Phase 4 — Deliverable generation**: generate deliverables 02–06 and the 01 model backup ZIP from the generic templates and standard functions.
6. **Phase 5 — Automated gate**: run `python -m structcad qa qa_spec.json`, covering layout checks, drawing `sheet` checks and `provenance` verification.
7. **Phase 6 — Visual review loop**: render enlarged 170dpi images, inspect visually, fix root causes in the generation scripts and regenerate.
8. **Phase 7 — Packaging and submission**: verify file names, page counts, sheet counts and submission scope.

Workflow documents in `workflow/`:

| Document | Content |
| --- | --- |
| `01_modeling.md` | Data extraction, modeling standards, parameters and model self-check |
| `02_compute.md` | Headless analysis, completion evidence, provenance, structural limits, model backup |
| `03_calc_book.md` | Calculation book chapters, layout standards, figure/table rules, page-fill strategy |
| `04_foundation.md` | Foundation calculation book and A2 attached drawing standards |
| `05_drawings.md` | Construction drawing standards, callout placement algorithm and checklist |
| `06_deepening.md` | Prefabrication drawing geometry, callout rules and checklist |
| `07_questions.md` | Question answering framework and layout |
| `08_qa_gates.md` | Automated gates, visual checklist and iteration loop |
| `09_lessons_learned.md` | Pitfall catalogue (symptom → root cause → fix) |
| `10_quality_map.md` | Quality reproduction map (standard → code → gate → template) |

## Computation Provenance

Every delivery must rebuild the model from scratch and rerun GSSAP on the local machine; historical models or outputs must not be reused. `structcad.provenance` writes `run_manifest.json` using schema `structcad-run-manifest/2`:

- **Output freshness (`outputs_ok`)**: all 9 core GSSAP outputs (`_结构信息.txt`, `_周期和地震作用.txt`, `_结构位移.txt`, `_水平力效应验算.txt`, `_超筋超限警告.txt`, `_梁柱坐标.txt`, `_调整后基本组合内力.txt`, `_墙柱底内力包络.txt`, `_gsp_design.db`) exist, are non-empty and have modification times later than `since`.
- **Model freshness (`model_ok`)**: `.prj` and `.gsp` exist, are non-empty and were modified after `since`, and at least one `gsgen_*.cmd` was written after `since`.
- **Combined result**: `fresh_ok = outputs_ok and model_ok`; the manifest also records SHA-256 hashes of model files and outputs, metrics and the QA report.
- **Verification**: `verify_manifest` checks the schema, `fresh_ok`, `model_ok`, file existence, non-emptiness, hash consistency and timestamps; legacy `/1` manifests are rejected.

```python
import time
from structcad import provenance

since = time.time()                      # record BEFORE running GsGen modeling
# ... rebuild .prj/.gsp from scratch with GsGen (writes a new gsgen_*.cmd) ...
# ... compute.run_gssap(prj) ...
man = provenance.create_manifest(prj, since=since, metrics=metrics)
assert man["fresh_ok"], "Outputs or model were not produced in this run"
rep = provenance.verify_manifest(man["manifest_path"])
print(provenance.format_report(rep))
```

When the top-level field `"provenance": {"manifest": "run_manifest.json"}` is configured in `qa_spec.json`, the QA gate verifies these conditions as well.

## MCP Server

`python -m structcad mcp` implements MCP over stdio (JSON-RPC 2.0, newline-delimited) without any additional SDK. Client configuration example:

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

| Tool | Purpose | Main parameters |
| --- | --- | --- |
| `pdf_audit` | PDF layout audit (overlap / blank / fill / kinsoku / toc) | `pdf`, `toc_pages?`, `fill_low?`, `text_low_min?`, `ignore_low_pages?` |
| `pdf_render` | Render pages or clipped regions to PNG, or list page text outlines | `pdf`, `pages?`, `out_dir?`, `tag?`, `dpi?`, `clip?`, `outline_only?` |
| `gssap_parse` | Parse fixed-width GSSAP text into structured JSON | `path`, `encoding?`, `keep_modesum?` |
| `docx_review` | Extract review comments, inline images and tables from a `.docx` | `docx`, `out_dir?` |
| `uia_agent` | Call the elevated Windows UI automation agent | `op`, `url?` and operation-specific parameters |
| `gscad_compute` | Run the headless GSCAD pipeline, collect metrics and create `run_manifest.json` with `since` | `prj`, `timeout?`, `manifest_out?`, `since?` |
| `provenance_manifest` | Create `run_manifest.json` and check whether outputs and model were produced in this run | `prj`, `since?`, `out?`, `note?` |
| `provenance_verify` | Verify `run_manifest.json` | `manifest` |

## Repository Structure

```text
structcad-toolkit/
├─ SKILL.md                   # AI skill definition: Phase 0–7 workflow, quality limits, prohibitions
├─ AGENTS.md                  # Repository instructions for AI coding agents
├─ workflow/                  # Workflow documents 01–10
├─ templates/project/         # Runnable generic templates (project.json, data/, gen_*.py, qa_spec.json, run_all.py)
├─ structcad/                 # Core Python package
│  ├─ gssap.py                #   GSSAP text parser and ReportLab table flows
│  ├─ report.py               #   ReportLab CJK document builder (Book / TOC dot leaders / kinsoku patch)
│  ├─ drawing.py              #   2D structural drawing toolkit (frame / axes / walls / LabelPlacer / tables / legend)
│  ├─ audit.py                #   PDF layout and drawing-sheet QA
│  ├─ qa.py                   #   Standard QA gate (layout + sheet + provenance)
│  ├─ provenance.py           #   Computation provenance and freshness checks
│  ├─ render.py               #   PDF page rendering and text preview
│  ├─ docx_review.py          #   Word review comment extraction
│  ├─ mcp_server.py           #   MCP stdio server (8 tools)
│  ├─ _fitz.py                #   PyMuPDF import wrapper
│  └─ __main__.py             #   Command-line entry point
├─ adapters/
│  ├─ uia_agent/              # Elevated Windows UI automation agent (HTTP 127.0.0.1:8765)
│  ├─ gscad/                  # Headless GSCAD pipeline, GsGen client and runtime bootstrap script
│  └─ autocad/                # Headless AutoCAD accoreconsole DWG→DXF→JSON extractor
├─ examples/                  # Sample GSSAP text and demo script
├─ tests/                     # Smoke tests (unittest)
├─ .github/workflows/tests.yml
├─ pyproject.toml / requirements.txt
├─ README.md / README.en.md
└─ LICENSE (MIT)
```

## Adapters

All adapters are Windows-only and decoupled from the core package; when disabled, the core CLI and MCP server remain fully functional.

### `adapters/uia_agent`

A highest-privilege scheduled task and local HTTP agent used to operate high-integrity windows (GSCAD, GSSAP, Revit, etc.) under Windows UIPI. Supported operations include `windows / screenshot / click / drag / key / type / paste / focus / spawn / run / kill / procs`. Run the following in an administrator PowerShell before first use:

```powershell
.\adapters\uia_agent\ensure_agent.ps1
python -m structcad agent ping
```

See [`adapters/uia_agent/README.md`](adapters/uia_agent/README.md) for details.

### `adapters/gscad`

The headless GSCAD compute pipeline (`sscad64` preprocess → `NSSlab64 /close` → `GSSap64 /c 1`), result metric collection and the `GsGen` modeling client. A licensed local GSCAD installation is required, with `GSCAD_HOME` set (default `C:\GSCAD`). The repository ships `gsgen/bin/GsGen.exe` compiled from `gsgen/*.cs`; Visual Studio is not required. On first use, run:

```powershell
python adapters\gscad\prepare_gsgen.py
```

The script copies `GsData64.dll` and `Microsoft.VC90.MFC\mfc90*.dll` from the local GSCAD installation next to `GsGen.exe` and verifies the `READY` banner. No GSCAD DLL is distributed with the repository. See [`adapters/gscad/README.md`](adapters/gscad/README.md) for details.

### `adapters/autocad`

Converts DWG to DXF headlessly through the locally installed AutoCAD `accoreconsole.exe`, then uses `ezdxf` to extract layers, texts, lines, polylines, circles and block references into `plan_raw.json`:

```powershell
pip install -e ".[cad]"
python adapters\autocad\dwg_extract.py plan.dwg --out plan_raw.json --summary
```

`C:\Program Files\Autodesk\AutoCAD *\accoreconsole.exe` is located automatically; it can also be specified with `--acad-home` or the `AUTOCAD_HOME` environment variable. See [`adapters/autocad/README.md`](adapters/autocad/README.md) for details.

## Environment Variables

| Variable | Description | Default |
| --- | --- | --- |
| `STRUCTCAD_FONT_DIR` | CJK font directory (`simhei.ttf`, etc.) | Auto-detected (`%WINDIR%\Fonts`, etc.) |
| `STRUCTCAD_WORK` | Adapter working directory (logs, results, screenshots) | `~/.structcad` |
| `STRUCTCAD_UIA_URL` | UI agent URL | `http://127.0.0.1:8765` |
| `STRUCTCAD_UIA_PORT` | UI agent listen port | `8765` |
| `STRUCTCAD_UIA_TASK` | Scheduled task name | `StructCadUiaAgent` |
| `STRUCTCAD_PYTHON` | Python interpreter used by the elevated agent | `sys.executable` / `pythonw.exe` |
| `GSCAD_HOME` | GSCAD installation directory | `C:\GSCAD` |
| `STRUCTCAD_GSGEN` | Path to `GsGen.exe` | `adapters/gscad/gsgen/bin/GsGen.exe` |
| `STRUCTCAD_PRJ` | `.prj` used when activating the license | First `.prj` under `GSCAD_HOME\PRJ` |
| `AUTOCAD_HOME` | AutoCAD installation directory (`accoreconsole.exe`) | Auto-detected `AutoCAD *` |

## Testing

```bash
python -m unittest discover -s tests -v
python examples/make_demo.py
python templates/project/run_all.py
```

CI (`.github/workflows/tests.yml`) runs the full test suite on `windows-latest` and `ubuntu-latest` with Python 3.10 and 3.12, installing via `pip install -e ".[cad]"`. Tests cover text parsing, document building and layout auditing, drawing-sheet quality gates, MCP handshake and tool calls, output and model provenance, DXF extraction, and full template pipeline generation.

## Design Notes and Known Limitations

- **Provenance gate**: `provenance` uses `since` as the baseline and verifies both the 9 outputs and the model files (`.prj/.gsp` and a new `gsgen_*.cmd`), preventing "old model + new computation" or reused outputs. It does not replace a valid software license or a genuine GSCAD run; when `fresh_ok=False`, check `compute.license_state()`, `model_ok` and the compute logs.
- **Two-pass `report.Book`**: the first pass generates a PDF with empty TOC page numbers; headings are then located to write real page numbers in a second pass, so build time is roughly twice that of a single pass.
- **GSSAP parsing heuristics**: column assignment is inferred from maximum overlap of display widths (CJK = 2, ASCII = 1), which suits fixed-width text reports. If upstream report formats change, adjust the rules in `gssap.py`.
- **Overlap false positives**: `audit_overlap` works on text span bounding boxes; some mixed full-width punctuation and Latin titles may overlap by bounding box without visually overlapping. Confirm with enlarged `render` images.
- **Fill ratio**: `audit_fill` estimates fill from the bottom-most content position; naturally sparse pages such as covers and TOC pages can be explicitly exempted in `qa_spec.json`.
- **UI agent security**: `uia_agent` is Windows-only and runs with elevated privileges; use it only in trusted local environments and never expose port 8765 to public networks.
- **Commercial software and licenses**: `adapters/gscad` depends on commercial software and licenses; the repository includes no GSCAD binaries, DLLs or license files. The cloud license login in `compute.ensure_license()` is provided as an example only.
- **AutoCAD language pack**: `accoreconsole` is launched with `/l en-US`; adjust the `dwg_to_dxf()` argument if a different language pack is installed. The extractor returns a generic entity dump; semantic mapping from layers to structural members must follow `workflow/01_modeling.md`.

## License and Compliance

This project is released under the [MIT](LICENSE) license.

- Comply with the license agreements of GSCAD and other commercial software; do not commit GSCAD binaries, DLLs or license files to this repository.
- The shipped `GsGen.exe` is compiled from this repository's source (`adapters/gscad/gsgen/*.cs`); its runtime libraries are copied by the user from the local GSCAD installation.
- This toolkit was originally developed for deliverables of the 9th National College Student Structural Design Information Technology Competition (Category A), covering calculation books, foundation calculation books, flat-method construction drawings, prefabrication detailing drawings and question answers.
