# workflow —— 固定流程与标准（AI 执行手册）

本目录把一次完整交付（从零到可提交）拆成可执行的阶段文档；`SKILL.md` 是总纲，这里是细则。
所有数字标准（版心宽度、字号、填充率、页数）来自真实项目的 17 轮评审迭代，可直接复用。

| 文档 | 内容 | 对应交付物 |
| --- | --- | --- |
| [01_modeling.md](01_modeling.md) | 资料解析、建模标准、参数、模型自检 | GSCAD 模型 |
| [02_compute.md](02_compute.md) | 无头计算、证据判定、新鲜度/溯源（`run_manifest.json`）、结构红线、模型备份 zip | 计算输出 / 01 zip |
| [03_calc_book.md](03_calc_book.md) | 02 计算书章节结构、排版规范、图表规则、补白策略 | 02 计算书 |
| [04_foundation.md](04_foundation.md) | 03 基础计算书正文与 4 张 A2 附图 | 03 基础计算书 |
| [05_drawings.md](05_drawings.md) | 04 施工图 7 张 A2、平法/图签/标注/避让规则 | 04 施工图 |
| [06_deepening.md](06_deepening.md) | 05 深化设计图 4 张 A2 | 05 深化图 |
| [07_questions.md](07_questions.md) | 06 思考题 Q1～Q8 答题框架 | 06 思考题 |
| [08_qa_gates.md](08_qa_gates.md) | 自动门禁 + 目检清单 + 迭代环 | 全部 |
| [09_lessons_learned.md](09_lessons_learned.md) | 踩坑与修复目录（症状→根因→修法） | 全部 |
| [10_quality_map.md](10_quality_map.md) | 质量复现对照表：表格标准 / 图准确 / 排版规范 → 代码 → 门禁 → 模板 | 全部 |
| [11_scoring.md](11_scoring.md) | 客观评分标准：六维度 0～100 分、扣分公式、等级阈值与 `score_spec.json` | 全部 |

## 阶段状态机

```
Phase 0 环境自检
   ↓
Phase 1 资料解析 → project.json / data/*.json
   ↓
Phase 2 建模（先记录 since，用 GsGen 从零重建 .prj/.gsp，产生新 gsgen_*.cmd）→ GSCAD 工程
   ↓
Phase 3 计算（GSSAP 重新计算 + run_manifest.json：outputs_ok 且 model_ok）→ 结构红线全过？--否--> 回 Phase 2
   ↓ 是
Phase 4 生成：02 → 03 → 04 → 05 → 06 → 01
   ↓ 每件生成后
Phase 5 自动 QA 门禁（structcad qa）--不过--> 修脚本 → 重生成
   ↓ 过
Phase 6 目检迭代（170dpi 放大，6 类问题）--有问题--> 修根因 → 重生成
   ↓ 无问题
Phase 7 打包提交（00 说明文档不提交）
```

## 使用模板（推荐起点）

```bash
cp -r templates/project my_project
cd my_project
# 修改 project.json / data/*.json / data/*.txt，替换 gen_*.py 中的章节文字与图元
python run_all.py
# 输出：[PASS] ... QA GATE: PASS
```
