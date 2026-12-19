# 02 无头计算、结果采集与结构红线

## 1. 执行（Windows + 正版 GSCAD + 提权代理）

```python
import sys; sys.path.insert(0, "adapters/gscad")
import compute
res = compute.run_gssap(r"C:\GSCAD\PRJ\T_Tower\Tower.prj", timeout=300, verbose=True)
```

管线：`sscad64`（预处理，`gscad.pat = prj + GSSAP`）→ `NSSlab64 /close`（楼板导荷）→
`GSSap64 /c 1`（计算）→ 证据判定完成 → 清理新建进程 → `results.collect_metrics(prj)`。

## 2. 完成证据（缺一不可）

核心输出文件必须存在、非空、时间戳晚于本次开始时间：
`_结构信息.txt`、`_周期和地震作用.txt`、`_结构位移.txt`、`_水平力效应验算.txt`、
`_超筋超限警告.txt`、`_梁柱坐标.txt`、`_调整后基本组合内力.txt`、`_墙柱底内力包络.txt`、`_gsp_design.db`。

## 3. 结构红线（必须全部满足，否则回建模）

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

## 4. 结果采集与结构化

- `results.collect_metrics(prj)` → `metrics.json`（summary / floors / drift / horizontal_force / periods）；
- 文本输出统一用 **GBK** 读取（`encoding="gbk", errors="replace"`）；
- 表格化：`structcad.gssap.parse_gssap(txt)` → `Book.gssap(txt)`；解析器已处理：
  两行复合表头、两行交错记录（位移表）、`合计:` 行按显示列回填、`振型 N` 模态块（默认丢弃，保留原文件自带汇总表）。

## 5. 01 计算模型备份 ZIP

必须包含（恢复后可查看与复算）：
- `*.prj` 工程索引；`*.gsp`（几何与配筋数据，通常数 MB）；各标准层数据 `*.1..8 / .p1..p8 / .S1..S8 / .n* / .g*`；
- 荷载与参数文件 `.slb / .swn / .cpd / .ctp`；
- 建模命令 `gsgen_*.cmd`；
- GSSAP 输出 `*_结构信息.txt` 等 txt；
- `README.txt`：模型概况（层数/高度/体系/参数/材料）与恢复方法（解压到 `C:\GSCAD\PRJ\<工程>\`）。
- **不要**把 GSCAD 安装文件、许可文件、赛题原始图纸打进 zip。

## 6. 常见问题
- `gscad.pat` 被上次运行改坏 → 运行前先备份/恢复为单行 `prj` 路径；
- 进程未退出导致文件被锁 → `pipeline` 的 `_lock_state` 判定 + 确定性清理；
- GSSAP 版本不同 → 调整命令行参数与 `CORE_EVIDENCE_SUFFIXES`。
