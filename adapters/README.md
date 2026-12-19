# adapters

可选适配器，均为 **Windows** 专用，与核心包 `structcad` 解耦：不安装/不启用时核心 CLI 与 MCP 服务仍可正常使用。

| 目录 | 作用 | 依赖 |
| --- | --- | --- |
| [`uia_agent/`](uia_agent/README.md) | 提权 Windows UI 自动化代理（HTTP 127.0.0.1:8765），可操作高完整性窗口（GSCAD/GSSAP/Revit 等） | Windows、Pillow、管理员权限 |
| [`gscad/`](gscad/README.md) | 广厦 GSCAD 无头计算管线（sscad64 → NSSlab64 → GSSAP）+ GsGen 建模命令客户端 + 结果指标解析 | 本机安装正版广厦 GSCAD（不随仓库分发） |

MCP 服务中的 `uia_agent` 与 `gscad_compute` 两个工具会自动调用这里的代码。
