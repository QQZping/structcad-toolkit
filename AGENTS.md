# AGENTS.md — 仓库说明

本仓库是结构交付物的**工具库**（`structcad` 包 + `adapters` + 模板 + 可选参考笔记），不是成品交付物。代码只提供能力，不规定使用顺序。

## 目录

- `structcad/`：核心 Python 包
  - `audit.py` 版面/图纸审计；`qa.py` 按 spec 汇总；`supervise.py` 交付目录监理（文件规格、版面、完整性、溯源、评分汇总）
  - `score.py` 0–100 客观评分；`provenance.py` 计算新鲜度/溯源；`render.py` 页面渲染
  - `report.py` ReportLab 中文文档；`drawing.py` 结构绘图；`gssap.py` GSSAP 文本解析；`docx_review.py` Word 审阅意见提取
  - `mcp_server.py` MCP stdio 服务（10 个工具）
- `adapters/gscad/`：`model.py`（GsGen 建模）、`compute.py` / `pipeline.py`（GSSAP 无头计算）、`results.py`、`gsgen/`
- `adapters/autocad/dwg_extract.py`：DWG → JSON（含块属性）；`adapters/uia_agent/`：Windows 提权 UI 代理
- `templates/project/`：可运行示例；`workflow/`：可选参考笔记（经验与版式标准，不是流程）
- `tests/`：单元测试；`examples/`：示例数据与 demo

## 常用命令

- 测试：`python -m unittest discover -s tests -v`
- 示例：`python examples/make_demo.py`；模板：`python templates/project/run_all.py`
- CLI：`python -m structcad --help`（`audit` / `render` / `outline` / `parse` / `docx` / `qa` / `manifest` / `verify` / `score` / `supervise` / `mcp` / `agent`）

## 约定（事实）

- 检查类函数只读文件、返回 dict；输入无法解析时在返回值里给出错误信息，不修改被检查的文件。
- 测试使用临时目录，不依赖本机 GSCAD；涉及 GSCAD / Windows 的测试在缺少环境时跳过。
- 默认阈值在 `audit.py`、`qa.py`、`score.py` 顶部；`workflow/` 里的数字（版心宽度、填充率、页数）来自实际项目经验，可按项目调整。
- 已知引擎限制（板短边 > 2.05 m、顶点 ≤ 14、GSP 分解失败含义、`Back/` 恢复弹窗等）写在 `SKILL.md` 第三节与 `workflow/09_lessons_learned.md`。
