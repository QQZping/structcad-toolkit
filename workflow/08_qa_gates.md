# 08 质量门禁与迭代环

> 参考笔记（可选）：本文是某类项目的经验与常用标准，不是必须遵循的流程；按需取用，以工具返回的事实为准。

## 1. 自动门禁（`python -m structcad qa qa_spec.json`）

`qa_spec.json` 示例：
```json
{
  "defaults": {"fill_low": 0.55, "text_low_min": 60, "ignore_low_pages": [1]},
  "provenance": {"manifest": "run_manifest.json"},
  "files": [
    {"name": "02_计算书.pdf", "path": "out/02_计算书.pdf", "toc_pages": 1, "min_pages": 40},
    {"name": "03_基础计算书.pdf", "path": "out/03_基础计算书.pdf", "toc_pages": 1, "min_pages": 12},
    {"name": "04_施工图.pdf", "path": "out/04_施工图.pdf", "fill_low": 0.30, "min_pages": 7,
     "sheet": {"min_font": 4.5}},
    {"name": "05_深化设计图.pdf", "path": "out/05_深化设计图.pdf", "fill_low": 0.30, "min_pages": 4,
     "sheet": {"min_font": 4.5}},
    {"name": "06_思考题.pdf", "path": "out/06_思考题.pdf", "toc_pages": 1, "min_pages": 8}
  ]
}
```

> `provenance` 为可选顶层字段：配置后 `gate_many` 会额外调用 `provenance.verify_manifest()`，
> 要求本次建模 + GSSAP 计算留下的 `run_manifest.json`（schema `structcad-run-manifest/2`）通过复核：
> `fresh_ok=True`（`outputs_ok and model_ok`）、9 个核心输出存在/非空/SHA-256 未变/mtime ≥ `since`、
> `.prj/.gsp` mtime ≥ `since` 且本轮有新的 `gsgen_*.cmd`、模型文件哈希未变；manifest 相对路径按
> `--base`（默认 spec 所在目录）解析。单独复核：`python -m structcad verify run_manifest.json`。
> 模板工程 `templates/project/qa_spec.json` 未配 `provenance`（演示不跑 GSCAD），正式项目必须配置。
> 图纸类 PDF 配置 `"sheet": {"min_font": 4.5}`（混合 PDF 可加 `"pages": [3,4,5,6]` 只检查图纸页）；
> 单独检查：`python -m structcad audit out/04_施工图.pdf --sheet`。

| 检查 | 通过条件 | 说明 |
| --- | --- | --- |
| provenance | PASS | `run_manifest.json` 的 `fresh_ok=True`（输出与模型均本轮产生）且输出/模型文件仍存在、非空、哈希未变、mtime ≥ `since`（拒绝旧结果、旧模型复用或事后替换） |
| frame_overflow（`sheet`） | 0 | 图元/文字超出图框（A2 图纸：左 25mm、其余 10mm 外框） |
| font_small（`sheet`） | 0 | 字号 < `min_font`（默认 4.5pt；1:120 图面标注字高打印后 ≥2.5mm） |
| titleblock（`sheet`） | 缺失字段为空 | 图签必备字段：工程名称/图名/设计/校对/审核/专业负责人/日期/图号/比例/图幅 |
| overlap hits | 0 | 文本 span 包围盒相交比例 >12% 记为命中；注意全角括号/西文混排可能误报，需放大目检确认 |
| offpage | 0 | 文本超出页面边界 |
| blank | 0 | 正文区无文字且无矢量/图片 |
| text_low | 0 | 每页字符数 < `text_low_min`（封面页可豁免） |
| fill low | 0 | 页面底部内容位置 < `fill_low`；封面/目录用 `ignore_low_pages` 显式豁免 |
| kinsoku | 0 | 行首闭标点 / 行尾开括号 |
| toc bad | 0 | 目录印刷页码与标题实际首次出现页一致，且条目数 > 0 |
| min_pages | 页数 ≥ 设定 | 防止内容被截断 |

## 2. 目检清单（自动门禁查不到，必须放大看）

渲染：`python -m structcad render out/xxx.pdf --pages N --dpi 170 --clip x0,y0,x1,y1 --out renders`
（`clip` 为页面分数，原点左上；整页用 `--dpi 85`）。

| # | 问题 | 典型症状 | 处理 |
| --- | --- | --- | --- |
| 1 | 文字压线/互叠 | 标注压在墙/梁/板线、文字互相压 | 移文字到空白处 + 箭头引注；加碰撞检测 |
| 2 | 白底盖图 | 白色矩形盖住墙线，放大出现“缝” | 删除白底，改外侧文字 + `arrow()` |
| 3 | 画超图框 | 尺寸线/引线/构件出内框 | 整体平移或缩小图框内布局 |
| 4 | 图题分离/空白过多 | 图与图题不同页、半页空白 | `KeepTogether`/调整图高/补有信息量的说明段 |
| 5 | 对齐/字高 | 图例首行错位、表格不顶格、字太小 | 统一坐标基准；表格拉满版心宽；字高 ≥2.5mm 打印高度 |
| 6 | 表头/符号字形 | `m³` 显示为方块 | 表头含 ² ³ 切宋体（`table`/`canvas_table` 已处理） |
| 7 | 目录点线 | 点线半截断、页码不齐 | 用 `report._TocFlow`（charSpace 等步长） |
| 8 | 模型/图纸数据不一致 | 编号、尺寸、配筋对不上 | 以 JSON/GSSAP 输出为唯一来源，回查数据 |

## 3. 迭代环规则

```
生成 → qa 门禁 → (FAIL) 修脚本根因 → 重生成 → qa
                 → (PASS) 渲染目检 → (发现问题) 修根因 → 重生成 → qa → 目检
                 → (无问题) 进入下一交付物
```

1. **根因优先**：同类问题出现 ≥2 次，必须抽象为避让/布局算法或公共函数，而不是逐个手调坐标。
2. **禁止降标**：不得调高阈值、扩大豁免页、删除检查来“通过”。
3. **回归**：改动公共模块（`report/gssap/drawing/audit/qa`）后，重跑全部交付物 + `python -m unittest discover -s tests -v`。
4. **记录**：新问题写入 `workflow/09_lessons_learned.md`。
5. 同一处连续 3 次修不好 → 回到版式/数据结构层重排（例如改为横向页、拆表、改图幅）。

## 4. 最终提交前核对
- [ ] `run_manifest.json` 存在且 `fresh_ok=True`（`outputs_ok` 且 `model_ok`）、`python -m structcad verify` PASS（本轮 GsGen 重建模型 + GSSAP 新算，非历史模型/输出）
- [ ] 全部正式文件 `qa` PASS（含 provenance 门禁），报告已保存
- [ ] 图纸 PDF 的 `sheet` 检查 PASS：`frame_overflow=0`、`font_small=0`、`titleblock` 字段完整
- [ ] 页数/张数符合赛题（如 05=4 张、04=7 张）
- [ ] 内部说明文档（00_*）不在提交包内
- [ ] 01 模型 zip 可解压恢复（README.txt 存在）
