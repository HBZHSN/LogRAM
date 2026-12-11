<div align="center">

<img src="LogRAM.png" alt="LogRAM" width="96" />

# LogRAM

### FAST IS EVERYTHING

**Multi-GB in-memory SIMD log viewer & search engine for Windows** — Standalone GUI, Notepad++ plugin, SSH remote Linux, CLI, and AI Agent MCP.

**English** · [简体中文](README.zh-CN.md) · [Website](https://hbzhsn.github.io/LogRAM/) · [Download v1.6.3](https://github.com/HBZHSN/LogRAM/releases/tag/1.6.3) · [Benchmarks](benchmarks/RESULTS.md)

[![Release](https://img.shields.io/github/v/release/HBZHSN/LogRAM?label=Release&color=0EA5E9)](https://github.com/HBZHSN/LogRAM/releases/latest)
[![Downloads](https://img.shields.io/github/downloads/HBZHSN/LogRAM/total?label=Downloads&color=0284C7)](https://github.com/HBZHSN/LogRAM/releases)
[![Notepad++ Plugins Admin](https://img.shields.io/badge/Notepad%2B%2B-Plugins%20Admin-10B981?logo=notepad%2B%2B&logoColor=white)](https://hbzhsn.github.io/LogRAM/notepad-plus-plus/)
[![Windows 10/11](https://img.shields.io/badge/Windows-10%20%2F%2011-0078D6)](#requirements)
[![License: MIT](https://img.shields.io/github/license/HBZHSN/LogRAM?color=64748B)](LICENSE)

<br />

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/gui-dark.png" />
  <source media="(prefers-color-scheme: light)" srcset="docs/images/gui-light.png" />
  <img src="docs/images/gui-dark.png" alt="LogRAM standalone Windows GUI showing source context and instant search results" width="880" />
</picture>

</div>

---

## Performance at a Glance

Load multi-gigabyte logs into RAM once. Every follow-up search scans memory across CPU cores with SIMD at **36.4 GB/s** instead of re-reading from disk.

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/charts/bench-search-en-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/images/charts/bench-search-en-light.svg" />
  <img src="docs/images/charts/bench-search-en-dark.svg" alt="LogRAM vs ripgrep 100-query cumulative search benchmark (100 MB, 1 GB, 5 GB)" width="880" />
</picture>

<br /><br />

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/charts/bench-agent-en-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/images/charts/bench-agent-en-light.svg" />
  <img src="docs/images/charts/bench-agent-en-dark.svg" alt="AI Agent 10-round paired benchmark: LogRAM MCP vs Shell (rg)" width="880" />
</picture>

</div>

- **Cached MCP latency** (measured stdio JSON-RPC): `27.0 ms` on 1 GB · `85.7 ms` on 5 GB · `0.15 ms` `read_log` (50 lines).
- **Real 3.06 GB Notepad++ validation** ([VALIDATION.md](LogRAM.Npp/VALIDATION.md#真实大日志)): `3.67 s` load · `45–72 ms` search across 21.2M lines · Notepad++ host kept at **`77.5 MiB`** (`105 B` buffer).
- **Linux SSH Native AOT worker** (514.7 MiB log, warm cache): **`60.6 ms`** warm search vs `219.8 ms` optimized Python / `2,868.6 ms` legacy Python.
- Full methodology, raw JSONs, and one-command local reproduction: [benchmarks/RESULTS.md](benchmarks/RESULTS.md) · [Website Benchmarks](https://hbzhsn.github.io/LogRAM/benchmarks/).

## Why LogRAM?

- **In-memory multi-core SIMD** — Sub-40 ms repeated queries on 1 GB logs; byte-fast Chinese/Unicode search (~24 ms on 2.2M Chinese lines) and arbitrary-character `in(...);notin(...)` filtering.
- **Notepad++ host isolation** — Official Plugins Admin plugin intercepts `.log` / `.LOG` before Scintilla allocates memory; toggle back to the regular editor anytime with `Ctrl+Alt+L`.
- **Zero-download SSH Linux logs** — Reuses `%USERPROFILE%\.ssh\config` with a bundled **Native AOT** Linux x64/arm64 worker (default) and automatic **Python 3.7+** fallback, guarded by Linux/cgroup memory limits (`20%` or `64 MiB` reserve).
- **Built for AI coding agents** — Read-only caching stdio MCP server (`search_log`, `read_log`, `list_open_logs`, `close_log`) supporting both local paths and `ssh://host/path`.
- **Real incident workflow** — Multi-tab browsing, synchronized 3-pane chronological line pinning, floating `Ctrl+F` secondary find inside results, cross-page drag selection, UTF-8 / GBK, and Live Tail.

## Quick Start & Download (`v1.6.3`)

All standalone binaries are portable single-file executables — no installer required. Main binaries and Notepad++ plugins ship together in [Release v1.6.3](https://github.com/HBZHSN/LogRAM/releases/tag/1.6.3).

| Entry Point | Download / Install | Quick Start |
| --- | --- | --- |
| **Standalone GUI** | [**LogRAM-win-x64.exe**](https://github.com/HBZHSN/LogRAM/releases/download/1.6.3/LogRAM-win-x64.exe) · [~14 MB fd](https://github.com/HBZHSN/LogRAM/releases/download/1.6.3/LogRAM-win-x64-fd.exe) | Run directly, drop any `.log`, or click **SSH** |
| **Notepad++ Plugin** | **Plugins → Plugins Admin → `LogRAM`** · [x64 ZIP](https://github.com/HBZHSN/LogRAM/releases/download/1.6.3/LogRAM.Npp-1.6.3-x64.zip) / [x86 ZIP](https://github.com/HBZHSN/LogRAM/releases/download/1.6.3/LogRAM.Npp-1.6.3-x86.zip) | Open any `.log` / `.LOG` normally; `Ctrl+Alt+L` to toggle |
| **CLI (`LogRAM-cli`)** | [**LogRAM-cli.exe**](https://github.com/HBZHSN/LogRAM/releases/download/1.6.3/LogRAM-cli.exe) | `LogRAM-cli.exe app.log --any error --exclude retry --json` |
| **MCP (`LogRAM-mcp`)** | [**LogRAM-mcp.exe**](https://github.com/HBZHSN/LogRAM/releases/download/1.6.3/LogRAM-mcp.exe) | Point Claude / Cursor / Codex / VS Code to `LogRAM-mcp.exe` |

<details>
<summary>MCP client JSON snippet &amp; Notepad++ preview</summary>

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
  <img src="docs/images/npp-dark.png" alt="LogRAM Notepad++ plugin workspace" width="800" />
</picture>
</div>

</details>

## Requirements

- **OS**: Windows 10 1809 (build 17763) or later (`x64` strongly recommended for multi-GB logs; CLI & MCP source also target cross-platform `net8.0`).
- **Notepad++**: 8.9.8.1 or later, matching host architecture (`x64` / `x86`).
- **RAM & Honest Trade-offs**:
  - Local logs and Native SSH hold raw bytes plus an 8-byte-per-line index in memory (**~1.15–1.3× file size**, accumulating across tabs). Python SSH keeps a line index and reads via Linux page cache.
  - **Read-only** viewer (no file editing); supports **UTF-8** and **GBK (GB2312)**; large files require an initial line-indexing pass on first open.
  - For single one-shot terminal scans or low-RAM / macOS / Linux GUI viewing, streaming or disk-backed tools like `ripgrep` or `klogg` may fit better ([compare viewers](https://hbzhsn.github.io/LogRAM/compare/klogg/)).

## Documentation

- **User Guide (Shortcuts, SSH, CLI, MCP, FAQ & Build)**: [docs/GUIDE.md](docs/GUIDE.md) · [中文指南](docs/GUIDE.zh-CN.md)
- **Website & Interactive Benchmarks**: [hbzhsn.github.io/LogRAM](https://hbzhsn.github.io/LogRAM/) · [中文官网](https://hbzhsn.github.io/LogRAM/zh/)
- **Entry-Point Docs**: [Notepad++ Plugin](LogRAM.Npp/README.md) · [MCP Server](LogRAM-mcp/README.md) · [Benchmarks](benchmarks/RESULTS.md) · [WinGet & Scoop](packaging/README.md)
- **Architecture & Specs**: [Architecture](docs/ARCHITECTURE.md) · [Product](docs/PRODUCT.md) · [Verification](docs/TEST_STYLE.md) · [Maintenance](AGENTS.md)

## License

MIT License — see [LICENSE](LICENSE).
