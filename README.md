<div align="center">

<img src="LogRAM.png" alt="LogRAM logo" width="128" />

# LogRAM — Fast Large Log File Viewer for Windows

**Free, open-source multi-GB log viewer and search engine for Windows** — in-memory SIMD/multicore search, live tail, SSH remote Linux logs, Notepad++ plugin, CLI, and MCP server for AI agents.

English | [简体中文](README.zh-CN.md)

[![Latest Release](https://img.shields.io/github/v/release/HBZHSN/LogRAM?label=Release&color=2563EB)](https://github.com/HBZHSN/LogRAM/releases/latest)
[![Website](https://img.shields.io/badge/Website-Docs%20%26%20Benchmarks-0284C7)](https://hbzhsn.github.io/LogRAM/)
[![Notepad++ Plugins Admin](https://img.shields.io/badge/Notepad%2B%2B-Plugins%20Admin%201.5.0-16A34A?logo=notepad%2B%2B&logoColor=white)](#notepad-large-file-plugin)
[![Downloads](https://img.shields.io/github/downloads/HBZHSN/LogRAM/total?label=Downloads&color=0EA5E9)](https://github.com/HBZHSN/LogRAM/releases)
[![Platform](https://img.shields.io/badge/Platform-Windows%2010%2F11-0078D6)](#requirements)
[![MCP Server](https://img.shields.io/badge/MCP-stdio%20Server-7C3AED)](#mcp-server-for-ai-agents)
[![License: MIT](https://img.shields.io/github/license/HBZHSN/LogRAM?color=64748B)](LICENSE)

</div>

**LogRAM** (`HBZHSN/LogRAM`) loads log files into RAM and searches them with byte-level SIMD instructions, multi-core parallelism, and virtualized rendering. Built for multi-gigabyte logs that freeze ordinary text editors, it ships **four entry points sharing one search engine**: a **Notepad++ plugin** (listed in the official Plugins Admin list), a **standalone portable Windows GUI**, a **scriptable CLI**, and a **caching stdio MCP server** for AI coding agents.

Latest releases: [LogRAM 1.5.0](https://github.com/HBZHSN/LogRAM/releases/tag/1.5.0) · [Notepad++ plugin 1.5.0](https://github.com/HBZHSN/LogRAM/releases/tag/npp-1.5.0) · Official Notepad++ plugin list: [PR #1220](https://github.com/notepad-plus-plus/nppPluginList/pull/1220) & [PR #1301](https://github.com/notepad-plus-plus/nppPluginList/pull/1301) (merged).

| Mode | Best for | Start here |
| --- | --- | --- |
| **Notepad++ Plugin** | Open multi-GB `.log` files inside Notepad++ without freezing the editor | [Install via Plugins Admin](#notepad-large-file-plugin) |
| **Standalone GUI** | Multi-tab log inspection, pinned timeline lines, live tail, and SSH browsing | [Download](#installation-and-downloads) · [GUI Usage](#gui-usage) |
| **CLI (`LogRAM-cli`)** | Terminal queries, boolean filters, match counts, and JSON pipelines | [Command Line](#command-line) |
| **MCP Server (`LogRAM-mcp`)** | Let AI coding agents repeatedly search and read multi-GB logs from RAM cache | [MCP Server](#mcp-server-for-ai-agents) |

<div align="center">

<img src="docs/images/gui-light.png" alt="LogRAM standalone Windows GUI in light mode showing source log and search results" width="49%" />
<img src="docs/images/gui-dark.png" alt="LogRAM standalone Windows GUI in dark mode showing search results and pinned context" width="49%" />

</div>

## Why LogRAM?

- **Built for repeated interactive search on multi-GB logs**: Once a file is loaded into RAM and indexed, follow-up searches scan memory across CPU cores with SIMD vectorization in tens of milliseconds instead of re-reading from disk.
- **Native Notepad++ integration without duplicating file memory**: The plugin intercepts `.log` / `.LOG` loading before Notepad++ buffers the file, keeping Notepad++ lightweight (~77.5 MiB working set in 3 GB validation) while LogRAM handles indexing and search in a dedicated worker process.
- **Remote Linux logs over SSH**. Use your existing `%USERPROFILE%\.ssh\config` with a Python 3.7+ worker or a Native worker built from the local LogRAM search engine. Both run on demand with Linux and cgroup memory limits.
- **One engine for humans and AI agents**: Use the exact same OR/AND/NOT, regex, and encoding semantics in the GUI, Notepad++, CLI, and stdio MCP server.
- **Honest trade-off**: Local logs are held completely in RAM alongside their line index. LogRAM trades memory for sub-100 ms repeated search; if you only need a single grep on a low-RAM machine, a streaming tool like `ripgrep` or a disk-backed viewer like `klogg` may fit better.

## Performance Highlights

Reproducible automated benchmarks ([benchmarks/RESULTS.md](benchmarks/RESULTS.md) · [run-benchmark.ps1](benchmarks/run-benchmark.ps1)) measured on Windows 11, Intel Core Ultra 7 270K Plus (24C/24T), 63.4 GiB RAM (warm OS page cache, exact match counts cross-verified against `ripgrep 15.2.0`):

| File Size | Lines | Initial Load | 100x Repeated Median | Throughput (100x Mean) | 100-Query Total vs `ripgrep` (Incl. Load) | Cached MCP `search_log` / `read_log` | Working Set RSS |
| --- | ---: | ---: | ---: | ---: | --- | --- | ---: |
| **100 MB** | 862,068 | `79.1 ms` | `52.2 ms` | `2.57 GB/s` | `3.97 s` vs `~5.36 s` (**~1.4×**) | `12.9 ms` / `0.14 ms` | `142.5 MiB` |
| **1 GB** | 8,620,675 | `653.3 ms` | **`36.5 ms`** | **`36.4 GB/s`** | **`3.40 s` vs `~43.38 s` (~12.8×)** | **`27.0 ms`** / `0.22 ms` | `1,162.9 MiB` |
| **5 GB** | 43,103,374 | `2,965.8 ms` | **`197.7 ms`** | **`35.7 GB/s`** | **`16.97 s` vs `~226.22 s` (~13.3×)** | **`85.7 ms`** / `0.15 ms` | `5,696.7 MiB` |

> Also verified on a real ~3.06 GB (`21,217,913`-line) log inside Notepad++ 8.9.8.1 x64 ([LogRAM.Npp/VALIDATION.md](LogRAM.Npp/VALIDATION.md#真实大日志)): `3.674 s` load, `0.045 s`–`0.072 s` search, while Notepad++'s own editor buffer stayed at `105 bytes` (`77.5 MiB` working set). Timings depend on CPU, RAM bandwidth, disk, and OS cache and are not guarantees; single-pass regex and low-RAM one-shot scans remain faster in streaming tools like `ripgrep`.

The table above measures the search engine itself. For AI-agent work, MCP is measured separately below.

### MCP with AI agents: ~12.7× faster tool calls, 23% fewer tokens

10 paired rounds on the same real log (1.4 GB / 9,779,455 lines, 2026-12-11): the same model (Darwin 180B, highest thinking) answered the same 4-question multi-search task once through LogRAM MCP and once through shell search only. Tool time below is the actual execution time of the search/read commands (identical task, same machine):

| Metric (10 rounds) | LogRAM MCP | Shell search |
| --- | ---: | ---: |
| Tool time per round (median) | **5.0 s** | 58.0 s |
| Tool time (total) | 53.2 s | 817.5 s |
| Tokens used (input + output + reasoning) | 4,330,273 | 5,647,079 (−23%) |
| Modeled cost | **¥3.76** | ¥4.98 (−24%) |
| Steps | 135 | 153 |

MCP was faster in all 10 rounds. Cost is modeled at ¥0.80/M input tokens and ¥2.70/M output+reasoning tokens (the local provider reports no cache-read tokens). Full per-round data: [benchmarks/RESULTS.md](benchmarks/RESULTS.md) §4 and raw per-session data in [agent-benchmark-2026-12-11.json](benchmarks/agent-benchmark-2026-12-11.json).

Reproduce on your own machine or log file:

```powershell
# Run full 100 MB / 1 GB / 5 GB suite (LogRAM + MCP + auto-detected ripgrep)
.\benchmarks\run-benchmark.ps1 -Sizes '100MB','1GB','5GB'

# Or benchmark directly against any local log file (read-only)
dotnet run --project LogRAM-cli/LogRAM-cli.csproj -c Release -- --benchmark 'C:\path\large.log' --repeat 100
```

## Comparison with Other Log Viewers

| Tool | Platform | Data Model | Multi-GB Repeated Search | Notepad++ Plugin | SSH Remote Logs (No Download) | Live Tail | MCP Server | Editing |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **LogRAM** | Windows | In-memory locally and with Native SSH / remote index with Python SSH | Very fast (RAM + SIMD + multicore) | Yes (official list) | Yes (Python or Native) | Yes | Yes (caching stdio) | Read-only |
| **klogg / glogg** | Win / macOS / Linux | Disk-backed index | Fast, disk/page-cache bound | No | No | Yes | No | Read-only |
| **LogExpert** | Windows | Disk-backed / buffered | Moderate on multi-GB | No | Via plugins / SFTP | Yes | No | Read-only |
| **Notepad++ (built-in)** | Windows | Full editor buffer (Scintilla) | Fails or stalls on multi-GB | Host app | Via NppFTP (downloads file) | Monitoring | No | Full editor |
| **ripgrep (`rg`)** | Win / macOS / Linux | Streaming CLI scan | Fast per run, re-reads file/cache | No | Over manual SSH shell | No | No | Read-only |

- Choose **LogRAM** when you repeatedly search, filter, pin timeline lines, or inspect multi-GB logs on Windows (standalone, inside Notepad++, over SSH, or via AI agents) and have enough RAM.
- Choose **klogg** if you need macOS/Linux support or low RAM usage on huge files.
- Choose **ripgrep** for one-shot recursive search across many files in a terminal.
- Choose **Notepad++** directly when you need to edit smaller files (`Ctrl+Alt+L` in LogRAM switches back to the regular editor anytime).

## Features

- Open and search multi-gigabyte log files; the standalone GUI checks available physical memory before loading.
- Multi-tab browsing; files opened again from Windows Explorer are forwarded to the existing window.
- Plain text, regular expressions, case sensitivity, and include/exclude (`in(...);notin(...)`) queries.
- Streaming, cancellable search results; pin key lines by clicking a line number in search results or in the source pane (or right-clicking the line) to a chronological right-hand timeline pane across searches, with pin markers shown in all three line-number columns; run VS Code-style secondary `Ctrl+F` find inside results with dual right-pane tabs; jump to source context and export results.
- Manual refresh and real-time live tail for appended log output.
- UTF-8 and GBK (GB2312) encoding support.
- Remote Linux log viewing over SSH in both the standalone GUI and the Notepad++ plugin — indexing, search, and live append run remotely without downloading full logs.
- Recent files, search history, go-to-line (`Ctrl+G`), dark/light themes, and English / Simplified Chinese interfaces.
- Four modes sharing one engine: Notepad++ plugin, standalone GUI, CLI, and stdio MCP server.

## Requirements

- Windows 10 1809 (build 17763) or later
- Standalone source supports x64, x86, or ARM64; published standalone GUI/CLI/MCP releases are x64
- Notepad++ plugin requires Notepad++ 8.9.8.1 or later; x64 and x86 packages must match the Notepad++ host architecture
- Enough free RAM for the open log file(s) and line index

Each open local file is loaded fully into memory, so memory usage accumulates across tabs. Reserve extra headroom for line indexes and search results; use **x64** for multi-GB logs.

## Installation and Downloads

### 1. Notepad++ Plugin (1.5.0)

LogRAM is listed in the **official Notepad++ plugin list** ([PR #1220](https://github.com/notepad-plus-plus/nppPluginList/pull/1220) added LogRAM; [PR #1301](https://github.com/notepad-plus-plus/nppPluginList/pull/1301) updated the list to **1.5.0** on 2026-11-25):

- **Recommended (Plugins Admin):** Open Notepad++ → **Plugins → Plugins Admin...** → search **`LogRAM`** → check and click **Install**. *(If your installed Notepad++ version still carries an older plugin list snapshot, use a manual package below to get 1.5.0 immediately.)*
- **Manual packages** (include the .NET 8 runtime — no separate runtime install needed):

| File | Download | Notes |
| --- | --- | --- |
| `LogRAM.Npp-1.5.0-x64.zip` | [Download x64](https://github.com/HBZHSN/LogRAM/releases/download/npp-1.5.0/LogRAM.Npp-1.5.0-x64.zip) | Manual install; recommended for multi-GB logs |
| `LogRAM.Npp-1.5.0-x86.zip` | [Download x86](https://github.com/HBZHSN/LogRAM/releases/download/npp-1.5.0/LogRAM.Npp-1.5.0-x86.zip) | For 32-bit Notepad++ |
| `*-plugin-admin.zip` | [Release page](https://github.com/HBZHSN/LogRAM/releases/tag/npp-1.5.0) | Plugins Admin layout; if extracting manually, extract into `plugins/LogRAM.Npp/` |

### 2. Standalone GUI, CLI, and MCP Server (1.5.0)

All standalone executables are portable single-file binaries — download and run directly, no installer required:

| File | Runtime | Recommended for |
| --- | --- | --- |
| [LogRAM-win-x64.exe](https://github.com/HBZHSN/LogRAM/releases/download/1.5.0/LogRAM-win-x64.exe) | Self-contained (.NET 8 included) | Most Windows users; runs directly after download |
| [LogRAM-win-x64-fd.exe](https://github.com/HBZHSN/LogRAM/releases/download/1.5.0/LogRAM-win-x64-fd.exe) | Requires [.NET 8 Desktop Runtime](https://dotnet.microsoft.com/download/dotnet/8.0) | Smaller download (< 2 MB) |
| [LogRAM-cli.exe](https://github.com/HBZHSN/LogRAM/releases/download/1.5.0/LogRAM-cli.exe) | Self-contained | Terminal search, scripting, and JSON output |
| [LogRAM-mcp.exe](https://github.com/HBZHSN/LogRAM/releases/download/1.5.0/LogRAM-mcp.exe) | Self-contained | stdio MCP integration for AI coding agents |

### 3. Package Managers (WinGet & Scoop)

Validated manifests for `microsoft/winget-pkgs` (`HBZHSN.LogRAM`) and Scoop (`logram.json`) are maintained in [packaging/](packaging/README.md).

## Notepad++ Large File Plugin

**Install via Plugins Admin:** Open **Plugins → Plugins Admin...**, search `LogRAM`, and click **Install**.

**Or install manually:**
1. Check your Notepad++ architecture (`? → Debug Info...`) and download the matching x64 or x86 manual archive.
2. Close Notepad++ and copy the entire `LogRAM.Npp` folder from the ZIP into Notepad++'s `plugins` directory (overwrite when upgrading).
3. Restart Notepad++. Opening any `.log` / `.LOG` file via Open, recent files, command line, or file tabs automatically activates the LogRAM workspace.

```text
Notepad++/plugins/LogRAM.Npp/
  LogRAM.Npp.dll
  LogRAM.Npp.Viewer.exe
  ...supporting DLLs, runtime, and license files
```

The upper pane displays source lines and surrounding context; the lower pane displays search results (with a collapsible right-hand pane for pinned lines and secondary `Ctrl+F` find results). Its single-row toolbar groups search, search options (`.*`, `Aa`, `Adv`), refresh/live/`SSH`, line jump, and navigation/export. Remote logs are also available via **Plugins → LogRAM → Open SSH log...**.

<div align="center">

<img src="docs/images/npp-light.png" alt="LogRAM Notepad++ plugin in light mode showing upper source pane and lower search results" width="49%" />
<img src="docs/images/npp-dark.png" alt="LogRAM Notepad++ plugin in dark mode showing source context and matching results" width="49%" />

</div>

LogRAM loads `.log` content directly into its worker process; Notepad++'s own editor holds only a short read-only notice. File open/close, tabs, and recent files remain managed by Notepad++. Choose UTF-8 or **Encoding → Character sets → Chinese → GB2312** from Notepad++'s menu. Press `Ctrl+Alt+L` to switch between LogRAM and the regular editor (remappable in Notepad++ Shortcut Mapper).

| Shortcut | Plugin Action |
| --- | --- |
| `Ctrl+O` / `Ctrl+W` / `Ctrl+N` | Notepad++ open / close / new |
| `Ctrl+Tab` / `Ctrl+Shift+Tab` | Switch Notepad++ tabs |
| `Ctrl+F` / `Ctrl+G` | Focus search (or secondary find inside results) / go to line |
| `F3` / `Shift+F3` | Next / previous result |
| `Ctrl+Alt+L` | Toggle between LogRAM and regular Notepad++ editor |
| `Esc` | Cancel current operation / close floating find bar |

See [LogRAM.Npp/README.md](LogRAM.Npp/README.md) (Chinese) for detailed plugin behavior and memory limits, and [LogRAM.Npp/VALIDATION.md](LogRAM.Npp/VALIDATION.md) for test evidence. Screenshots use a generated demo log.

## GUI Usage

1. Click **Open** and select a log file (or drag and drop / pass via Explorer).
2. Choose **UTF-8** or **GBK** to match the file encoding.
3. Enter a query and press `Enter`; toggle regex, case sensitivity, or **Advanced Search** when needed.
4. Click a search result to jump to its source line. Click a line number in the search results or in the source (top) pane — or right-click a line and choose **Pin line** — to **pin** key events chronologically on the right pane across searches; the line does not need to be a current match, and the source pane shows the same pin markers. Press `Ctrl+F` inside the results pane for secondary filtering.
5. Use **Refresh** to reload the file or **Live** to follow appended output.
6. Hold the left mouse button and scroll to extend a text selection beyond the visible page. Release the button, then press `Ctrl+C` or choose **Copy** from the context menu.

| Shortcut | Action |
| --- | --- |
| `Ctrl+F` | Focus the search box (or open floating find bar when focused in results) |
| `Ctrl+G` | Go to a line number |
| `F3` / `Shift+F3` | Next / previous search result |

Advanced search supports visual include/exclude terms or the inline syntax:

```text
in(error,warning);notin(retry,ignored)
```

Include and exclude keywords may be any text, including Chinese, emoji and fullwidth punctuation. The visual dialog escapes `, ; ( ) \` in the generated syntax; when typing manually, `\,`, `\;`, `\(`, `\)` and `\\` produce those literal characters.

## SSH Remote Log Viewer

Both the standalone GUI (**SSH** button) and the Notepad++ plugin (**SSH** toolbar button or **Plugins → LogRAM → Open SSH log...**) browse and search remote Linux logs directly over SSH without downloading full files.

1. Use Windows OpenSSH (`ssh.exe`) locally. Choose **Settings → SSH backend** in the standalone GUI, or **SSH backend** in the Notepad++ SSH dialog. **Native** is the default and requires a bundled worker for the remote Linux architecture and glibc. If Native is unavailable, that connection automatically falls back to **Python** (requires Python 3.7+ on Linux); each new connection tries Native first again unless you select Python. The bottom status bar shows the backend actually in use.
2. Reads hosts from `%USERPROFILE%\.ssh\config` (including explicit aliases in `Include` files), honoring configured user, port, `IdentityFile`, `ProxyJump`, and `ProxyCommand`.
3. Verify the host key and prepare key or `ssh-agent` authentication once in a terminal (`ssh HOST`). LogRAM uses non-interactive authentication and does not prompt for passwords or passphrases.
4. Click **Connect / Browse** and filter remote entries as you type (`/var/log/a` lists entries in `/var/log/` starting with `a` after a 250 ms pause), or type a full path directly (`~` expands to the remote user's home directory).

- LogRAM caches the selected worker under the remote user's `~/.cache/logram-ssh/` and checks its SHA-256 on every connection. It uploads the embedded program only when the cache is missing or the hashes differ. The remote account needs a writable home cache and standard Linux commands including `flock` and `sha256sum`.
- Python builds its line index in one pass, uses ASCII byte matching for ASCII queries and caseless-anchor byte prefiltering with decode verification for Chinese and other caseless text, and supports multiple processes for eligible searches. Native uses the same in-memory indexing, SIMD and multicore search as local LogRAM. Both enforce current Linux and cgroup memory limits with a reserve of **20% of available memory or 64 MiB**, whichever is larger.
- The footer displays unified `Free memory · In use` metrics per tab (remote tabs report the remote host's available memory and the worker process RSS, refreshed every 2 s while idle; disconnected workers show as unavailable rather than zero).
- Searches report the full match count. The results scrollbar spans the full match count rather than only the loaded batches; scroll down near the end of the loaded results to fetch the next batch of up to **~10 MiB**, and dragging the scrollbar beyond the loaded range loads successive batches until that position is reachable (the bottom is the last page) without repeated dragging. Clicking **All** in secondary `Ctrl+F` find loads all remaining remote batches (up to ~10 MiB per transfer, cancellable) before filtering. Export uses the loaded results. Individual lines are capped at **16 KiB** and marked when truncated. Directory listings show up to **1,000 entries**, and you can type any path directly. Python uses its `re` regex syntax and Native uses .NET regex. Both apply a 2 s timeout per line.

When building LogRAM from source, build the Linux Native worker before packaging the client. [Build steps](docs/TEST_STYLE.md#构建-native-ssh-工作进程)

## Command Line

`LogRAM-cli` shares the GUI's search engine and supports OR, AND, NOT, regex, line ranges, context lines, result caps, and machine-readable JSON output.

```powershell
# Match error or warning, require orderId=42, and exclude retry
LogRAM-cli.exe app.log --any error --any warning --all orderId=42 --exclude retry --context 3 --max-count 100 --json

# Search a line range and print only the match count
LogRAM-cli.exe app.log timeout --start-line 100000 --end-line 200000 --count-only
```

Run `LogRAM-cli.exe --help` to see all options.

## MCP Server for AI Agents

`LogRAM-mcp` is a **stdio Model Context Protocol (MCP) server** designed for AI coding agents (Claude Desktop, Codex, Cursor, VS Code, Windsurf, etc.). Local logs are loaded into RAM on first use. For Linux logs, pass `ssh://host-alias/var/log/app.log` as `path` to search and read through your local OpenSSH config. MCP defaults to Native and falls back to Python automatically if Native is unavailable. Set `LOGRAM_SSH_BACKEND=python` in the MCP process environment to use Python directly. [SSH examples and limits](LogRAM-mcp/README.md#read-a-remote-linux-log-through-ssh)

Available tools (all marked `readOnlyHint: true`, `destructiveHint: false`):

- `search_log`: Search with plain text, regex, `include_any` (OR), `include_all` (AND), `exclude` (NOT), line ranges, context lines, and `max_results`.
- `read_log`: Read a bounded range of lines (1–2,000 lines) around a match without another search.
- `list_open_logs`: Inspect cached log paths and current RAM usage.
- `close_log`: Release cached logs and their SSH sessions.

### Quick Setup

**Option A — Portable Windows executable:** Download [LogRAM-mcp.exe](https://github.com/HBZHSN/LogRAM/releases/download/1.5.0/LogRAM-mcp.exe) and add it to your MCP client configuration (Claude Desktop / Cursor / Windsurf / VS Code):

```json
{
  "mcpServers": {
    "logram": {
      "command": "C:\\path\\to\\LogRAM-mcp.exe"
    }
  }
}
```

**Option B — Cross-platform .NET Tool (`LogRAM.Mcp`, Windows / macOS / Linux):** `LogRAM.Core` and `LogRAM-mcp` target cross-platform `net8.0` and ship with an Official MCP Registry manifest ([LogRAM-mcp/.mcp/server.json](LogRAM-mcp/.mcp/server.json)) and NuGet packaging ([LogRAM-mcp/README.md](LogRAM-mcp/README.md)):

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

Or build from source and register automatically for Codex:

```powershell
dotnet publish LogRAM-mcp/LogRAM-mcp.csproj -c Release -p:PublishProfile=win-x64
.\scripts\install-mcp.ps1 -ConfigureCodex
```

## FAQ

### How can I open a 10 GB log file on Windows?
Download the 64-bit standalone [LogRAM-win-x64.exe](https://github.com/HBZHSN/LogRAM/releases/download/1.5.0/LogRAM-win-x64.exe) (or install the x64 Notepad++ plugin). Ensure your machine has enough free physical RAM for the file plus its line index (roughly 1.15–1.3× file size depending on average line length; for a 10 GB file, 16 GB+ free RAM is recommended). Once loaded, repeated text and regex searches run directly in RAM across CPU cores.

### Can Notepad++ open multi-gigabyte log files?
Standard Notepad++ loads file text into its Scintilla editor buffer and often stalls or hits memory limits on multi-GB logs. With the **LogRAM Notepad++ plugin** (available via **Plugins → Plugins Admin → `LogRAM`**), opening `.log` / `.LOG` files automatically routes loading into LogRAM's x64 worker process while keeping Notepad++'s own buffer at a tiny read-only placeholder.

### How can I search large log files faster than grep for repeated queries?
Streaming tools like `grep` or `ripgrep` are excellent for one-shot scans, but each query rescans the file. LogRAM keeps the log bytes and line-offset index resident in RAM and searches with SIMD and multiple cores — in 3 GB validation, follow-up searches completed in **45–72 ms**.

### How can AI agents analyze large log files?
Point your MCP-compatible AI client (Claude, Codex, Cursor, etc.) at `LogRAM-mcp.exe`. The agent calls `search_log` with tight `max_results` and `context`, drills into interesting regions with `read_log`, and releases RAM via `close_log` when finished — avoiding context overflow and repeated full-file scans.

### How can I view remote Linux logs over SSH without downloading them?
Click **SSH** in LogRAM's standalone GUI or Notepad++ plugin, select a host from `%USERPROFILE%\.ssh\config`, and open the remote path. The selected Python or Native worker runs indexing, pagination, search, and live tail on the Linux host.

### How is LogRAM different from klogg and glogg?
`klogg` and `glogg` are cross-platform and keep log content primarily on disk, using much less RAM. **LogRAM** is Windows-focused and keeps local logs fully in RAM for faster repeated interactive search, while also offering native **Notepad++ integration**, **SSH remote Linux browsing**, a **JSON CLI**, and an **MCP server for AI agents**.

### How much RAM does LogRAM require?
For local files, LogRAM loads the entire raw file into memory plus a line-offset index (8 bytes per line) and active search match buffers. For example, a 3.06 GB file with 21.2M lines used ~3.51 GiB in the worker process during validation. Multi-tab sessions accumulate memory, and manual refresh temporarily holds the new copy before releasing the old one. For remote SSH logs, local RAM stays minimal because indexing remains on the Linux host under strict memory guardrails.

## Build from Source

Requires the [.NET 8 SDK](https://dotnet.microsoft.com/download/dotnet/8.0). Building the Notepad++ plugin also requires CMake and a C++ toolchain (MinGW-w64 for x64, or Visual Studio C++ build tools for x86/ARM64):

```powershell
# Build and install Notepad++ plugin (self-contained x64)
.\scripts\build-npp.ps1 -Architecture x64
.\scripts\install-npp.ps1 -NotepadDirectory 'C:\Program Files\Notepad++' -Architecture x64

# Run standalone GUI or CLI
dotnet run --project LogRAM/LogRAM.csproj
dotnet run --project LogRAM-cli/LogRAM-cli.csproj -- app.log error

# Publish standalone GUI (self-contained / framework-dependent) and MCP server
dotnet publish LogRAM/LogRAM.csproj -c Release -p:PublishProfile=win-x64
dotnet publish LogRAM/LogRAM.csproj -c Release -p:PublishProfile=win-x64-fd
dotnet publish LogRAM-mcp/LogRAM-mcp.csproj -c Release -p:PublishProfile=win-x64
```

Self-checks (SSH protocol tests require local Python 3 and do not connect to production hosts):

```powershell
python -B scripts/test_ssh_agent.py
dotnet run --project LogRAM-cli/LogRAM-cli.csproj -- --ssh-self-test
dotnet run --project LogRAM.Npp.Viewer/LogRAM.Npp.Viewer.csproj -- --self-test
dotnet run --project LogRAM-mcp/LogRAM-mcp.csproj -- --self-test
.\LogRAM\bin\x64\Release\net8.0-windows\LogRAM.exe --ssh-ui-self-test .\LogRAM\bin\ssh-ui-test
```

Architecture, design decisions, and 1.4.0/1.5.0 verification records (in Chinese): [Product](docs/PRODUCT.md) · [Architecture](docs/ARCHITECTURE.md) · [Verification Guide](docs/TEST_STYLE.md) · [Tasks & Evidence](docs/TASKS.md) · [Maintenance](AGENTS.md).

## Limitations

- Windows only and read-only; LogRAM does not edit log files.
- Native SSH and local viewing load the full log into the worker's memory. Python SSH keeps a line index and uses the remote Linux page cache for the log contents.
- Currently supports UTF-8 and GBK (GB2312) encodings.
- Chinese and other caseless text and mixed Chinese/English keywords use fast byte search; queries with non-ASCII cased characters prefilter candidate lines by a caseless byte anchor and then verify by decoding, while complex Unicode queries without such an anchor still decode line by line.
- Large files require an initial line-indexing pass when first opened.

## License

This project is licensed under the [MIT License](LICENSE).
