# 02 无头计算、结果采集与结构红线

> 参考笔记（可选）：本文是某类项目的经验与常用标准，不是必须遵循的流程；按需取用，以工具返回的事实为准。

> **总原则：每次交付都必须从零重建模型 + 本机重新运行 GSSAP，禁止复用 / 复现历史结果。**
> 新鲜度由 `run_manifest.json`（`structcad.provenance`，schema `structcad-run-manifest/2`）强制证明：
> `outputs_ok`（9 个输出新鲜）**且** `model_ok`（模型本轮重建）才 `fresh_ok=True`；
> `fresh_ok=False` 时禁止进入 Phase 4 生成交付物。

## 1. 执行（Windows + 正版 GSCAD + 提权代理）

```python
import sys, time; sys.path.insert(0, "adapters/gscad")
import compute
from structcad import provenance

prj = r"C:\GSCAD\PRJ\T_New\Tower.prj"
since = time.time()          # ① 建模开始时刻：必须在 Phase 2 运行 GsGen 之前记录
# Phase 2：用 model.Model 写 gsgen_*.cmd 并调用 GsGen.exe 从零生成 .prj/.gsp（本轮新增 gsgen_*.cmd）
# Phase 3：
res = compute.run_gssap(prj, timeout=300, verbose=True)
man = provenance.create_manifest(prj, since=since, metrics=res.get("metrics"))
assert man["fresh_ok"], "GSSAP 输出或模型不是本轮产生的：禁止出图"
```

管线：`sscad64`（预处理，`gscad.pat = prj + GSSAP`）→ `NSSlab64 /close`（楼板导荷）→
`GSSap64 /c 1`（计算）→ 证据判定完成 → 清理新建进程 → `results.collect_metrics(prj)`。

MCP 方式（推荐）：调用 `gscad_compute(prj, timeout=300, manifest_out=..., since=<建模前记录的 epoch/ISO>)`，
工具以 `since` 生成 `run_manifest.json`，返回 `ok`（= 计算成功 且 `fresh_ok`）、`fresh_ok`、`outputs_ok`、
`model_ok`、`model`、`manifest`、`metrics`。**不传 `since` 时默认取调用时刻，模型早于该时刻会 `model_ok=False`**。
单独补写 / 复核可用 `provenance_manifest` / `provenance_verify`，或 CLI：

```bash
python -m structcad manifest C:\GSCAD\PRJ\T_New\Tower.prj --since 1766100000 --metrics metrics.json
python -m structcad verify C:\GSCAD\PRJ\T_New\run_manifest.json
```

## 2. 完成证据（缺一不可）

**输出（`outputs_ok`）**：9 个核心输出文件必须存在、非空、修改时间晚于 `since`（允许 2s 容差）：
`_结构信息.txt`、`_周期和地震作用.txt`、`_结构位移.txt`、`_水平力效应验算.txt`、
`_超筋超限警告.txt`、`_梁柱坐标.txt`、`_调整后基本组合内力.txt`、`_墙柱底内力包络.txt`、`_gsp_design.db`。

**模型（`model_ok`）**：证明模型是本轮从零重建的，而不是沿用旧工程：
- `<工程>.prj`、`<工程>.gsp` 存在、非空、修改时间晚于 `since`；
- 至少有一个 `gsgen_*.cmd` 的修改时间晚于 `since`（本轮 GsGen 建模命令）。

机器判定：`provenance.collect(prj, since)` / `create_manifest(prj, since)` 返回的 `fresh_ok`
（= `outputs_ok and model_ok`）；CLI 输出 `MODEL: PASS`、`FRESH: PASS` 且退出码 0。

## 3. 新鲜度与溯源（硬门禁）

`run_manifest.json`（schema `structcad-run-manifest/2`，默认写在 `.prj` 同目录）记录：
- `since` / `since_iso`：建模开始时刻；`created` / `created_iso`：清单生成时刻；
- `fresh_ok` = `outputs_ok and model_ok`；`outputs_ok` / `model_ok` 分项结论；
- `outputs`：9 个核心输出的 `exists / size / mtime / mtime_iso / sha256 / nonempty / fresh`；
- `model`：`ok / prj_fresh / gsp_fresh / gsgen_new / gsgen_total`；
- `model_files`：`.prj`、`.gsp`、全部 `gsgen_*.cmd` 的 `size / mtime / mtime_iso / sha256 / fresh`；
- `metrics`（可选，`results.collect_metrics` 指标）、`qa_report`（可选）、`note`。

`provenance.verify_manifest(path)` 复核（QA 门禁自动调用）：
- schema 必须为 `/2`（旧版 `/1` 清单没有模型新鲜度证明 → FAIL，需重新生成）；
- `fresh_ok=True` 且 `model_ok` 不为 False；
- 每个输出仍存在、非空、`mtime + 2s ≥ since`、SHA-256 与清单一致；
- 每个模型文件仍存在且 SHA-256 未变；`.prj/.gsp` 的 `mtime + 2s ≥ since`；
  清单中至少有一个 `fresh=True` 的 `gsgen_*.cmd`（否则 `model_no_new_gsgen`）。

