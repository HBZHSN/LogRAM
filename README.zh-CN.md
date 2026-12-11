<div align="center">

<img src="LogRAM.png" alt="LogRAM 图标" width="128" />

# LogRAM — Windows 高性能大文件日志查看与分析工具

**免费开源的 Windows 数 GB 级日志查看与搜索引擎** — 全内存 SIMD / 多核高速检索、实时跟随、SSH 远程 Linux 日志、Notepad++ 官方列表插件、CLI 命令行与 AI Agent MCP 服务。

[English](README.md) | 简体中文

[![最新版本](https://img.shields.io/github/v/release/HBZHSN/LogRAM?label=Release&color=2563EB)](https://github.com/HBZHSN/LogRAM/releases/latest)
[![官网文档](https://img.shields.io/badge/Website-官网与基准测试-0284C7)](https://hbzhsn.github.io/LogRAM/zh/)
[![Notepad++ Plugins Admin](https://img.shields.io/badge/Notepad%2B%2B-Plugins%20Admin%201.6.3-16A34A?logo=notepad%2B%2B&logoColor=white)](#notepad-大文件日志插件)
[![总下载量](https://img.shields.io/github/downloads/HBZHSN/LogRAM/total?label=Downloads&color=0EA5E9)](https://github.com/HBZHSN/LogRAM/releases)
[![平台](https://img.shields.io/badge/Platform-Windows%2010%2F11-0078D6)](#系统要求)
[![MCP 服务](https://img.shields.io/badge/MCP-stdio%20Server-7C3AED)](#mcp-服务)
[![许可证: MIT](https://img.shields.io/github/license/HBZHSN/LogRAM?color=64748B)](LICENSE)

</div>

**LogRAM**（`HBZHSN/LogRAM`）将本地日志完整加载到内存，通过字节级 SIMD 指令、多核并行扫描与虚拟化渲染处理普通文本编辑器难以打开的数 GB 日志。它提供 **四种使用入口并共用同一套搜索引擎**：**Notepad++ 插件**（已收录至官方 Plugins Admin 列表）、**免安装独立 GUI**、**CLI 命令行工具** 以及 **面向 AI Agent 的内存缓存 stdio MCP 服务**。

最新发布：[LogRAM 1.6.3](https://github.com/HBZHSN/LogRAM/releases/tag/1.6.3) · [Notepad++ 插件 1.6.3](https://github.com/HBZHSN/LogRAM/releases/tag/npp-1.6.3) · Notepad++ 官方插件列表：[PR #1220](https://github.com/notepad-plus-plus/nppPluginList/pull/1220) 与 [PR #1301](https://github.com/notepad-plus-plus/nppPluginList/pull/1301)（均已合并）。

| 使用方式 | 适合的场景 | 快速入口 |
| --- | --- | --- |
| **Notepad++ 插件** | 在 NPP 中直接打开数 GB `.log`、无卡顿筛选并查看上下文 | [Plugins Admin 安装](#notepad-大文件日志插件) |
| **独立 GUI** | 多标签查日志、行号固定时间线、实时跟随与 SSH 远程浏览 | [下载](#安装与下载) · [GUI 使用](#gui-使用) |
| **CLI（`LogRAM-cli`）** | 终端查询、组合过滤、结果计数与 JSON 自动化输出 | [命令行](#命令行) |
| **MCP（`LogRAM-mcp`）** | AI Coding Agent 反复搜索数 GB 日志并按行精准读取 | [MCP 服务](#mcp-服务) |

<div align="center">

<img src="docs/images/gui-light.png" alt="独立 GUI 浅色主题：原文、搜索条件与结果上下文" width="49%" />
<img src="docs/images/gui-dark.png" alt="独立 GUI 深色主题：同一演示日志的搜索结果与固定行" width="49%" />

</div>

## 为什么选择 LogRAM？

- **为数 GB 日志的「反复交互排查」而生**：文件载入内存并建立行索引后，后续每一次关键词、正则或包含/排除组合搜索都在内存中借助 SIMD 与多核并行完成，通常在数十毫秒内返回，无需反复读盘。
- **深度融入 Notepad++ 且不拖垮宿主内存**：打开 `.log` / `.LOG` 时在宿主加载阶段自动分流，NPP 编辑器仅保留极短的只读提示（3 GB 实测中 NPP 工作集仅 77.5 MiB），正文与检索完全交给独立后台进程。
- **通过 SSH 浏览远程 Linux 大日志**。复用 `%USERPROFILE%\.ssh\config` 与系统 `ssh.exe`，可选 Python 3.7+ 或复用本地搜索引擎的 Native 工作进程。索引与搜索均在远端执行，受 Linux 与 cgroup 内存预算保护。
- **人机共用同一引擎**：桌面 GUI、Notepad++、终端 CLI 与 AI Agent（MCP）共用相同的多条件搜索与编码处理逻辑。
- **坦诚的架构取舍**：本地模式会完整驻留内存并建立行索引，用内存换取多次查询的极致响应；如果机器可用内存紧张或只需要一次性命令行扫描，`ripgrep` 或基于磁盘索引的 `klogg` 可能更合适。

## 实测性能参考

以下为公开可复现自动化基准测试实测数据（[benchmarks/RESULTS.md](benchmarks/RESULTS.md) · [run-benchmark.ps1](benchmarks/run-benchmark.ps1)），测试环境为 Windows 11、Intel Core Ultra 7 270K Plus (24C/24T)、63.4 GiB 内存（热 OS 页缓存，所有命中数已与 `ripgrep 15.2.0` 校验完全一致）：

| 文件大小 | 行数 | 首次加载 | 100 次连续中位数 | 100 次平均吞吐 | 100 次查询总耗时 vs `ripgrep`（含加载） | MCP 缓存 `search_log` / `read_log` | 内存工作集 RSS |
| --- | ---: | ---: | ---: | ---: | --- | --- | ---: |
| **100 MB** | 862,068 | `79.1 ms` | `52.2 ms` | `2.57 GB/s` | `3.97 s` vs `~5.36 s`（**约快 1.4×**） | `12.9 ms` / `0.14 ms` | `142.5 MiB` |
| **1 GB** | 8,620,675 | `653.3 ms` | **`36.5 ms`** | **`36.4 GB/s`** | **`3.40 s` vs `~43.38 s`（约快 12.8×）** | **`27.0 ms`** / `0.22 ms` | `1,162.9 MiB` |
| **5 GB** | 43,103,374 | `2,965.8 ms` | **`197.7 ms`** | **`35.7 GB/s`** | **`16.97 s` vs `~226.22 s`（约快 13.3×）** | **`85.7 ms`** / `0.15 ms` | `5,696.7 MiB` |

> 另在 Notepad++ 8.9.8.1 x64 中对本机约 3.06 GB（`21,217,913` 行）真实只读日志完成完整回归（[LogRAM.Npp/VALIDATION.md](LogRAM.Npp/VALIDATION.md#真实大日志)）：加载 `3.674 秒`，搜索 `0.045–0.072 秒`，NPP 宿主编辑缓冲区仅占 `105 字节`（工作集 `77.5 MiB`）。耗时受硬件与系统缓存影响，不构成通用承诺；单次流式扫描或单次正则查询在 `ripgrep` 中仍然更快。

上表测的是搜索引擎本身。下面单独测 AI Agent 通过 MCP 干活时的表现。

### MCP 给 AI Agent 用：工具调用快约 12.7 倍，tokens 省 23%

2026-12-11 在同一真实日志（约 1.4 GB / 9,779,455 行）上跑了 10 轮配对测试：同一个模型（Darwin 180B，最高 thinking）回答同一套 4 题多搜索任务，一组只能用 LogRAM MCP，另一组禁用 MCP、只能用 shell 搜索。下面的工具耗时是搜索/读取命令的实际执行时间（同题、同机）：

| 指标（10 轮） | LogRAM MCP | shell 搜索 |
| --- | ---: | ---: |
| 工具耗时（每轮中位数） | **5.0 秒** | 58.0 秒 |
| 工具耗时（总量） | 53.2 秒 | 817.5 秒 |
| tokens 用量（输入+输出+推理） | 4,330,273 | 5,647,079（−23%） |
| 模型化费用 | **¥3.76** | ¥4.98（−24%） |
| 步数 | 135 | 153 |

MCP 在 10/10 轮都更快。费用按输入 ¥0.80/M、输出与推理 ¥2.70/M 模型化计算（本地接口未上报缓存 tokens）。逐轮明细见 [benchmarks/RESULTS.md](benchmarks/RESULTS.md) 第 4 节，原始逐会话数据见 [agent-benchmark-2026-12-11.json](benchmarks/agent-benchmark-2026-12-11.json)。

在本机一键复现基准测试：

```powershell
# 运行 100 MB / 1 GB / 5 GB 自动化测试套件（LogRAM + MCP + 自动检测 ripgrep）
.\benchmarks\run-benchmark.ps1 -Sizes '100MB','1GB','5GB'

# 或直接对本机任意真实日志执行只读基准测试
dotnet run --project LogRAM-cli/LogRAM-cli.csproj -c Release -- --benchmark 'C:\path\large.log' --repeat 100
```

## 与常见日志查看工具的对比

| 工具 | 平台 | 存储模型 | 数 GB 反复搜索速度 | Notepad++ 插件 | SSH 远程（免下载） | 实时跟随 | MCP 服务 | 编辑能力 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **LogRAM** | Windows | 本地与 Native SSH 全内存 / Python SSH 远端索引 | 极快（内存 + SIMD + 多核） | 支持（官方列表） | 支持（Python 或 Native） | 支持 | 支持（内存缓存） | 只读 |
| **klogg / glogg** | Win / macOS / Linux | 磁盘索引 | 较快（受磁盘/页缓存约束） | 不支持 | 不支持 | 支持 | 不支持 | 只读 |
| **LogExpert** | Windows | 磁盘缓冲 | 数 GB 文件一般 | 不支持 | 需第三方插件/SFTP | 支持 | 不支持 | 只读 |
| **Notepad++ 原生** | Windows | 完整编辑缓冲区 | 数 GB 易卡死或内存溢出 | 宿主自身 | NppFTP（需下载文件） | 监控模式 | 不支持 | 完整编辑 |
| **ripgrep (`rg`)** | Win / macOS / Linux | 流式命令行扫描 | 单次极快，重复查询需重扫 | 不支持 | 需手动 SSH 登录 | 不支持 | 不支持 | 只读 |

- 需要在 Windows 上对数 GB 日志反复搜索、串联固定关键行、在 Notepad++ 中无感打开 `.log`、SSH 免下载看远端日志或接入 AI Agent，且内存充裕时，优先选 **LogRAM**。
- 需要跨平台（macOS / Linux）或严格限制内存占用时，推荐 **klogg**。
- 仅做终端一次性多文件检索时，推荐 **ripgrep**；需要修改编辑小日志时，在 LogRAM 插件内按 `Ctrl+Alt+L` 即可随时切回 Notepad++ 原生编辑区。

## 主要功能

- 打开并搜索数 GB 大型日志文件；独立 GUI 在加载前检查可用物理内存。
- 多标签页浏览，并将资源管理器中再次打开的文件转交给现有窗口。
- 支持纯文本、正则表达式、区分大小写和包含/排除组合搜索（`in(...);notin(...)`）。
- 搜索结果流式显示并支持随时取消；支持点击搜索结果或原文行号（也可右键该行）固定关键行至右侧（跨搜索持久保留并按行号升序排列，三处行号列同步显示固定标记）、结果区内 `Ctrl+F` 浮动二次查找与右侧双标签切换，以及跳转到原文与导出。
- 支持手动刷新与实时读取追加内容（Live Tail）。
- 支持 UTF-8 和 GBK（GB2312）编码。
- 独立 GUI 与 Notepad++ 插件均可通过 SSH 浏览 Linux 远程日志；索引、搜索和刷新在远程执行，只回传当前页和有限匹配内容。
- 提供最近文件、搜索历史、行号跳转（`Ctrl+G`）、结果上下文、深浅主题以及简体中文/英文界面。
- 提供 Notepad++ 插件、独立 GUI、CLI 命令行和 stdio MCP 服务四种入口。

## 系统要求

- Windows 10 1809（build 17763）或更高版本
- 独立程序源码支持 x64、x86 或 ARM64；现有独立 GUI / CLI / MCP 发行包为 x64
- Notepad++ 插件需要 NPP 8.9.8.1 或更高版本，提供 x64 / x86 包，必须与 NPP 宿主架构一致
- 足够容纳日志文件及行索引的可用内存

LogRAM 会把每个已打开的本地文件完整加载到内存，因此多标签页的内存占用会累加。除正文外，还需为行索引和匹配结果预留内存；数 GB 日志建议使用 **x64**。

## 安装与下载

### 1. Notepad++ 插件（1.6.3）

LogRAM 已正式收录至 **Notepad++ 官方插件列表**（[PR #1220](https://github.com/notepad-plus-plus/nppPluginList/pull/1220) 首次收录；[PR #1301](https://github.com/notepad-plus-plus/nppPluginList/pull/1301) 已于 2026-11-25 更新至 **1.5.0**）：

- **推荐方式（Plugins Admin 一键安装）**：打开 Notepad++ → **插件（Plugins）→ 插件管理（Plugins Admin...）** → 搜索 **`LogRAM`** → 勾选并点击 **安装（Install）**。*（若本机当前 NPP 版本自带的插件列表尚未同步到 1.6.3，可直接使用下方手动包立即升级。）*
- **手动安装包**（已内置 .NET 8 运行时，无需额外安装）：

| 文件 | 下载 | 安装方式 |
| --- | --- | --- |
| `LogRAM.Npp-1.6.3-x64.zip` | [x64 下载](https://github.com/HBZHSN/LogRAM/releases/download/npp-1.6.3/LogRAM.Npp-1.6.3-x64.zip) | 手动安装，数 GB 日志强烈建议选择 x64 |
| `LogRAM.Npp-1.6.3-x86.zip` | [x86 下载](https://github.com/HBZHSN/LogRAM/releases/download/npp-1.6.3/LogRAM.Npp-1.6.3-x86.zip) | 用于 32 位 NPP |
| `*-plugin-admin.zip` | [发行页](https://github.com/HBZHSN/LogRAM/releases/tag/npp-1.6.3) | Plugins Admin 专用结构；手动使用时请解压到 `plugins/LogRAM.Npp/` |

### 2. 独立 GUI、CLI 与 MCP 服务（1.6.3）

均为免安装便携单文件程序，下载后直接运行即可：

| 文件 | 运行环境 | 适用场景 |
| --- | --- | --- |
| [LogRAM-win-x64.exe](https://github.com/HBZHSN/LogRAM/releases/download/1.6.3/LogRAM-win-x64.exe) | 已包含 .NET 8 运行时 | 推荐，大多数电脑下载后可直接运行 |
| [LogRAM-win-x64-fd.exe](https://github.com/HBZHSN/LogRAM/releases/download/1.6.3/LogRAM-win-x64-fd.exe) | 需要 [.NET 8 Desktop Runtime](https://dotnet.microsoft.com/download/dotnet/8.0) | 体积更小（约 14 MB） |
| [LogRAM-cli.exe](https://github.com/HBZHSN/LogRAM/releases/download/1.6.3/LogRAM-cli.exe) | 自包含发行包 | 命令行查询、脚本批处理与 JSON 输出 |
| [LogRAM-mcp.exe](https://github.com/HBZHSN/LogRAM/releases/download/1.6.3/LogRAM-mcp.exe) | 自包含发行包 | AI 客户端 stdio MCP 集成 |

### 3. 包管理器清单（WinGet & Scoop）

已通过 `winget validate` 校验的 WinGet 清单（`HBZHSN.LogRAM`）与 Scoop 清单（`logram.json`）均维护于 [packaging/README.md](packaging/README.md)。

## Notepad++ 大文件日志插件

**方式一（推荐，Plugins Admin）：** 打开 **插件 → 插件管理（Plugins Admin）**，搜索 `LogRAM` 并安装。

**方式二（手动安装 / 抢先体验最新包）：**
1. 查看 NPP 的架构（`? → 调试信息`），下载对应的 x64 或 x86 手动安装包。
2. 关闭 NPP，将 ZIP 中整个 `LogRAM.Npp` 文件夹复制到 NPP 的 `plugins` 目录；更新时覆盖原插件文件夹。
3. 重启 NPP，用自带的“文件 → 打开”、最近文件或文件标签打开 `.log` / `.LOG`，自动显示 LogRAM 工作区。

```text
Notepad++/plugins/LogRAM.Npp/
  LogRAM.Npp.dll
  LogRAM.Npp.Viewer.exe
  ...配套 DLL、运行时与许可证文件
```

上栏显示原文与上下文，下栏显示搜索结果（支持右侧可折叠分栏展示固定行与二次搜索结果）。搜索框位于下栏顶部，操作分为搜索、搜索选项（`.*`、`Aa`、`高级/Adv`）、刷新 / 实时 / `SSH`、行号跳转、结果导航 / 导出五组；也可从 **Plugins → LogRAM → Open SSH log...** 打开远程日志。

<div align="center">

<img src="docs/images/npp-light.png" alt="NPP 插件浅色中文界面：上下两栏与分组图标工具栏" width="49%" />
<img src="docs/images/npp-dark.png" alt="NPP 插件深色界面：原文上下文和搜索结果" width="49%" />

</div>

`.log` 正文直接由 LogRAM 后台载入内存，NPP 编辑器只保留简短的只读提示。文件打开、关闭、标签切换和最近文件仍使用 NPP；编码通过 NPP 的 UTF-8 或 Character sets → Chinese → GB2312 菜单选择。`Ctrl+Alt+L` 切换 LogRAM / 普通编辑区，快捷键可在 NPP Shortcut Mapper 中修改。

| 快捷键 | 插件内的功能 |
| --- | --- |
| `Ctrl+O` / `Ctrl+W` / `Ctrl+N` | 调用 NPP 打开 / 关闭 / 新建 |
| `Ctrl+Tab` / `Ctrl+Shift+Tab` | 切换 NPP 标签 |
| `Ctrl+F` / `Ctrl+G` | 聚焦搜索（结果区内为二次查找）/ 行号跳转 |
| `F3` / `Shift+F3` | 下一 / 上一结果 |
| `Ctrl+Alt+L` | 切换 LogRAM 与普通 NPP 编辑区 |
| `Esc` | 取消当前操作 / 关闭浮动查找条 |

详细功能、内存行为与使用边界见 [插件说明](LogRAM.Npp/README.md)，测试依据见 [验证记录](LogRAM.Npp/VALIDATION.md)。本页截图均使用生成的演示日志。

## GUI 使用

1. 点击“打开”选择日志文件。
2. 根据文件编码选择 UTF-8 或 GBK。
3. 输入关键词并按 `Enter`；需要时启用正则、区分大小写或高级搜索。
4. 点击搜索结果可跳转到原文；点击搜索结果或原文（顶部日志）的行号（也可右键该行选择“固定此行”）可将关键行固定至右侧时间线（跨搜索保留，原文区同步显示固定标记），不需要该行是当前搜索命中；在结果区内按 `Ctrl+F` 可进行二次查找；“刷新”重新读取文件，“实时”持续读取追加内容。
5. 按住左键时转动滚轮可跨页选中文字。松开后按 `Ctrl+C` 或右键选择“复制”。

常用快捷键：

| 快捷键 | 功能 |
| --- | --- |
| `Ctrl+F` | 聚焦搜索框（焦点在结果区时打开浮动二次查找条） |
| `Ctrl+G` | 跳转到指定行 |
| `F3` / `Shift+F3` | 下一个 / 上一个搜索结果 |

高级搜索支持“包含任一”和“排除任一”，也可直接使用以下语法：

```text
in(error,warning);notin(retry,ignored)
```

包含与排除关键词可为任意文本，包括中文、Emoji 与全角标点；可视化弹窗生成的语法会自动转义关键词中的 `, ; ( ) \`，手写时也可用 `\,`、`\;`、`\(`、`\)`、`\\` 表示这些字符。

## SSH 远程日志

1. 本机需要系统 OpenSSH 客户端（`ssh.exe`）。独立 GUI 在「设置 → SSH 方案」选择，Notepad++ 在 SSH 对话框内选择。默认 **Native**，需要客户端包含与远端 Linux 架构和 glibc 兼容的工作进程；Native 不可用时该次连接自动回退 **Python**（远端需 Python 3.7+），每次新连接仍先尝试 Native，除非方案设置为 Python。底部状态栏显示当前实际使用的方案。
2. 在 `%USERPROFILE%\.ssh\config` 配置主机。程序使用系统 `ssh.exe -F`，沿用端口、用户、IdentityFile、ProxyJump / ProxyCommand 等配置；主机列表也读取 `Include` 文件中的明确别名，可手动输入主机。
3. 先在终端执行 `ssh 主机别名`，核对主机指纹，并配置密钥或 ssh-agent 登录。GUI 使用非交互认证，不弹出密码或密钥口令输入框。
4. 点击独立 GUI 顶部 **SSH**，或在 Notepad++ 插件中点击工具栏 **SSH** / **Plugins → LogRAM → Open SSH log...**，选择主机，点击“连接 / 浏览”。连接后路径框支持实时前缀筛选（例如输入 `/var/log/a` 会在停止输入 250 ms 后列出 `/var/log/` 下以 `a` 开头的项）；也可以直接输入完整路径，`~` 表示远程用户主目录。
5. 远程日志与本地日志可同时保留在不同标签页，支持 UTF-8 / GBK、翻页、行号跳转、文本 / 正则 / 高级搜索、刷新和实时追加。断线后点击“刷新”重连；关闭标签页释放远程文件和 SSH 进程。

选定方案的程序缓存于远端登录用户的 `~/.cache/logram-ssh/`。每次连接先查验 SHA-256，仅在文件缺失或哈希变化时上传。远端需要可写的缓存目录和 `flock`、`sha256sum` 等 Linux 工具。文件、行索引和搜索留在远端，本机接收浏览页和匹配结果。

Python 单遍读取建立行索引，ASCII 查询使用字节匹配，中文等无大小写文本以字节锚点预筛选候选行后解码验证，并支持多进程搜索。Native 将正文载入远端内存，沿用本地的行索引、SIMD 和多核搜索。两种方案都按 Linux 与 cgroup v1/v2 可用内存保留 **20% 或 64 MiB（取较大值）**。远程标签显示远端可用内存与工作进程占用，空闲时每 2 秒刷新，断连时显示不可用。

搜索显示全部命中数，搜索结果滚动条按全部命中数规划滑块大小和位置；向下滚动到已加载结果的末尾附近会自动加载下一批，拖动滚动条超出已回传范围时会逐批续传到目标位置（拖到底部即最后一页），无需反复拖动。每批最多约 **10 MiB**，单行最多 **16 KiB** 并标记截断。在搜索结果区 `Ctrl+F` 二次搜索并点击「全部」时，若仍有未回传的远程结果，会逐批回传全部结果（支持取消）后再筛选。导出包含已加载的结果。目录列表最多 1000 项。Python 使用 `re` 正则，Native 使用 .NET 正则，两者每行限时 2 秒。

源码构建的 Native SSH 需要先编译目标 Linux 工作进程。 [构建步骤](docs/TEST_STYLE.md#构建-native-ssh-工作进程)

## 命令行

`LogRAM-cli` 使用与 GUI 相同的搜索引擎，支持 OR、AND、NOT、正则、行范围、上下文、结果上限和 JSON 输出。

```powershell
# 包含 error 或 warning，同时包含 orderId=42，并排除 retry
LogRAM-cli.exe app.log --any error --any warning --all orderId=42 --exclude retry --context 3 --max-count 100 --json

# 查询指定行范围并只输出命中数
LogRAM-cli.exe app.log timeout --start-line 100000 --end-line 200000 --count-only
```

运行 `LogRAM-cli.exe --help` 查看全部参数。

## MCP 服务

`LogRAM-mcp` 是供 AI 客户端（Claude Desktop、Codex、Cursor、VS Code 等）使用的 stdio MCP 服务。本地日志首次查询时加载到内存并复用。读取 Linux 日志时，可将 `ssh://主机别名/var/log/app.log` 作为 `path` 传给本机 MCP。MCP 沿用本机 OpenSSH 配置，默认使用 Native，不可用时自动回退 Python。在 MCP 进程环境设置 `LOGRAM_SSH_BACKEND=python` 可直接使用 Python。 [SSH 用法与回传限制](LogRAM-mcp/README.md#read-a-remote-linux-log-through-ssh)

提供以下只读工具：

- `search_log`：搜索日志，支持多条件（OR / AND / NOT）、正则、行范围、上下文和结果上限。
- `read_log`：按行号精准读取局部内容（1–2000 行）。
- `list_open_logs`：查看已缓存文件和内存占用。
- `close_log`：释放缓存并关闭相应的 SSH 会话。

**方式一（Windows 免依赖单文件）：** 下载 [LogRAM-mcp.exe](https://github.com/HBZHSN/LogRAM/releases/download/1.6.3/LogRAM-mcp.exe) 并配置到任意 MCP 客户端：

```json
{
  "mcpServers": {
    "logram": {
      "command": "C:\\path\\to\\LogRAM-mcp.exe"
    }
  }
}
```

**方式二（跨平台 NuGet .NET Tool，`LogRAM.Mcp`）：** `LogRAM.Core` 与 `LogRAM-mcp` 已面向跨平台 `net8.0`，内置官方 MCP Registry 清单（[LogRAM-mcp/.mcp/server.json](LogRAM-mcp/.mcp/server.json)）与 NuGet 打包说明（[LogRAM-mcp/README.md](LogRAM-mcp/README.md)）：

```json
{
  "mcpServers": {
    "logram": {
      "command": "dnx",
      "args": ["LogRAM.Mcp@1.5.0", "--yes"]
    }
  }
}
```

或从源码发布并一键注册到 Codex：

```powershell
dotnet publish LogRAM-mcp/LogRAM-mcp.csproj -c Release -p:PublishProfile=win-x64
.\scripts\install-mcp.ps1 -ConfigureCodex
```

## 常见问题

### 如何在 Windows 上打开 10 GB 超大日志文件？
下载 64 位独立版 [LogRAM-win-x64.exe](https://github.com/HBZHSN/LogRAM/releases/download/1.6.3/LogRAM-win-x64.exe) 或安装 x64 Notepad++ 插件。请确认本机有足够可用物理内存容纳原文与行索引（约文件体积的 1.15–1.3 倍，10 GB 文件建议至少 16 GB+ 空闲内存）。首次建索引后，后续反复检索均在内存中多核并行完成。

### Notepad++ 能直接打开数 GB 的日志文件吗？
原生 Notepad++ 会将全文读入 Scintilla 编辑缓冲区，遇到数 GB 日志很容易卡死或内存溢出。安装 **LogRAM Notepad++ 插件**（可在 **Plugins Admin** 直接搜索 `LogRAM` 安装）后，打开 `.log` / `.LOG` 会自动分流至 LogRAM x64 后台进程，NPP 编辑区仅保留极短的只读占位提示。

### 反复排查同一个大日志时，如何比 grep / ripgrep 更快？
`grep` / `ripgrep` 非常适合一次性扫描，但每次查询都需要重新遍历文件。LogRAM 将日志字节与行偏移索引常驻内存并配合 SIMD / 多核扫描——在 3 GB 实测中，后续检索仅需 **45–72 毫秒**。

### AI Agent 如何高效分析数 GB 日志而不撑爆上下文？
将 `LogRAM-mcp.exe` 接入 Claude、Codex、Cursor 等 MCP 客户端：先调用 `search_log` 返回少量精准匹配与上下文，再用 `read_log` 按行号精读局部内容，分析完成后调用 `close_log` 释放内存。

### 如何通过 SSH 查看远程 Linux 大日志而不把整份文件下载到本地？
在独立 GUI 或 Notepad++ 插件中点击 **SSH**，从 `%USERPROFILE%\.ssh\config` 选择主机并打开远程路径。所选的 Python 或 Native 工作进程负责远端索引、翻页、检索和实时追加。

### LogRAM 与 klogg、glogg、LogExpert 有什么区别？
`klogg` / `glogg` 跨平台且以磁盘索引为主、内存占用小；**LogRAM** 专注 Windows，采用全内存加载换取更快的反复交互检索，同时原生提供 **Notepad++ 插件接管**、**SSH 远程 Linux 浏览**、**JSON CLI** 与 **MCP 服务**。

### LogRAM 需要多少内存？
打开本地日志时，内存占用约为「文件原始字节 + 每行 8 字节行索引 + 当前匹配结果缓存」（例如 3.06 GB / 2121 万行日志实测后台工作集约 3.51 GiB）。多标签页占用会累加，手动刷新时新旧副本短暂共存。查看 SSH 远程日志时，本机仅占用极少内存，索引保留在远端并受严格内存预留保护。

## 从源码构建

需要 [.NET 8 SDK](https://dotnet.microsoft.com/download/dotnet/8.0)。构建 Notepad++ 插件还需要 CMake，以及 MinGW-w64（x64）或 Visual Studio C++ 编译工具（x86 / ARM64）：

```powershell
# 构建并安装 Notepad++ 插件（自包含 x64）
.\scripts\build-npp.ps1 -Architecture x64
.\scripts\install-npp.ps1 -NotepadDirectory 'C:\Program Files\Notepad++' -Architecture x64

# 运行独立 GUI 或 CLI
dotnet run --project LogRAM/LogRAM.csproj
dotnet run --project LogRAM-cli/LogRAM-cli.csproj -- app.log error

# 发布独立 GUI（自包含 / 依赖运行时）与 MCP 服务
dotnet publish LogRAM/LogRAM.csproj -c Release -p:PublishProfile=win-x64
dotnet publish LogRAM/LogRAM.csproj -c Release -p:PublishProfile=win-x64-fd
dotnet publish LogRAM-mcp/LogRAM-mcp.csproj -c Release -p:PublishProfile=win-x64
```

自检命令（SSH 协议测试需要本机 Python 3，不连接生产服务器）：

```powershell
python -B scripts/test_ssh_agent.py
dotnet run --project LogRAM-cli/LogRAM-cli.csproj -- --ssh-self-test
dotnet run --project LogRAM.Npp.Viewer/LogRAM.Npp.Viewer.csproj -- --self-test
dotnet run --project LogRAM-mcp/LogRAM-mcp.csproj -- --self-test
.\LogRAM\bin\x64\Release\net8.0-windows\LogRAM.exe --ssh-ui-self-test .\LogRAM\bin\ssh-ui-test
```

设计文档与 1.4.0 / 1.5.0 复验记录：[产品范围](docs/PRODUCT.md) · [架构](docs/ARCHITECTURE.md) · [复验指南](docs/TEST_STYLE.md) · [任务与证据](docs/TASKS.md) · [维护指南](AGENTS.md)。

## 限制

- 仅支持 Windows，且只能只读查看日志，不能编辑。
- 本地和 Native SSH 会把完整日志载入日志所在主机的内存。Python SSH 保留行索引并使用远端 Linux 页缓存读取正文。
- 目前只支持 UTF-8 和 GBK（GB2312）。
- 中文等无大小写字符及中英文混合关键词可直接使用字节级快速搜索；含非 ASCII 大小写字符的查询会先用字节锚点预筛选候选行再解码验证，完全无锚点的复杂 Unicode 查询仍逐行解码。
- 首次打开大文件时需要建立行索引。

## 许可证

本项目采用 [MIT License](LICENSE)。
