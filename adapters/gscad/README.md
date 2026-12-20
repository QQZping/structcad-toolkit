# gscad — 广厦 GSCAD / GSSAP 无头计算管线与建模客户端

> **需要本机安装正版广厦 GSCAD 并具备有效许可。** 本目录只包含自动化代码，不包含 GSCAD 的任何
> exe / dll / 许可文件。

## 组成

| 文件 | 作用 |
| --- | --- |
| `pipeline.py` | 一步式无人值守计算：`sscad64` 预处理 → `NSSlab64 /close` 楼板导荷 → `GSSap64 /c 1` 计算；基于输出文件证据判定完成、确定性清理进程、收集结果 |
| `compute.py` | 对外 API：`license_state()` / `ensure_license()` / `run_gssap(prj)` / `outputs(prj)` |
| `results.py` | 解析 GSSAP 文本输出（结构信息、位移、周期、地震作用、水平力、内外力平衡等）为指标 JSON |
| `model.py` | `Model` 类：把结构模型 IR 写成 `GsGen` 命令流并调用 `GsGen.exe` 生成 `.prj/.gsp` |
| `hidden_run.py` | 在独立不可见桌面启动 GUI 子系统程序（sscad64/GSSAP 等），自动确认弹窗、记录窗口标题/对话框文字、按证据判定完成 |
| `gsgen/*.cs` | `GsGen.exe` 的 C# 源码（建模命令解释器，调用 GSCAD 的 `GsData64.dll`） |

## 环境变量

| 变量 | 说明 | 默认 |
| --- | --- | --- |
| `GSCAD_HOME` | GSCAD 安装目录（含 `sscad64.exe`、`GSSap64.exe`、`NSSlab64.exe`、`gscad.pat`、`GsData64.dll`） | `C:\GSCAD` |
| `STRUCTCAD_WORK` | 工作目录（`logs/`、`results/`） | `~/.structcad` |
| `STRUCTCAD_PYTHON` | 管线内部再启动 `hidden_run.py` 用的 Python | `sys.executable` |
| `STRUCTCAD_GSGEN` | `GsGen.exe` 路径 | `adapters/gscad/gsgen/bin/GsGen.exe` |
| `STRUCTCAD_PRJ` | 云许可登录时 `gscad.pat` 使用的工程路径 | `GSCAD_HOME\PRJ` 下第一个 `.prj` |
| `STRUCTCAD_UIA_URL` / `STRUCTCAD_UIA_TASK` | 提权代理地址 / 计划任务名 | `http://127.0.0.1:8765` / `StructCadUiaAgent` |

## 使用

前置条件：

1. 本机安装 GSCAD，且 `GSCAD_HOME` 指向其安装目录；
2. 已启动提权 UI 代理（`..\uia_agent\ensure_agent.ps1`），因为管线需要通过代理在隐藏/交互桌面上
   启动高完整性进程、枚举/结束进程；
3. Python 依赖：`pymupdf`（核心包已含）；`psutil` 可选（仅用于进程存活判断，缺失时自动降级）。

运行：

```python
import sys
sys.path.insert(0, "adapters/gscad")
import compute
res = compute.run_gssap(r"C:\GSCAD\PRJ\T_Tower\Tower.prj", timeout=300, verbose=True)
print(res["ok"], res["steps"], res["metrics"])
```

或命令行：

```powershell
python adapters\gscad\pipeline.py C:\GSCAD\PRJ\T_Tower\Tower.prj --timeout 300 --verbose
python adapters\gscad\results.py  C:\GSCAD\PRJ\T_Tower\Tower.prj metrics.json
```

通过 MCP：工具 `gscad_compute`，参数 `prj`、`timeout`、`manifest_out`、`since`（`since` 为建模前记录的
开始时刻；不传时默认取调用时刻，模型早于该时刻会 `model_ok=False`）。

## 管线步骤说明

1. 写入 `gscad.pat`：`<prj 路径>\r\nGSSAP\r\n`（预处理模式），通过代理在隐藏桌面启动 `sscad64.exe`，
   以进度日志 + 结果文件时间戳/大小稳定作为完成证据，随后结束进程；
2. 写入 `<prj>\r\nAutoClose\r\n`，启动 `NSSlab64.exe /close` 完成楼板导荷并自动退出；
3. 写入 `<prj>\r\n`，启动 `GSSap64.exe /c 1` 计算，等待核心输出文件（`_结构信息.txt`、`_周期和地震作用.txt`、
   `_结构位移.txt`、`_水平力效应验算.txt`、`_超筋超限警告.txt` 等）生成且稳定；
4. 恢复 `gscad.pat` 为原始内容，清理本步骤新建的 GSCAD 进程，调用 `results.collect_metrics(prj)` 汇总指标。

