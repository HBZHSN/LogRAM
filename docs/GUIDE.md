# LogRAM User Guide & Reference

[English](GUIDE.md) | [简体中文](GUIDE.zh-CN.md) · [Back to README](../README.md) · [Website](https://hbzhsn.github.io/LogRAM/)

Detailed usage instructions, keyboard shortcuts, SSH configuration, CLI options, MCP setup, FAQ, and source build steps for **LogRAM v1.6.3**.

---

## GUI Usage

1. Click **Open** and select a log file (or drag-and-drop / open from Windows Explorer; repeated launches forward files to the existing window).
2. Choose **UTF-8** or **GBK** to match the file encoding.
3. Enter a query and press `Enter`; toggle regex (`.*`), case sensitivity (`Aa`), or **Advanced Search** (`in(...);notin(...)`) when needed.
4. Click a search result to jump to its source context. Click a line number in search results or in the source pane — or right-click a line and choose **Pin line** — to **pin** key events chronologically into the right-hand timeline pane across searches (pin markers sync across all three line-number columns; source lines do not need to be current matches).
5. Press `Ctrl+F` inside the search results pane for VS Code-style secondary find, with dual right-pane tabs (**Pinned** / **Secondary Find**).
6. Use **Refresh** to reload the file or **Live** to follow appended output in real time.
7. Hold the left mouse button and scroll to extend a text selection beyond the visible page; release, then press `Ctrl+C` or right-click **Copy**.
8. Configure font, theme, language, inactive-window memory unload timer, SSH backend, and `.log` / `.txt` file associations under **Settings**.

### Keyboard Shortcuts (GUI & Notepad++ Plugin)

| Shortcut | Standalone GUI | Notepad++ Plugin |
| --- | --- | --- |
| `Ctrl+F` | Focus search box (or floating secondary find inside results) | Focus search box (or floating secondary find inside results) |
| `Ctrl+G` | Jump to line number | Jump to line number |
| `F3` / `Shift+F3` | Next / previous search match | Next / previous search match |
| `Esc` | Cancel load/search or close floating find bar | Cancel load/search or close floating find bar |
| `Ctrl+Alt+L` | — | Toggle between LogRAM and regular Notepad++ editor (remappable) |
| `Ctrl+O` / `Ctrl+W` / `Ctrl+N` | — | Forwarded to Notepad++ open / close / new |
| `Ctrl+Tab` / `Ctrl+Shift+Tab` | — | Switch Notepad++ tabs |

### Advanced Include / Exclude Syntax

Works identically across Standalone GUI, Notepad++ plugin, and CLI:

```text
in(error,warning);notin(retry,ignored)
```

Include and exclude keywords accept arbitrary text — including Chinese, emoji, and fullwidth punctuation. The visual dialog escapes `, ; ( ) \` automatically; when typing manually, use `\,`, `\;`, `\(`, `\)`, and `\\` for literal characters.

---

## Notepad++ Large File Plugin

LogRAM is listed in the **official Notepad++ plugin list** ([PR #1220](https://github.com/notepad-plus-plus/nppPluginList/pull/1220) & [PR #1301](https://github.com/notepad-plus-plus/nppPluginList/pull/1301) merged; [PR #1329](https://github.com/notepad-plus-plus/nppPluginList/pull/1329) submitted for 1.6.3).

### Install via Official Plugins Admin (Recommended)

Open Notepad++ (8.9.8.1+, x64 recommended) → **Plugins → Plugins Admin...** → search **`LogRAM`** → check and click **Install**.

### Manual Installation (Immediate v1.6.3 Upgrade)

1. Check your Notepad++ architecture (`? → Debug Info...`) and download `LogRAM.Npp-1.6.3-x64.zip` or `LogRAM.Npp-1.6.3-x86.zip` from [GitHub Releases](https://github.com/HBZHSN/LogRAM/releases/tag/1.6.3) (self-contained, includes .NET 8 runtime).
2. Close Notepad++ and copy the entire `LogRAM.Npp` folder into Notepad++'s `plugins` directory (overwrite when upgrading).
3. Restart Notepad++. Opening any `.log` / `.LOG` file via Open, recent files, command line, or tabs automatically activates LogRAM while keeping Notepad++'s editor buffer at a tiny read-only placeholder (`105 bytes` / `77.5 MiB` working set in 3.06 GB validation).

```text
Notepad++/plugins/LogRAM.Npp/
  LogRAM.Npp.dll
  LogRAM.Npp.Viewer.exe
  ...supporting DLLs, runtime, and license files
```

> If using `*-plugin-admin.zip` manually, extract its files into `plugins/LogRAM.Npp/` (not directly into `plugins/`).

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/npp-dark.png" />
  <source media="(prefers-color-scheme: light)" srcset="images/npp-light.png" />
  <img src="images/npp-dark.png" alt="LogRAM Notepad++ plugin workspace" width="820" />
</picture>

</div>

Switch encoding via Notepad++'s **Encoding** menu (UTF-8 or **Character sets → Chinese → GB2312**). Press `Ctrl+Alt+L` anytime to toggle between LogRAM and the standard Notepad++ editor. See [LogRAM.Npp/README.md](../LogRAM.Npp/README.md) (Chinese) and [LogRAM.Npp/VALIDATION.md](../LogRAM.Npp/VALIDATION.md) for full host behavior and 3.06 GB test evidence.

---

## SSH Remote Log Viewer

Both the standalone GUI (**SSH** button) and the Notepad++ plugin (**SSH** toolbar button or **Plugins → LogRAM → Open SSH log...**) — as well as `LogRAM-mcp` (`ssh://host-alias/path`) — browse and search remote Linux logs directly over SSH without downloading full files.

### Setup & Backends

1. Requires Windows OpenSSH (`ssh.exe`) locally. Reads hosts from `%USERPROFILE%\.ssh\config` (including explicit aliases in `Include` files), honoring configured user, port, `IdentityFile`, `ProxyJump`, and `ProxyCommand`.
2. Verify the host key and prepare key or `ssh-agent` authentication once in a terminal (`ssh HOST`). LogRAM uses non-interactive authentication and does not prompt for passwords or passphrases.
3. Choose the backend under **Settings → SSH backend** (standalone GUI) or in the Notepad++ SSH dialog:
   - **Native (default)**: Deploys the bundled Linux x64/arm64 Native AOT worker built from LogRAM's SIMD search engine.
   - **Python (automatic fallback)**: If Native cannot run on the remote host's architecture or glibc, that session automatically falls back to the Python 3.7+ worker (future connections try Native first again unless Python is explicitly selected). The footer displays the active backend and remote worker version.
4. Click **Connect / Browse** and filter remote entries as you type (`/var/log/a` lists matching entries after a 250 ms pause), or type any full path (`~` expands to the remote user's home directory).

### Caching, Guardrails & Paging

- **Remote cache**: The selected worker is cached under `~/.cache/logram-ssh/` with SHA-256 and version verification on every connection, uploading only when missing or updated (atomic replacement with `flock` and `sha256sum`).
- **Memory budget**: Both Native and Python enforce Linux host RAM and cgroup v1/v2 container limits, reserving **20% of available memory or 64 MiB** (whichever is larger). The footer displays remote host free memory and worker RSS every 2 s while idle.
- **Full-count scrollbar & batching**: Searches report total match counts and size the scrollbar across all matches. Scrolling down or dragging directly to the bottom automatically fetches successive batches of up to **~10 MiB**. Clicking **All** in secondary `Ctrl+F` find loads remaining batches (cancellable) before filtering. Export covers loaded results.
- **Limits**: Single lines cap at **16 KiB** (marked when truncated); directory listings cap at **1,000 entries**. Native uses .NET regex and Python uses Python `re` (both apply a 2 s timeout per line).

When building LogRAM from source, build the Linux Native worker before packaging the client ([build steps](TEST_STYLE.md#构建-native-ssh-工作进程)).

---

## Command Line

`LogRAM-cli` shares the exact same search engine and supports OR (`--any`), AND (`--all`), NOT (`--exclude`), regex, line ranges, context lines, match counts, JSON output, and read-only benchmarking:

```powershell
# Match error or warning, require orderId=42, exclude retry, output JSON with 3 context lines
LogRAM-cli.exe app.log --any error --any warning --all orderId=42 --exclude retry --context 3 --max-count 100 --json

# Count matches within a specific line range
LogRAM-cli.exe app.log timeout --start-line 100000 --end-line 200000 --count-only

# Benchmark directly against any local log file (read-only)
LogRAM-cli.exe --benchmark C:\path\large.log --repeat 100 --json
```

Run `LogRAM-cli.exe --help` for all flags.

---

## MCP Server

`LogRAM-mcp` is a read-only stdio **Model Context Protocol (MCP)** server for AI coding agents (Claude Desktop, Claude Code, Codex, Cursor, Windsurf, VS Code, OpenCode).

- **Tools** (all annotated `readOnlyHint: true`, `destructiveHint: false`): `search_log`, `read_log` (1–2,000 lines), `list_open_logs`, `close_log`.
- **Remote Linux via SSH**: Pass `ssh://host-alias/var/log/app.log` as `path`. Defaults to Native AOT with automatic Python fallback; set `LOGRAM_SSH_BACKEND=python` to force Python. Responses include `sshBackend` and `sshWorkerVersion`.

### Windows Self-Contained Binary

Download [`LogRAM-mcp.exe`](https://github.com/HBZHSN/LogRAM/releases/download/1.6.3/LogRAM-mcp.exe) and add to your MCP client config:

```json
{
  "mcpServers": {
    "logram": {
      "command": "C:\\path\\to\\LogRAM-mcp.exe"
    }
  }
}
```

### Build & Register for Codex (or Cross-Platform .NET Tool)

```powershell
dotnet publish LogRAM-mcp/LogRAM-mcp.csproj -c Release -p:PublishProfile=win-x64
.\scripts\install-mcp.ps1 -ConfigureCodex
```

`LogRAM.Core` and `LogRAM-mcp` also target cross-platform `net8.0` (Windows / macOS / Linux); see [LogRAM-mcp/README.md](../LogRAM-mcp/README.md) for SSH reply limits and `.NET Tool` packaging details.

---

## Comparison with Other Log Viewers

| Tool | Platform | Data Model | Multi-GB Repeated Search | Notepad++ Plugin | SSH Remote (No Download) | Live Tail | MCP Server | Editing |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **LogRAM** | Windows (CLI/MCP cross-platform source) | In-memory locally & Native SSH / remote index with Python SSH | **36.5–197.7 ms** (35+ GB/s) | Yes (official list) | Yes (Native AOT + Python) | Yes | Yes (local + `ssh://`) | Read-only |
| **klogg / glogg** | Win / macOS / Linux | Disk-backed index | Fast, disk/page-cache bound | No | No | Yes | No | Read-only |
| **LogExpert** | Windows | Disk-backed / buffered | Moderate on multi-GB | No | Via plugins / SFTP | Yes | No | Read-only |
| **Notepad++ (built-in)** | Windows | Full Scintilla buffer | Fails or stalls on multi-GB | Host app | Via NppFTP (downloads file) | Monitoring | No | Full editor |
| **ripgrep (`rg`)** | Win / macOS / Linux | Streaming CLI scan | Fast per run, re-reads file/cache | No | Manual SSH shell | No | No | Read-only |

- Choose **LogRAM** when you repeatedly search, pin timelines, open `.log` inside Notepad++, inspect Linux logs over SSH without downloading, or feed logs to AI agents on Windows with RAM headroom.
- Choose **klogg** for macOS/Linux desktops or low-RAM inspection of 20 GB+ files.
- Choose **ripgrep** for one-shot recursive scans across many files in a terminal.

---

## FAQ

### How can I open a 10 GB log file on Windows?
Download 64-bit [`LogRAM-win-x64.exe`](https://github.com/HBZHSN/LogRAM/releases/download/1.6.3/LogRAM-win-x64.exe) (or the x64 Notepad++ plugin). Ensure free physical RAM is roughly 1.15–1.3× file size (16 GB+ free recommended for 10 GB).

### How much RAM does LogRAM require?
Local files hold raw bytes plus an 8-byte-per-line index and active match buffers (~1.15–1.3× file size; 3.06 GB / 21.2M lines used ~3.51 GiB in validation; 5 GB / 43.1M lines used ~5.56 GiB). Multi-tab usage accumulates; manual refresh in Notepad++ briefly holds the new copy before releasing the old one. For SSH logs, local RAM stays minimal because indexing runs on Linux.

### How does Chinese / Unicode search stay fast?
Caseless scripts (Chinese, Japanese, Korean, emoji, numbers) and mixed queries run direct byte-level search; queries containing non-ASCII cased characters or GBK prefilter candidate lines by a caseless byte anchor and verify by decoding; only anchor-free complex Unicode queries decode line by line.

### How can I reproduce the benchmarks on my hardware?
```powershell
.\benchmarks\run-benchmark.ps1 -Sizes '100MB','1GB','5GB'
```

---

## Build from Source

Requires the [.NET 8 SDK](https://dotnet.microsoft.com/download/dotnet/8.0). Building the Notepad++ plugin also requires CMake and a C++ toolchain (MinGW-w64 for x64, or Visual Studio C++ Build Tools for x86/ARM64):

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

### Self-Checks

SSH protocol tests require local Python 3 and do not connect to production hosts:

```powershell
python -B scripts/test_ssh_agent.py
dotnet run --project LogRAM-cli/LogRAM-cli.csproj -- --ssh-self-test
dotnet run --project LogRAM.Npp.Viewer/LogRAM.Npp.Viewer.csproj -- --self-test
dotnet run --project LogRAM-mcp/LogRAM-mcp.csproj -- --self-test
.\LogRAM\bin\x64\Release\net8.0-windows\LogRAM.exe --ssh-ui-self-test .\LogRAM\bin\ssh-ui-test
```
