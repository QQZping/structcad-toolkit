# templates/project —— 可运行的项目骨架

这是 `SKILL.md` 固定流程的最小可运行实例：读取 `project.json` + `data/`，生成一份计算书 PDF 与一张 A2 图纸 PDF，并执行标准 QA 门禁。

## 运行

```bash
python run_all.py                # 输出到 ./out
python run_all.py --out D:/tmp/x # 指定输出目录
```

期望输出：

```
[PASS] 02_计算书.pdf ...
[PASS] 04_施工图_模板图.pdf ...
QA GATE: PASS
```

## 文件说明

| 文件 | 作用 | AI 需要替换的部分 |
| --- | --- | --- |
| `project.json` | 工程名、页眉、轴网、签署人、图签信息 | 换成真实项目参数 |
| `data/structure.json` | 墙/梁/板几何（米） | 用图纸解析结果替换 |
| `data/gssap_sample.txt` | GSSAP 输出（GBK） | 换成真实 `*_结构信息.txt` 等 |
| `gen_calc.py` | 生成 02 风格计算书 | 按 `workflow/03_calc_book.md` 扩写章节、图与表 |
| `gen_sheet.py` | 生成 A2 图纸（图框/轴网/墙梁板/引注/表格/图例） | 按 `workflow/05_drawings.md` 增加板平法/梁平法/墙柱表等 |
| `qa_spec.json` | 门禁清单与阈值 | 按实际交付文件配置（`toc_pages`、`min_pages`、`fill_low`） |
| `run_all.py` | 生成 + 门禁一键执行 | 扩展为 02～06 全量生成 |

## 按固定流程扩展到完整交付

1. 按 `workflow/01_modeling.md` 把资料解析结果填入 `project.json` / `data/`，建 GSCAD 模型；
2. 按 `workflow/02_compute.md` 跑 GSSAP，把真实输出放进 `data/`；
3. 复制/扩展 `gen_calc.py` → 02 计算书（8 章），`gen_sheet.py` → 04 施工图（7 张）、05 深化图（4 张）；
4. 新增 `gen_foundation.py`（03）、`gen_questions.py`（06），全部纳入 `run_all.py` 与 `qa_spec.json`；
5. 每次生成后 `python run_all.py` 必须 `QA GATE: PASS`；再按 `workflow/08_qa_gates.md` 放大目检；
6. 新踩的坑写入 `workflow/09_lessons_learned.md`。