| 红线 | 说明 |
| --- | --- |
| 先记 `since` 再运行 GsGen | `since` 必须在 Phase 2 建模（GsGen）之前记录，且早于本轮任何模型/输出写入 |
| 模型必须本轮重建 | `.prj/.gsp` mtime ≥ `since` **且** 本轮产生新的 `gsgen_*.cmd`；旧模型 + 新计算 → `model_ok=False` → FAIL |
| `fresh_ok` 必须为 True | 任一输出缺失 / 为空 / 早于 `since` → 重算；模型旧 → 回 Phase 2 重建；**不得**用历史 txt 或旧模型出图 |
| 生成脚本只读本次输出 | 02～06 的数值只能来自本次 `prj` 同目录输出（或本次生成的 `metrics.json`），禁止把旧结果写死进 `data/*.json` |
| 禁止伪造新鲜度 | 不得复制旧输出、`touch` 改 mtime、手改 manifest 的 `fresh_ok` / `sha256`；`verify` 会因哈希或 mtime 不符而 FAIL |
| 禁止复用历史工程产物 | 不得沿用旧工程的 `scripts/`、`work/`、`out/`、`*.txt`、`*.prj/*.gsp`、`run_manifest.json` |
| `qa_spec.json` 配 provenance | `"provenance": {"manifest": "run_manifest.json"}`，交付物 QA 时同时复核新鲜度 |

## 4. 结构红线（必须全部满足，否则回建模）

| 指标 | 限值（剪力墙） | 说明 |
| --- | --- | --- |
| 最大层间位移角（地震） | ≤ 1/1000 | 取最不利方向/楼层 |
| 最大层间位移角（风） | ≤ 1/1000 | 同上 |
| 周期比 Tt/T1 | ≤ 0.85（B 级高度 ≤0.85，复杂 ≤0.85；本项目 0.44） | 控制扭转 |
| 剪重比 | ≥ 规范最小值（6 度 0.05g：1.6%） | 不足需调整刚度/质量 |
| 刚重比（EJd/GH²） | ≥ 1.4（整体稳定） | GSSAP 输出 |
| 层刚度比 | ≥ 1（或按规范 ≥0.8/0.9 且薄弱层地震剪力放大） | 竖向规则性 |
| 轴压比 | 墙/柱 ≤ 规范限值 | 超限需加大截面/提高混凝土 |
| 超筋超限警告 | 0 项 | 必须为 0 |

## 5. 结果采集与结构化

- `results.collect_metrics(prj)` → `metrics.json`（summary / floors / drift / horizontal_force / periods）；
- 文本输出统一用 **GBK** 读取（`encoding="gbk", errors="replace"`）；
- 表格化：`structcad.gssap.parse_gssap(txt)` → `Book.gssap(txt)`；解析器已处理：
  两行复合表头、两行交错记录（位移表）、`合计:` 行按显示列回填、`振型 N` 模态块（默认丢弃，保留原文件自带汇总表）。

## 6. 01 计算模型备份 ZIP

必须包含（恢复后可查看与复算）：
- `*.prj` 工程索引；`*.gsp`（几何与配筋数据，通常数 MB）；各标准层数据 `*.1..8 / .p1..p8 / .S1..S8 / .n* / .g*`；
- 荷载与参数文件 `.slb / .swn / .cpd / .ctp`；
- 本轮建模命令 `gsgen_*.cmd`（至少包含 `since` 之后新建的那个）；
- GSSAP 输出 `*_结构信息.txt` 等 txt；
- 本次 `run_manifest.json` 与 `metrics.json`（证明 01 与 02～06 同源同次计算）；
- `README.txt`：模型概况（层数/高度/体系/参数/材料）与恢复方法（解压到 `C:\GSCAD\PRJ\<工程>\`）。
- **不要**把 GSCAD 安装文件、许可文件、赛题原始图纸打进 zip。

## 7. 常见问题
- `model_ok=False` 但 `outputs_ok=True` → 本次只重跑了计算，没重建模型（`.prj` 旧、无新 `gsgen_*.cmd`）：
  回 Phase 2 用 GsGen 从零重建工程并重算，**不要**绕过门禁。
- `fresh_ok=False` 且输出时间停在更早时刻 → 本次 GSSAP 实际未运行 / 未写盘（许可未激活、`gscad.pat` 被改坏、进程被锁）：
  查 `compute.license_state()` 与日志后重跑，**不要**绕过门禁。
- `schema` 报错（旧版 `/1` manifest）→ 用当前版本重新 `create_manifest` / `manifest`。
- `gscad.pat` 被上次运行改坏 → 运行前先备份/恢复为单行 `prj` 路径；
- 进程未退出导致文件被锁 → `pipeline` 的 `_lock_state` 判定 + 确定性清理；
- GSSAP 版本不同 → 调整命令行参数与 `CORE_EVIDENCE_SUFFIXES`（同步更新 `provenance.CORE_OUTPUT_SUFFIXES`）。
