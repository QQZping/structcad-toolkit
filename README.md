# structcad-toolkit

![Version](https://img.shields.io/badge/version-1.5.1-1B7A6F)
![Python](https://img.shields.io/badge/Python-3.9%2B-2C6E9B)
![License](https://img.shields.io/badge/License-MIT-5D6B78)
![MCP](https://img.shields.io/badge/MCP-10%20tools-7A4E6B)
![Supervisor](https://img.shields.io/badge/Supervisor-7%20checks-D49A2A)
![Score](https://img.shields.io/badge/Score-0--100-C8553D)
![CI](https://github.com/QQZping/structcad-toolkit/actions/workflows/tests.yml/badge.svg)

**Turn GSCAD / GSSAP structural output into auditable, scoreable, reproducible deliverables.**

`structcad-toolkit` targets the output of structural analysis software such as Glodon GSCAD / GSSAP. It provides an integrated toolchain for GSSAP text parsing, standard table typesetting, construction and prefabrication drawing generation, PDF layout and drawing quality auditing, computation provenance, objective scoring, and an MCP tool server. It also codifies the fixed workflow, layout standards, and common pitfalls of structural design deliverables into an executable AI workflow (`SKILL.md` + `workflow/` + `templates/`).

> **Scope.** This repository contains tool code and generic templates only. It does **not** include any binaries, DLLs, or license files of commercial software (GSCAD / GSSAP / Revit / AutoCAD). The base environment for using the toolkit is GSCAD, Autodesk Revit, AutoCAD, and Python.

---

## 1. Preview

| Calculation book | Construction drawing (A2) | Prefabrication drawing (A2) |
|:--:|:--:|:--:|
| ![Calculation book](docs/assets/preview-calc.png) | ![Construction drawing](docs/assets/preview-sheet.png) | ![Prefabrication drawing](docs/assets/preview-deepening.png) |
| Full-width standard tables, auto-formatted GSSAP reports, true TOC page numbers | Standard frame and title block, three-level axis dimensions, wall/column plan | Precast component layout, component tags, schedules, and joint details |

All pages above are generated directly by `python templates/project/run_all.py` from the sample residential tower data—zero manual typesetting.

---

## 2. Core capabilities

| Capability | What it provides |
|---|---|
| **Standard tables** | `Book.table`, `Book.kv_table`, and `Book.gssap` stretch every table to the 476.2 pt body width: merged multi-level headers, total rows, gray headers, repeated headers across pages, automatic font scaling, and superscript glyph fallback. |
| **Accurate drawings** | `frame_sheet` frame and title block; `axis_grid` three-level dimensions; junction-aware walls, beams, and slabs; `LabelPlacer` collision-aware arrow callouts, legends, north arrows, and scale bars. |
| **Layout and sheet gates** | `audit` / `qa` check text overlap, out-of-bounds objects, blank pages, low-text pages, fill ratio, punctuation rules, TOC page numbers, text over lines or dark fills, drawing-border overflow, minimum font size, and title-block fields. |
| **Deliverable supervision** | `supervise` performs a read-only inspection of a deliverables directory: files, layout, text/graphics collision, placeholder/failure tokens, data consistency and number trace, provenance, and score—seven PASS/WARN/FAIL checks. |
| **Computation provenance** | `provenance` creates and verifies `run_manifest.json` (schema `/2`), proving the model and nine core GSSAP outputs were rebuilt or recomputed in this run and rejecting an old model with new results. |
| **Objective score (0–100)** | `score` rates a deliverables directory with deterministic rules: completeness 20, layout 25, drawings 15, provenance 15, content 15, and structure 10, with A/B/C/D grades for screening. |
| **GSSAP text parser** | Converts fixed-width GBK reports into structured JSON or ReportLab tables: key-value blocks, merged multi-level headers, stacked two-row records, total rows, modal blocks, and NaN cleanup. |
| **MCP server** | Implements the Model Context Protocol over stdio (JSON-RPC 2.0) with audit, scoring, supervision, parsing, rendering, provenance, and adapter tools—no third-party MCP SDK required. |
| **Standard AI workflow** | `SKILL.md` and `workflow/01–11` codify Phases 0–7; `templates/project/` ships five runnable generic templates for deliverables 02–06 with one-command gates. |

Additional capabilities:

- **CJK document builder** — `report.Book` provides covers, a two-pass detailed table of contents with continuous dot leaders and real page numbers, running headers and footers, punctuation handling, and landscape figure pages.
- **Traceable data checks** — `data_audit` verifies quoted metric values against GSSAP metrics, detects conflicting values for the same metric, and checks that numbers with units trace back to source data.
- **Optional adapters** — an elevated Windows UI automation agent, a headless GSCAD compute pipeline (with a `GsGen.exe` that bootstraps its runtime from a local GSCAD installation), and a headless AutoCAD DWG extractor.

---

## 3. Quick start

Requirements: Python ≥ 3.9, licensed GSCAD / GSSAP, Autodesk Revit, and AutoCAD. Windows fonts (`simhei.ttf`, `simsun.ttc`, `simfang.ttf`, `simkai.ttf`) are located automatically. On Linux or macOS, set `STRUCTCAD_FONT_DIR` to a directory containing those TTF files; otherwise ReportLab falls back to the built-in CID font `STSong-Light`.

```bash
git clone https://github.com/QQZping/structcad-toolkit.git
cd structcad-toolkit
pip install -e .                 # or: pip install -r requirements.txt
pip install -e ".[cad]"          # optional: AutoCAD DWG/DXF extraction (ezdxf)
pip install -e ".[uia]"          # optional: Windows UI automation agent (Pillow)
```

Core dependencies: `reportlab`, `pymupdf`, `python-docx`.

### Command line

```bash
# 1) Audit PDF layout (overlap / out-of-bounds / blank pages / fill / punctuation / TOC)
python -m structcad audit out/calculation_book.pdf --toc 1
python -m structcad audit out/calculation_book.pdf --toc 1 --json > audit.json

# 2) Drawing-sheet checks (border containment / minimum font size / title block)
python -m structcad audit out/construction_drawings.pdf --sheet --min-font 4.5

# 3) Parse GSSAP text output to JSON
python -m structcad parse examples/gssap_sample.txt -o sample.json

# 4) Render PDF pages or clipped regions
python -m structcad render out/calculation_book.pdf --pages 1,2 --dpi 110 --out renders
python -m structcad render out/calculation_book.pdf --pages 13 --dpi 170 \
  --clip 0.14,0.10,0.48,0.36 --out renders

# 5) Extract Word review comments (text and images in document order)
python -m structcad docx review.docx --out review_out

# 6) Preview page text outlines
python -m structcad outline out/calculation_book.pdf

# 7) Create and verify run_manifest.json (computation provenance)
python -m structcad manifest C:\GSCAD\PRJ\T_Tower\Tower.prj --since 1766100000 --metrics metrics.json
python -m structcad verify C:\GSCAD\PRJ\T_Tower\run_manifest.json

# 8) Standard QA gate (batch checks from qa_spec.json, optional provenance verification)
python -m structcad qa qa_spec.json

# 9) Objective scoring (0–100, deterministic; optional JSON / Markdown reports)
python -m structcad score out/
python -m structcad score out/ --json --out score.json --md score.md
python -m structcad score out/ --min-score 70

# 10) Start the MCP stdio server
python -m structcad mcp

# 11) Run the generic project template (deliverables 02–06 plus QA gate)
python templates/project/run_all.py
```

### Python example

```python
from structcad import report, audit

bk = report.Book("out/demo.pdf", title="Demo Calculation Book",
                 header="Demo Project  Calculation Book")
bk.cover([("Calculation Book", 24, report.HEI)],
         [("Structural Analysis", 14, report.SONG)], "2026")
bk.h1("1  General Structural Information")
bk.p("The following data is parsed from GSSAP output and typeset as standard tables.")
bk.kv_table([("Structural system", "Shear wall"),
             ("Seismic intensity", "6 (0.05g)")])
with open("examples/gssap_sample.txt", "rb") as f:
    bk.gssap(f.read().decode("gbk", "replace"))
bk.build()

res = audit.audit_all("out/demo.pdf", toc_pages=1)
print(audit.format_report(res))
```

A complete runnable example is in [`examples/make_demo.py`](examples/make_demo.py).

---

## 4. Quality system, scoring, and MCP

The quality system has three dimensions, each backed by generation code and a machine-enforced gate. The full clause mapping is in [`workflow/10_quality_map.md`](workflow/10_quality_map.md).

| Dimension | Guaranteed by generation code | Machine-enforced gate |
|---|---|---|
| **Table standards** | `Book.table` / `Book.kv_table` stretch to 476.2 pt; `Book.gssap` converts GSSAP text; `canvas_table` provides headers, wrapping, and glyph fallback | Unit test asserts column widths sum to 476.2 pt; layout audit |
| **Drawing accuracy** | `frame_sheet`, `axis_grid`, `wall_rects`, `draw_walls / draw_beams / draw_slabs`, `LabelPlacer`, legends, north arrow, scale bar | `qa` checks `frame_overflow = 0`, `font_small = 0`, complete title block, `overlap = 0` |
| **Layout standards** | `report.Book` two-pass TOC, punctuation handling, headers/footers, landscape figure pages | `qa` checks overlap, off-page, blank, low-text, fill, punctuation, TOC, minimum pages |

Five runnable generic templates in `templates/project/`:

| Template | Deliverable | Demonstrated standards |
|---|---|---|
| `gen_calc.py` | 02 Calculation book | Full-width key-value tables, GSSAP conversion, landscape figure page, indicator summary |
| `gen_foundation.py` | 03 Foundation calculation book | Soil-layer table, pile-cap verification table, landscape pile layout |
| `gen_sheet.py` | 04 Construction drawings (A2) | General notes, wall/column plan, `LabelPlacer` callouts, wall-column schedule, legend |
| `gen_deepening.py` | 05 Prefabrication drawings (A2) | Precast layout, joint callouts, component schedule, joint-detail table |
| `gen_questions.py` | 06 Question answers | Analysis process, standard tables, and conclusion per question |

**Objective scoring categories:** completeness 20, layout 25, drawings 15, provenance 15, content 15, structure 10. Grades are computed deterministically for screening outputs.

**MCP server:** `python -m structcad mcp` exposes audit, scoring, supervision, GSSAP parsing, PDF rendering, DOCX review, provenance, GSCAD compute, and UI-agent operations over stdio JSON-RPC 2.0.

---

## 5. Repository map

```text
structcad-toolkit/
├─ SKILL.md                   # AI skill definition: Phases 0–7, quality limits, prohibitions
├─ AGENTS.md                  # Repository instructions for AI coding agents
├─ workflow/                  # Workflow documents 01–11
├─ templates/project/         # Runnable generic templates (project.json, data/, gen_*.py, qa_spec.json, run_all.py)
├─ structcad/                 # Core Python package
│  ├─ gssap.py                #   GSSAP text parser and ReportLab table flows
│  ├─ report.py               #   ReportLab CJK document builder (Book / TOC / punctuation)
│  ├─ drawing.py              #   2D structural drawing toolkit
│  ├─ audit.py                #   PDF layout and drawing-sheet QA
│  ├─ qa.py                   #   Standard QA gate
│  ├─ supervise.py            #   Read-only deliverable supervisor (7 checks)
│  ├─ data_audit.py           #   Metric consistency and number tracing
│  ├─ provenance.py           #   Computation provenance and freshness checks
│  ├─ score.py                #   Objective scoring (six categories, 0–100)
│  ├─ render.py               #   PDF page rendering and text preview
│  ├─ docx_review.py          #   Word review-comment extraction
│  ├─ mcp_server.py           #   MCP stdio server
│  └─ __main__.py             #   Command-line entry point
├─ adapters/
│  ├─ uia_agent/              # Elevated Windows UI automation agent (HTTP 127.0.0.1:8765)
│  ├─ gscad/                  # Headless GSCAD pipeline and GsGen client
│  └─ autocad/                # Headless AutoCAD DWG → DXF → JSON extractor
├─ docs/assets/               # Preview images
├─ examples/                  # Sample GSSAP text and demo script
├─ tests/                     # Smoke tests (unittest)
├─ .github/workflows/tests.yml
├─ pyproject.toml / requirements.txt
└─ LICENSE (MIT)
```

**Adapters** are Windows-only and decoupled from the core package; with adapters disabled, the core CLI and MCP server remain fully functional. See [`adapters/README.md`](adapters/README.md), [`adapters/uia_agent/README.md`](adapters/uia_agent/README.md), [`adapters/gscad/README.md`](adapters/gscad/README.md), and [`adapters/autocad/README.md`](adapters/autocad/README.md).

Key environment variables: `STRUCTCAD_FONT_DIR` (CJK font directory), `STRUCTCAD_WORK` (adapter working directory, default `~/.structcad`), `GSCAD_HOME` (default `C:\GSCAD`), `STRUCTCAD_GSGEN` (path to `GsGen.exe`), and `AUTOCAD_HOME`. The full list is in the adapter docs.

---

## 6. Tests

```bash
python -m unittest discover -s tests -v
python examples/make_demo.py
python templates/project/run_all.py
```

CI ([`.github/workflows/tests.yml`](.github/workflows/tests.yml)) runs the test suite on `windows-latest` and `ubuntu-latest` with Python 3.10 and 3.12, installing via `pip install -e .` (DXF tests skip when the optional `ezdxf` extra is not installed). Tests cover parsing, document building, layout auditing, text/graphics collision, drawing quality gates, supervision, data consistency, MCP handshake and tool calls, provenance, scoring, DXF extraction, and full template generation.

---

## 7. Design notes and limitations

- **Provenance gate:** `provenance` uses `since` as the baseline and verifies both the nine outputs and the model files (`.prj/.gsp` and a new `gsgen_*.cmd`), preventing “old model + new computation” or reused outputs. It does not replace a valid software license or a genuine GSCAD run; when `fresh_ok=False`, check `compute.license_state()`, `model_ok`, and compute logs.
- **Two-pass `report.Book`:** the first pass writes a PDF with empty TOC page numbers; headings are located and real page numbers are written in a second pass, so build time is roughly twice a single pass.
- **GSSAP parsing heuristics:** column assignment uses maximum overlap of display widths (CJK width 2, ASCII width 1), which suits fixed-width text reports. If report formats change upstream, adjust `gssap.py`.
- **Overlap false positives:** `audit_overlap` uses text-span bounding boxes; some mixed full-width punctuation and Latin titles may overlap by box without visual overlap. Confirm with enlarged `render` images.
- **Fill ratio:** `audit_fill` estimates fill from the bottom-most content position; sparse pages such as covers and TOC pages can be exempted in `qa_spec.json`.
- **UI-agent security:** `uia_agent` is Windows-only and runs elevated; use it only in trusted local environments and never expose port 8765 to public networks.
- **Commercial software and licenses:** `adapters/gscad` depends on commercial software and licenses; no GSCAD binaries, DLLs, or license files are included. The cloud license login in `compute.ensure_license()` is an example only.
- **AutoCAD language pack:** `accoreconsole` is launched with `/l en-US`; adjust the `dwg_to_dxf()` argument if a different language pack is installed. The extractor returns a generic entity dump; semantic layer-to-member mapping must follow `workflow/01_modeling.md`.

---

## 8. License and compliance

Released under the [MIT License](LICENSE).

- Comply with the license agreements of GSCAD and other commercial software; do not commit GSCAD binaries, DLLs, or license files to this repository.
- The shipped `GsGen.exe` is compiled from this repository's source (`adapters/gscad/gsgen/*.cs`); its runtime libraries are copied by the user from the local GSCAD installation.
- This toolkit was originally developed for deliverables of the 9th National College Student Structural Design Information Technology Competition (Category A), covering calculation books, foundation calculation books, flat-method construction drawings, prefabrication detailing drawings, and question answers.

---

MIT License · structcad-toolkit · Automation toolkit for structural engineering deliverables
