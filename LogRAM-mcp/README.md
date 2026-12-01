# LogRAM.Mcp — In-Memory Large Log MCP Server

A read-only stdio **Model Context Protocol (MCP)** server backed by [LogRAM](https://github.com/HBZHSN/LogRAM)'s in-memory SIMD and multi-core search engine.

When an AI coding agent inspects a multi-gigabyte log file, `LogRAM.Mcp` loads and indexes the file into RAM once and reuses that cache across follow-up `search_log` and `read_log` calls — delivering millisecond-level queries without blowing up the model's context window or re-scanning disk.

## Tools

All tools are strictly read-only (`readOnlyHint: true`, `destructiveHint: false`):

- `search_log` — Plain text, regex, `include_any` (OR), `include_all` (AND), `exclude` (NOT), case sensitivity, line ranges, context lines, `max_results`, and incremental `refresh`.
- `read_log` — Bounded line-range reads (1–2,000 lines) directly from the RAM cache.
- `list_open_logs` — Reports cached log paths, line counts, and current memory usage.
- `close_log` — Releases one or all cached logs from memory.

## Install & Run

### Option 1: .NET Tool / `dnx` (Cross-Platform: Windows, macOS, Linux)

Requires the [.NET 8+ Runtime / SDK](https://dotnet.microsoft.com/download/dotnet/8.0) (or .NET 10+ SDK for one-shot `dnx`):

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

Or install globally as a .NET Tool:

```bash
dotnet tool install -g LogRAM.Mcp
```

```json
{
  "mcpServers": {
    "logram": {
      "command": "logram-mcp"
    }
  }
}
```

### Option 2: Self-Contained Windows Executable (No .NET Required)

Download `LogRAM-mcp.exe` from [GitHub Releases](https://github.com/HBZHSN/LogRAM/releases/latest):

```json
{
  "mcpServers": {
    "logram": {
      "command": "C:\\path\\to\\LogRAM-mcp.exe"
    }
  }
}
```

## Memory Notes

Each opened log stays in RAM alongside its 8-byte-per-line index (~1.15–1.3× file size) until `close_log` is called or the MCP process exits. Supports UTF-8 and GBK (GB2312).

## Publishing to NuGet.org & Official MCP Registry

```powershell
# 1. Pack NuGet tool (includes .mcp/server.json and README.md)
dotnet pack LogRAM-mcp/LogRAM-mcp.csproj -c Release -o artifacts/nuget

# 2. Push to NuGet.org
dotnet nuget push artifacts/nuget/LogRAM.Mcp.1.5.0.nupkg --api-key $env:NUGET_API_KEY --source https://api.nuget.org/v3/index.json

# 3. Publish to Official MCP Registry (requires mcp-publisher authenticated with GitHub)
Push-Location LogRAM-mcp/.mcp
mcp-publisher login github
mcp-publisher publish
Pop-Location
```

## Links

- Project homepage: https://hbzhsn.github.io/LogRAM/mcp/
- Source code: https://github.com/HBZHSN/LogRAM
- License: MIT
