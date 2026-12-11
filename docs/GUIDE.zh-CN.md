# LogRAM 使用指南与参考手册

[English](GUIDE.md) | 简体中文 · [返回中文首页](../README.zh-CN.md) · [中文官网](https://hbzhsn.github.io/LogRAM/zh/)

本手册汇总 **LogRAM v1.6.3** 的 GUI 操作、Notepad++ 插件安装、快捷键、SSH 远程配置、CLI 命令行、MCP 服务、竞品选型、常见问题与源码构建命令。

---

## GUI 使用

1. 点击**打开**选择日志文件（也支持拖拽打开或从资源管理器直接打开，再次打开的文件会自动转交给现有窗口）。
2. 根据文件编码选择 **UTF-8** 或 **GBK**。
3. 输入关键词并按 `Enter`；按需开启正则（`.*`）、区分大小写（`Aa`）或**高级搜索**（`in(...);notin(...)`）。
4. 点击搜索结果可跳转到原文上下文；点击搜索结果或原文区行号（也可右键选择**固定此行**），可将关键事件按原始行号升序固定至右侧时间线（跨搜索保留，三处行号列同步显示固定标记，原文行不要求是当前搜索命中）。
5. 焦点位于结果区时按 `Ctrl+F` 弹出 VS Code 风格浮动二次查找条，支持点击「全部」在右侧双标签页（固定 / 二次搜索）自由切换。
6. 点击**刷新**重新读取文件，或开启**实时**持续追踪追加内容（Live Tail）。
7. 按住鼠标左键并滚动滚轮可跨页选中文字，松开后按 `Ctrl+C` 或右键选择**复制**。
8. 在右上角**设置**中可调整字体、字号、语言、窗口失焦自动释放内存时长、SSH 方案以及 `.log` / `.txt` 文件关联。

### 常用快捷键（GUI 与 Notepad++ 插件）

| 快捷键 | 独立 GUI | Notepad++ 插件 |
| --- | --- | --- |
| `Ctrl+F` | 聚焦搜索框（焦点在结果区时打开浮动二次查找条） | 聚焦搜索框（焦点在结果区时打开浮动二次查找条） |
| `Ctrl+G` | 跳转到指定行号 | 跳转到指定行号 |
| `F3` / `Shift+F3` | 下一个 / 上一个搜索结果 | 下一个 / 上一个搜索结果 |
| `Esc` | 取消当前加载/搜索，或关闭浮动查找条 | 取消当前加载/搜索，或关闭浮动查找条 |
| `Ctrl+Alt+L` | — | 在 LogRAM 与普通 Notepad++ 编辑区之间切换（可在 Shortcut Mapper 自定义） |
| `Ctrl+O` / `Ctrl+W` / `Ctrl+N` | — | 调用 Notepad++ 打开 / 关闭 / 新建 |
| `Ctrl+Tab` / `Ctrl+Shift+Tab` | — | 切换 Notepad++ 标签 |

### 高级搜索语法

在独立 GUI、Notepad++ 插件与 CLI 中完全通用：

```text
in(error,warning);notin(retry,ignored)
```

包含与排除关键词可为任意文本（中文、Emoji、全角标点等）。可视化弹窗会自动转义 `, ; ( ) \`；手写时用 `\,`、`\;`、`\(`、`\)`、`\\` 表示字面字符。

---

## Notepad++ 大文件日志插件

LogRAM 已收录至 **Notepad++ 官方插件列表**（[PR #1220](https://github.com/notepad-plus-plus/nppPluginList/pull/1220) 与 [PR #1301](https://github.com/notepad-plus-plus/nppPluginList/pull/1301) 已合并；1.6.3 更新已提交 [PR #1329](https://github.com/notepad-plus-plus/nppPluginList/pull/1329)）。

### 方式一：官方 Plugins Admin 一键安装（推荐）

打开 Notepad++（8.9.8.1+，数 GB 日志推荐 x64）→ **插件（Plugins）→ 插件管理（Plugins Admin...）** → 搜索 **`LogRAM`** → 勾选并点击**安装（Install）**。

### 方式二：手动安装（立即升级至 v1.6.3）

1. 查看 NPP 架构（`? → 调试信息`），从 [GitHub Releases](https://github.com/HBZHSN/LogRAM/releases/tag/1.6.3) 下载对应的 `LogRAM.Npp-1.6.3-x64.zip` 或 `LogRAM.Npp-1.6.3-x86.zip`（内置 .NET 8 运行时，免另装）。
2. 关闭 NPP，将 ZIP 中整个 `LogRAM.Npp` 文件夹复制到 NPP 的 `plugins` 目录（升级直接覆盖）。
3. 重启 NPP，像往常一样打开任意 `.log` / `.LOG` 文件即可自动启用 LogRAM 工作区，NPP 自身仅持有极短只读占位（3.06 GB 实测中缓冲仅 `105 字节`、工作集 `77.5 MiB`）。

```text
Notepad++/plugins/LogRAM.Npp/
  LogRAM.Npp.dll
  LogRAM.Npp.Viewer.exe
  ...配套 DLL、运行时与许可证文件
```

> 如手动使用 `*-plugin-admin.zip`，请将其内容解压到 `plugins/LogRAM.Npp/` 目录内，勿直接解压到 `plugins/` 根目录。

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/npp-dark.png" />
  <source media="(prefers-color-scheme: light)" srcset="images/npp-light.png" />
  <img src="images/npp-dark.png" alt="LogRAM Notepad++ 插件界面" width="820" />
</picture>

</div>

编码通过 NPP 菜单的 **UTF-8** 或 **Character sets → Chinese → GB2312** 切换；按 `Ctrl+Alt+L` 随时切回普通编辑器。详细行为与 3.06 GB 实测证据见 [LogRAM.Npp/README.md](../LogRAM.Npp/README.md) 与 [LogRAM.Npp/VALIDATION.md](../LogRAM.Npp/VALIDATION.md)。

---

## SSH 远程日志

独立 GUI（顶部 **SSH**）、Notepad++ 插件（工具栏 **SSH** 或 **Plugins → LogRAM → Open SSH log...**）与 `LogRAM-mcp`（`ssh://主机别名/路径`）均可直接浏览和搜索远端 Linux 日志，无需将数 GB 文件下载到本地。

### 配置与运行方案

1. 本机需要系统 OpenSSH 客户端（`ssh.exe`）。自动读取 `%USERPROFILE%\.ssh\config`（含 `Include` 中的明确别名），沿用端口、用户、`IdentityFile`、`ProxyJump` 与 `ProxyCommand`。
2. 首次连接前在终端运行一次 `ssh 主机别名` 核对主机指纹并配置密钥或 `ssh-agent` 登录（LogRAM 采用非交互认证，不弹出密码框）。
3. 独立 GUI 在「设置 → SSH 方案」、Notepad++ 在 SSH 对话框中选择方案：
   - **Native（默认）**：部署内置的 Linux x64/arm64 Native AOT 工作进程，完整复用本地 SIMD 多核引擎。
   - **Python（自动回退）**：若目标主机架构或 glibc 不兼容 Native，该次连接自动回退至 Python 3.7+ 工作进程（下次新连接仍先尝试 Native，除非显式设为 Python）。底部状态栏显示实际方案与远端版本。
4. 点击「连接 / 浏览」后，路径框支持实时前缀筛选（输入 `/var/log/a` 停顿 250 ms 自动列出匹配项），或直接输入完整路径（支持 `~`）。

### 缓存、护栏与分页

- **远端缓存**：工作进程缓存于 `~/.cache/logram-ssh/`，每次连接校验 SHA-256 与版本，仅缺失或升级时原子上传（依赖 `flock` 与 `sha256sum`）。
- **内存预算**：Native 与 Python 均同时受 Linux 物理可用内存与 cgroup v1/v2 剩余额度约束，强制预留 **20% 或 64 MiB（取较大值）**。状态栏空闲每 2 秒刷新远端可用内存与工作进程 RSS。
- **全量滚动条与自动续页**：搜索显示全部命中数，滚动条按总数规划滑块；向下滚动或直接拖到底部会自动逐批续传（每批最多约 **10 MiB**）。结果区 `Ctrl+F` 二次搜索点击「全部」会先续传剩余结果（支持取消）再筛选；导出包含已加载结果。
- **边界**：单行上限 **16 KiB**（超长标记截断），目录列表最多 **1,000 项**。Native 使用 .NET 正则、Python 使用 `re` 正则，两者每行限时 2 秒。

源码构建 Native SSH 工作进程步骤见 [复验指南](TEST_STYLE.md#构建-native-ssh-工作进程)。

---

## 命令行

`LogRAM-cli` 共用同一搜索引擎，支持 OR（`--any`）、AND（`--all`）、NOT（`--exclude`）、正则、行号范围、上下文、仅计数、JSON 输出与只读基准测试：

```powershell
# 包含 error 或 warning，同时包含 orderId=42，排除 retry，附 3 行上下文并输出 JSON
LogRAM-cli.exe app.log --any error --any warning --all orderId=42 --exclude retry --context 3 --max-count 100 --json

# 统计指定行区间内的命中数
LogRAM-cli.exe app.log timeout --start-line 100000 --end-line 200000 --count-only

# 对本机任意日志执行只读基准测试
LogRAM-cli.exe --benchmark C:\path\large.log --repeat 100 --json
```

运行 `LogRAM-cli.exe --help` 查看全部参数。

---

## MCP 服务

`LogRAM-mcp` 是面向 AI Coding Agent（Claude Desktop、Claude Code、Codex、Cursor、Windsurf、VS Code、OpenCode）的只读 stdio MCP 服务。

- **四个只读工具**（均声明 `readOnlyHint: true`、`destructiveHint: false`）：`search_log`、`read_log`（1–2,000 行）、`list_open_logs`、`close_log`。
- **支持远程 SSH**：直接将 `ssh://主机别名/var/log/app.log` 作为 `path` 传入即可；默认 Native、不可用自动回退 Python，设置 `LOGRAM_SSH_BACKEND=python` 可强制 Python。响应附带 `sshBackend` 与 `sshWorkerVersion` 字段。

### Windows 免依赖单文件

下载 [`LogRAM-mcp.exe`](https://github.com/HBZHSN/LogRAM/releases/download/1.6.3/LogRAM-mcp.exe) 并加入客户端配置：

```json
{
  "mcpServers": {
    "logram": {
      "command": "C:\\path\\to\\LogRAM-mcp.exe"
    }
  }
}
```

### 从源码发布并注册到 Codex

```powershell
dotnet publish LogRAM-mcp/LogRAM-mcp.csproj -c Release -p:PublishProfile=win-x64
.\scripts\install-mcp.ps1 -ConfigureCodex
```

`LogRAM.Core` 与 `LogRAM-mcp` 亦面向跨平台 `net8.0`（Windows / macOS / Linux），SSH 回传上限与 `.NET Tool` 打包详情见 [LogRAM-mcp/README.md](../LogRAM-mcp/README.md)。

---

## 与常见日志工具对比

| 工具 | 平台 | 存储模型 | 数 GB 反复搜索速度 | Notepad++ 插件 | SSH 远程（免下载） | 实时跟随 | MCP 服务 | 编辑能力 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **LogRAM** | Windows（CLI/MCP 源码跨平台） | 本地与 Native SSH 全内存 / Python SSH 远端索引 | **36.5–197.7 ms**（35+ GB/s） | 支持（官方列表） | 支持（Native AOT + Python） | 支持 | 支持（本地 + `ssh://`） | 只读 |
| **klogg / glogg** | Win / macOS / Linux | 磁盘索引 | 较快（受磁盘/页缓存约束） | 不支持 | 不支持 | 支持 | 不支持 | 只读 |
| **LogExpert** | Windows | 磁盘缓冲 | 数 GB 文件一般 | 不支持 | 需插件 / SFTP | 支持 | 不支持 | 只读 |
| **Notepad++ 原生** | Windows | 完整 Scintilla 缓冲 | 数 GB 易卡死或内存溢出 | 宿主自身 | NppFTP（需下载文件） | 监控模式 | 不支持 | 完整编辑 |
| **ripgrep (`rg`)** | Win / macOS / Linux | 流式命令行扫描 | 单次极快，重复查询需重扫 | 不支持 | 手动 SSH 登录 | 不支持 | 不支持 | 只读 |

- 内存充裕且在 Windows 上反复查数 GB 日志、使用 Notepad++、通过 SSH 查远端 Linux 或接入 AI Agent 时，优先选 **LogRAM**。
- 需 macOS/Linux 桌面或极低内存查 20 GB+ 文件时，优先选 **klogg**。
- 终端一次性跨多文件检索时，优先选 **ripgrep**。

---

## 常见问题

### 如何在 Windows 上打开 10 GB 超大日志文件？
下载 64 位 [`LogRAM-win-x64.exe`](https://github.com/HBZHSN/LogRAM/releases/download/1.6.3/LogRAM-win-x64.exe) 或安装 x64 Notepad++ 插件，确保本机空闲物理内存约为文件体积的 1.15–1.3 倍（10 GB 文件建议 16 GB+ 空闲内存）。

### LogRAM 需要多少内存？
本地模式占用约「文件原始字节 + 每行 8 字节索引 + 当前匹配缓存」（约 1.15–1.3× 体积；3.06 GB / 2,121 万行实测工作集约 3.51 GiB；5 GB / 4,310 万行约 5.56 GiB）。多标签页占用会累加；NPP 手动刷新时新旧副本短暂共存。SSH 远程日志索引留在远端 Linux，本机仅占极少内存。

### 中文与 Unicode 搜索为何也能保持极速？
汉字、日韩假名、Emoji、数字等无大小写字符及中英文混合词条直走字节级快速搜索；含非 ASCII 大小写字符或 GBK 查询先用无大小写字节锚点预筛选候选行再解码验证；仅无锚点的复杂 Unicode 查询逐行解码。

### 如何在本机一键复现基准测试？
```powershell
.\benchmarks\run-benchmark.ps1 -Sizes '100MB','1GB','5GB'
```

---

## 从源码构建

需要 [.NET 8 SDK](https://dotnet.microsoft.com/download/dotnet/8.0)。构建 Notepad++ 插件还需 CMake 及 MinGW-w64（x64）或 Visual Studio C++ 编译工具（x86 / ARM64）：

```powershell
# 构建并安装 Notepad++ 插件（自包含 x64）
.\scripts\build-npp.ps1 -Architecture x64
.\scripts\install-npp.ps1 -NotepadDirectory 'C:\Program Files\Notepad++' -Architecture x64

# 运行独立 GUI 或 CLI
dotnet run --project LogRAM/LogRAM.csproj
dotnet run --project LogRAM-cli/LogRAM-cli.csproj -- app.log error

# 发布独立 GUI（自包含 / 框架依赖）与 MCP 服务
dotnet publish LogRAM/LogRAM.csproj -c Release -p:PublishProfile=win-x64
dotnet publish LogRAM/LogRAM.csproj -c Release -p:PublishProfile=win-x64-fd
dotnet publish LogRAM-mcp/LogRAM-mcp.csproj -c Release -p:PublishProfile=win-x64
```

### 自检命令

SSH 协议测试需要本机 Python 3，不连接生产服务器：

```powershell
python -B scripts/test_ssh_agent.py
dotnet run --project LogRAM-cli/LogRAM-cli.csproj -- --ssh-self-test
dotnet run --project LogRAM.Npp.Viewer/LogRAM.Npp.Viewer.csproj -- --self-test
dotnet run --project LogRAM-mcp/LogRAM-mcp.csproj -- --self-test
.\LogRAM\bin\x64\Release\net8.0-windows\LogRAM.exe --ssh-ui-self-test .\LogRAM\bin\ssh-ui-test
```