> 不同 GSCAD 版本的命令行参数/输出文件名可能不同，若你的版本不匹配，请调整 `pipeline.py` 中的
> `CORE_EVIDENCE_SUFFIXES`、命令行参数与 `results.py` 的正则。

## GsGen（建模命令客户端）

`model.py` 生成形如 `INIT / WORKNAMES / SET / LAYERS / WALL / BEAM / SLAB / WRITE / DONE` 的命令文件
（GBK 编码），由 `GsGen.exe` 读取并调用 `GsData64.dll` 写入 GSCAD 工程。

**无需 Visual Studio**：仓库已随附由 `gsgen/*.cs` 编译好的 `gsgen/bin/GsGen.exe`（x64）。
GSCAD 自带的运行库（`GsData64.dll` 与 MFC 9.0 DLL）不随仓库分发，首次使用运行一次：

```powershell
python adapters\gscad\prepare_gsgen.py
```

脚本会从本机 `%GSCAD_HOME%`（默认 `C:\GSCAD`）自动查找并复制 `GsData64.dll`（优先
`RevitCAD\<版本>\x64\GsData64.dll`）与 `Microsoft.VC90.MFC\mfc90*.dll` 到 `gsgen/bin/`，
并运行 `GsGen.exe` 打印 usage 校验，输出 `READY` 即可。

如需重新编译（可选）：用 .NET Framework 4.x x64 编译 `gsgen/*.cs`（`CssCadInterface.cs` 为 GSCAD
类型库生成的互操作声明，命名空间 `GsRevit`），产物放回 `gsgen/bin/GsGen.exe`，或设置 `STRUCTCAD_GSGEN`。

## 已知引擎限制与容错（真实工程总结）

| 项 | 说明 | 已固化处理 |
| --- | --- | --- |
| 板跨度 | `FormAPlanSlab` 板短边 ≤ 2.0m 时 GSSAP 弹 `nFreeDOF=0` 挂住 | `Model.slab` 校验 `SLAB_MIN_SIDE=2.05` 并抛 `ValueError` |
| 板顶点数 | ≥16 个顶点导致堆损坏 `0xC0000374` | `Model.slab` 校验 `SLAB_MAX_PTS=14` |
| GSP 分解失败 | `-20/-21` → 进程 `0xC0000409`；多因相邻层墙/板/梁不自洽 | `model.RC_NOTES`/`rc_note()` 翻译退出码并写入 report |
| 工程恢复弹窗 | 上次崩溃残留 `<prj>/Back`，下次 `sscad64` 弹“工程恢复”并被无限点击 | `pipeline._clean_recovery()` 启动前删除 `Back/`；`hidden_run` 同对话框点击 >10 次判 `dialog_stuck` 终止 |
| `OK AXIS 0` | 轴线命令返回 0，属正常 | 不影响计算 |
| 失败诊断 | 失败信息现在包含退出码释义与弹窗文本 | `report["errors"]` 里 `exit_code=0x...`、`dialogs=[...]`、`runner: ...` |
| 计算时长 | 34 层真实模型约 7~10 分钟 | `run_gssap(timeout=...)` 建议按层数取 600~1500s |

## 新鲜度与溯源（必须）

每次交付前必须**从零重建模型并重新运行 GSSAP**，不得复用历史模型或历史输出：

```python
import time, compute
from structcad import provenance
since = time.time()                      # 建模开始时刻：必须在 GsGen 建模之前记录
# ... 用 model.Model 写 gsgen_*.cmd 并调用 GsGen.exe 从零生成 .prj/.gsp ...
res = compute.run_gssap(prj, timeout=300)
man = provenance.create_manifest(prj, since=since, metrics=res["metrics"])
assert man["fresh_ok"], "model or GSSAP outputs are stale — rebuild model / rerun compute"
```

`run_manifest.json`（schema `structcad-run-manifest/2`）记录：
- `outputs_ok`：9 个核心输出文件存在、非空、mtime ≥ `since`；
- `model_ok`：`.prj/.gsp` 存在、非空、mtime ≥ `since`，且至少有一个 `gsgen_*.cmd` 写于 `since` 之后；
- `fresh_ok = outputs_ok and model_ok`，以及模型文件与输出的 SHA-256、指标与 QA 报告。

`provenance.verify_manifest()`（或 `python -m structcad verify run_manifest.json`）会在 QA 门禁中
再次校验输出与模型未被替换、修改时间晚于本次开始时刻、且本轮确有新建模命令；旧模型只重跑计算会得到
`model_ok=False` 并直接 FAIL。

## 许可与合规

- 本目录代码仅用于自动化操作已获得授权的 GSCAD 安装；
- 请遵守广厦软件许可协议，不要将 GSCAD 的二进制、DLL 或授权文件提交到本仓库；
- `compute.ensure_license()` 中的云许可登录（`GsMainExNet.exe -login gscloud`）仅为示例逻辑，按实际许可方式调整。
