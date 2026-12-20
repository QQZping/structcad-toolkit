# workflow —— 参考笔记（可选）

这里是某类结构设计竞赛交付物（计算书、基础计算书、平法施工图、深化设计图、思考题）的经验整理：章节结构、版式尺寸、图签字段、常见坑。它们是参考做法，不是强制流程；是否采用、用多少，由使用者判断。检查与生成能力见 `structcad` 包和 `SKILL.md`。

| 文档 | 内容 | 对应交付物 |
| --- | --- | --- |
| [01_modeling.md](01_modeling.md) | 资料解析、建模经验、参数、模型自检项 | GSCAD 模型 |
| [02_compute.md](02_compute.md) | 无头计算、完成证据、新鲜度/溯源（`run_manifest.json`）、结构指标参考、模型备份 zip | 计算输出 / 01 zip |
| [03_calc_book.md](03_calc_book.md) | 02 计算书章节结构、排版规范、图表规则、补白策略 | 02 计算书 |
| [04_foundation.md](04_foundation.md) | 03 基础计算书正文与 A2 附图经验 | 03 基础计算书 |
| [05_drawings.md](05_drawings.md) | 04 施工图 A2、平法/图签/标注/避让规则 | 04 施工图 |
| [06_deepening.md](06_deepening.md) | 05 深化设计图 A2 经验 | 05 深化图 |
| [07_questions.md](07_questions.md) | 06 思考题答题框架 | 06 思考题 |
| [08_qa_gates.md](08_qa_gates.md) | 自动检查项、目检清单与常见问题 | 全部 |
| [09_lessons_learned.md](09_lessons_learned.md) | 踩坑与修复目录（症状→根因→修法） | 全部 |
| [10_quality_map.md](10_quality_map.md) | 质量项对照表：表格标准 / 图准确 / 排版规范 → 代码 → 检查 → 模板 | 全部 |
| [11_scoring.md](11_scoring.md) | 客观评分口径：六维度 0～100 分、扣分公式、等级阈值与 `score_spec.json` | 全部 |

## 检查入口

```bash
python -m structcad supervise out/ --spec qa_spec.json   # 文件规格 + 版面 + 完整性 + 溯源 + 评分 一次汇总
python -m structcad audit out/02_计算书.pdf --toc 1      # 单文件版面审计
python -m structcad score out/                           # 0–100 客观评分
```

## 示例模板

```bash
cp -r templates/project my_project
cd my_project
# 修改 project.json / data/*.json / data/*.txt，替换 gen_*.py 中的章节文字与图元
python run_all.py
```
