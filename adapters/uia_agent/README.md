# uia_agent — 提权 Windows UI 自动化代理

Windows 的 UIPI 机制会阻止普通完整性级别（Medium）进程向高完整性（High）窗口发送点击/键盘消息。
很多工程软件（广厦 GSCAD/GSSAP、Revit、AutoCAD 等）以管理员身份运行，普通脚本无法驱动其界面。
本代理以 **最高权限** 运行一个本地 HTTP 服务，把鼠标/键盘/窗口/进程操作暴露为简单 JSON 接口。

## 启动

在 **管理员 PowerShell** 中（或由脚本触发 UAC）：

```powershell
.\ensure_agent.ps1            # 已运行则直接返回 ping；否则经 UAC 注册计划任务并启动
.\ensure_agent.ps1 -Restart   # 强制重启
```

`start_agent.ps1` 会注册计划任务 `StructCadUiaAgent`（`RunLevel=Highest`、`LogonType=Interactive`），
这样代理在 UAC 提权后仍能长期驻留，且不会弹出控制台窗口。

可选环境变量：

| 变量 | 说明 | 默认 |
| --- | --- | --- |
| `STRUCTCAD_PYTHON` | 运行代理的 Python（建议 `pythonw.exe`） | 自动查找 `pythonw.exe` / `python.exe` |
| `STRUCTCAD_UIA_PORT` | 监听端口 | `8765` |
| `STRUCTCAD_UIA_URL` | 客户端访问地址 | `http://127.0.0.1:8765` |
| `STRUCTCAD_SHOTS` | 截图保存目录 | `~/.structcad/shots` |
| `STRUCTCAD_UIA_TASK` | 计划任务名 | `StructCadUiaAgent` |

## 使用

命令行：

```powershell
python ui.py ping
python ui.py windows
python ui.py screenshot name=demo window="广厦结构CAD主菜单"
python ui.py click x=617 y=164
python ui.py key combo="ctrl+s"
python ui.py type text="hello"
python ui.py spawn exe="C:\GSCAD\sscad64.exe" cwd="C:\GSCAD" wait=3
```

或通过核心包的 MCP 工具 / CLI：

```bash
python -m structcad agent ping
python -m structcad agent windows
```

Python：

```python
from ui import ui, ensure_agent
ensure_agent()
print(ui("windows"))
ui("click", x=100, y=200)
```

## 支持的操作（POST `/cmd`，字段 `op`）

| op | 参数 | 说明 |
| --- | --- | --- |
| `ping` | — | 返回 pid、是否管理员 |
| `windows` | — | 枚举可见顶层窗口（hwnd、pid、标题、类名、矩形、最小化/最大化） |
| `screenshot` | `name`, `window?` / `hwnd?`, `method?="printwindow"` | 截屏保存到 `STRUCTCAD_SHOTS`；`printwindow` 用 PrintWindow 抓取窗口 |
| `click` | `x, y, button?, count?` | 鼠标点击 |
| `move` / `drag` / `scroll` | `x,y` / `x1,y1,x2,y2` / `x,y,delta` | 鼠标移动/拖拽/滚轮 |
| `key` | `combo`（如 `ctrl+s`、`enter`） | 组合键 |
| `type` | `text` | 逐字符 Unicode 输入 |
| `paste` | `text` | 经剪贴板粘贴（对中文更稳） |
| `clipboard_set` / `clipboard_get` | `text` | 读写剪贴板 |
| `focus` | `title?` / `hwnd?` / `pid?`, `restore?`, `maximize?` | 置前窗口（Alt 键绕过前台锁定） |
| `move_window` / `win_show` / `close` | `hwnd`, … | 移动/显示状态/关闭窗口 |
| `spawn` | `exe, args?, cwd?, wait?` | 以提权身份启动独立进程 |
| `kill` | `pid` | 结束进程 |
| `run` | `command, cwd?, timeout?, shell?` | 以提权身份运行命令并返回输出 |
| `procs` | — | 列出进程（PID/父 PID/名称/命令行） |
| `sleep` | `sec` | 等待 |

## 安全提示

- 代理只监听 `127.0.0.1`，不要做端口转发或暴露到公网。
- 代理以管理员身份执行任意 `run` / `spawn` 命令，请仅在受信任的本机使用。
- 不使用时可 `Stop-ScheduledTask -TaskName StructCadUiaAgent` 并结束对应 python 进程。

## 文件

- `agent.py` — HTTP 服务与所有操作实现（单文件，无第三方依赖除 Pillow）
- `ui.py` — 客户端（`ui(op, **kw)`、`ensure_agent()`）
- `winshot.py` — 独立的 PrintWindow 截窗口小工具
- `start_agent.ps1` / `ensure_agent.ps1` — 计划任务注册与启动脚本
