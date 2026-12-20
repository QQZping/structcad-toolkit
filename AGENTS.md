# AGENTS.md — 给 AI 编码代理的仓库须知

本仓库是 **工具 + 标准流程**，不是成品交付物。AI 在本仓库或使用本仓库新建项目时：

1. **先读 `SKILL.md`**，严格按 Phase 0 → Phase 7 顺序执行；每个交付物生成后必须过 `structcad qa` 门禁。
2. **版式与绘图规则**在 `workflow/`：03 计算书、04 基础、05 施工图、06 深化、07 思考题、08 门禁、09 踩坑记录。遇到排版/图纸问题先查 09。
3. **数据与代码分离**：项目数据放 `project.json` / `data/*.json` / GSSAP 输出；生成脚本只读数据，不硬编码坐标。
4. **不得绕过门禁 / 不得手绘版式**：禁止调高阈值、删减检查、用白色色块遮盖文字/图形、或跳过目检；表格用 `Book.table/kv_table/gssap`（自动满宽）、图纸用 `frame_sheet/axis_grid/LabelPlacer/canvas_table`，逐项质量对照见 `workflow/10_quality_map.md`。
5. **改动公共代码后**必须运行：`python -m unittest discover -s tests -v`，并确认 `examples/make_demo.py`、`templates/project/run_all.py` 仍 PASS。
6. **禁止复用旧模型 / 旧脚本**：`since` 必须在 Phase 2 建模（GsGen）之前记录；必须本轮从零重建 `.prj/.gsp`（产生新的 `gsgen_*.cmd`）并重跑 GSSAP，`run_manifest.json` 的 `fresh_ok`（`outputs_ok and model_ok`）必须为 True；不得复制其它工程的 `scripts/`、`work/`、`out/`。
7. 新增“症状 → 根因 → 修法”经验请追加到 `workflow/09_lessons_learned.md`。
