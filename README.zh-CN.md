<div align="center">

<img src="LogRAM.png" alt="LogRAM" width="96" />

# LogRAM

### FAST IS EVERYTHING

**Windows 全内存 SIMD 数 GB 日志查看与搜索引擎** — 独立 GUI、Notepad++ 官方插件、SSH 远程 Linux、CLI 与 AI Agent MCP。

[English](README.md) · **简体中文** · [官方网站](https://hbzhsn.github.io/LogRAM/zh/) · [下载 v1.6.3](https://github.com/HBZHSN/LogRAM/releases/tag/1.6.3) · [性能基准](benchmarks/RESULTS.md)

[![最新版本](https://img.shields.io/github/v/release/HBZHSN/LogRAM?label=Release&color=0EA5E9)](https://github.com/HBZHSN/LogRAM/releases/latest)
[![总下载量](https://img.shields.io/github/downloads/HBZHSN/LogRAM/total?label=Downloads&color=0284C7)](https://github.com/HBZHSN/LogRAM/releases)
[![Notepad++ Plugins Admin](https://img.shields.io/badge/Notepad%2B%2B-Plugins%20Admin-10B981?logo=notepad%2B%2B&logoColor=white)](https://hbzhsn.github.io/LogRAM/zh/notepad-plus-plus/)
[![Windows 10/11](https://img.shields.io/badge/Windows-10%20%2F%2011-0078D6)](#系统要求)
[![许可证: MIT](https://img.shields.io/github/license/HBZHSN/LogRAM?color=64748B)](LICENSE)

<br />

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/gui-dark.png" />
  <source media="(prefers-color-scheme: light)" srcset="docs/images/gui-light.png" />
  <img src="docs/images/gui-dark.png" alt="LogRAM 独立 GUI 真实界面：原文上下文与瞬时搜索结果" width="880" />
</picture>

</div>

---

## 性能一览

一次将数 GB 日志载入内存，后续每一次搜索都在多核 CPU 上以 **36.4 GB/s** SIMD 满速扫过，不再反复读盘等待。

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/charts/bench-search-zh-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/images/charts/bench-search-zh-light.svg" />
  <img src="docs/images/charts/bench-search-zh-dark.svg" alt="LogRAM 对比 ripgrep 100 次检索总耗时（100 MB、1 GB、5 GB）" width="880" />
</picture>

<br /><br />

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/charts/bench-agent-zh-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/images/charts/bench-agent-zh-light.svg" />
  <img src="docs/images/charts/bench-agent-zh-dark.svg" alt="AI Agent 10 轮配对实测：LogRAM MCP 对比 Shell 搜索" width="880" />
</picture>

</div>

- **MCP 缓存延迟**（stdio JSON-RPC 实测）：1 GB 检索 `27.0 ms` · 5 GB 检索 `85.7 ms` · `read_log`（50 行）`0.15 ms`。
- **真实 3.06 GB Notepad++ 宿主实测**（[VALIDATION.md](LogRAM.Npp/VALIDATION.md#真实大日志)）：加载 `3.67 秒` · 2,121 万行检索 `45–72 ms` · NPP 宿主仅占 **`77.5 MiB`**（编辑缓冲 `105 字节`）。
- **Linux SSH Native AOT 工作进程**（514.7 MiB 日志，热缓存）：暖态搜索 **`60.6 ms`**，对比优化后 Python `219.8 ms`、优化前 Python `2,868.6 ms`。
- 完整方法论、原始 JSON 与一键本机复现：[benchmarks/RESULTS.md](benchmarks/RESULTS.md) · [官网性能基准页](https://hbzhsn.github.io/LogRAM/zh/benchmarks/)。

## 核心优势

- **全内存多核 SIMD 检索** — 1 GB 日志反复搜索稳定在数十毫秒；中文/Unicode 直走字节级快搜（220 万行约 `24 ms`），支持全字符 `in(...);notin(...)` 组合过滤。
- **Notepad++ 宿主隔离** — 官方 Plugins Admin 插件在加载阶段自动分流 `.log` / `.LOG` 至独立进程，不拖垮宿主；按 `Ctrl+Alt+L` 随时切回普通编辑区。
- **SSH 远程 Linux 日志免下载** — 复用 `%USERPROFILE%\.ssh\config`，默认使用内置 **Native AOT**（Linux x64/arm64）工作进程并在不兼容时自动回退 **Python 3.7+**，受 Linux/cgroup 内存护栏保护（强制预留 `20%` 或 `64 MiB`）。
- **专为 AI Coding Agent 加速** — 只读缓存 stdio MCP 服务（`search_log`、`read_log`、`list_open_logs`、`close_log`），原生支持本地路径与 `ssh://主机/路径`。
- **高效故障排查工作流** — 多标签页、三栏同步行号固定时间线、结果区内 `Ctrl+F` 浮动二次查找、跨页拖选复制、UTF-8 / GBK 编码与 Live Tail 实时跟随。

## 快速开始与下载（`v1.6.3`）

所有独立程序均为单文件绿色便携版，免安装直接运行；主程序与 Notepad++ 插件已合并至 [Release v1.6.3](https://github.com/HBZHSN/LogRAM/releases/tag/1.6.3)。

| 入口 | 下载 / 安装 | 快速上手 |
| --- | --- | --- |
| **独立 GUI** | [**LogRAM-win-x64.exe**](https://github.com/HBZHSN/LogRAM/releases/download/1.6.3/LogRAM-win-x64.exe) · [~14 MB 框架依赖版](https://github.com/HBZHSN/LogRAM/releases/download/1.6.3/LogRAM-win-x64-fd.exe) | 双击运行、拖入 `.log` 或点击顶部 **SSH** |
| **Notepad++ 插件** | **插件 → 插件管理 → `LogRAM`** · [x64 ZIP](https://github.com/HBZHSN/LogRAM/releases/download/1.6.3/LogRAM.Npp-1.6.3-x64.zip) / [x86 ZIP](https://github.com/HBZHSN/LogRAM/releases/download/1.6.3/LogRAM.Npp-1.6.3-x86.zip) | 正常打开 `.log` / `.LOG` 自动接管；`Ctrl+Alt+L` 切换 |
| **CLI（`LogRAM-cli`）** | [**LogRAM-cli.exe**](https://github.com/HBZHSN/LogRAM/releases/download/1.6.3/LogRAM-cli.exe) | `LogRAM-cli.exe app.log --any error --exclude retry --json` |
| **MCP（`LogRAM-mcp`）** | [**LogRAM-mcp.exe**](https://github.com/HBZHSN/LogRAM/releases/download/1.6.3/LogRAM-mcp.exe) | 在 Claude / Cursor / Codex / VS Code 中配置该路径 |

<details>
<summary>展开查看 MCP 客户端配置与 Notepad++ 插件效果</summary>

```json
{
  "mcpServers": {
    "logram": {
      "command": "C:\\path\\to\\LogRAM-mcp.exe"
    }
  }
}
```

<div align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/npp-dark.png" />
  <source media="(prefers-color-scheme: light)" srcset="docs/images/npp-light.png" />
  <img src="docs/images/npp-dark.png" alt="LogRAM Notepad++ 插件工作区" width="800" />
</picture>
</div>

</details>

## 系统要求

- **系统**：Windows 10 1809（build 17763）或更高版本（数 GB 日志强烈建议使用 `x64`；CLI 与 MCP 源码另支持跨平台 `net8.0`）。
- **Notepad++**：8.9.8.1 或更高版本，插件架构须与宿主一致（`x64` / `x86`）。
- **内存与架构取舍**：
  - 本地模式与 Native SSH 会将原文与每行 8 字节索引常驻内存（约 **1.15–1.3× 文件体积**，多标签页累加）；Python SSH 保留行索引并借助远端 Linux 页缓存读取正文。
  - **仅只读查看**（不编辑原文件）；支持 **UTF-8** 与 **GBK（GB2312）**；首次打开大文件需要建立行索引。
  - 如果只需终端一次性扫描、内存紧张或使用 macOS/Linux 桌面，`ripgrep` 或 `klogg` 可能更合适（[详细工具对比](https://hbzhsn.github.io/LogRAM/zh/compare/klogg/)）。

## 文档导航

- **完整使用手册（快捷键、SSH、CLI、MCP、FAQ 与源码构建）**：[docs/GUIDE.zh-CN.md](docs/GUIDE.zh-CN.md) · [English Guide](docs/GUIDE.md)
- **官方网站与交互性能演示**：[hbzhsn.github.io/LogRAM/zh/](https://hbzhsn.github.io/LogRAM/zh/) · [English Site](https://hbzhsn.github.io/LogRAM/)
- **各入口专文**：[Notepad++ 插件](LogRAM.Npp/README.md) · [MCP 服务](LogRAM-mcp/README.md) · [基准测试](benchmarks/RESULTS.md) · [WinGet / Scoop 清单](packaging/README.md)
- **架构与工程规格**：[架构](docs/ARCHITECTURE.md) · [产品范围](docs/PRODUCT.md) · [复验指南](docs/TEST_STYLE.md) · [维护指南](AGENTS.md)

## 许可证

本项目采用 [MIT License](LICENSE)。
