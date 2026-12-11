# LogRAM Reproducible Benchmark Suite

This directory contains the reproducible performance benchmark harness and measured results for **LogRAM**.

## Why These Workloads?

LogRAM loads local log files fully into RAM and builds an 8-byte-per-line offset index. That architecture makes an explicit engineering trade-off:

- **Cost**: Higher RAM usage (~1.15–1.3× file size) and a one-time scan when opening the file.
- **Payoff**: Once loaded, repeated interactive searches (plain text, case-insensitive, regex, boolean combinations) and AI agent MCP calls scan memory across CPU cores with SIMD vectorization instead of re-reading from disk.

Therefore, this suite measures both sides transparently:

1. **Initial load & line-indexing latency** (plus honest Working Set / Peak RSS memory).
2. **Single plain-text, case-insensitive, and regex query latency** and throughput (`GB/s`).
3. **100 repeated sequential queries** — the interactive troubleshooting workload LogRAM is designed for.
4. **End-to-end `LogRAM-mcp` stdio JSON-RPC latency** — first cold `search_log` vs cached `search_log` (`cacheHit: true`) vs bounded `read_log`.
5. **Exactness & baseline comparison** — cross-checked against `ripgrep` (`rg`, auto-detected when on `PATH`) and an independent .NET `StreamReader` pass.
6. **AI-agent paired workload** — identical multi-search exam run by sub-agents with LogRAM MCP vs shell-only search (10 paired rounds, Darwin 180B, 2026-12-11); token/cost/tool-time statistics recomputed from session records (§4 of [RESULTS.md](RESULTS.md)).

## Quick Start

```powershell
# Run default 100 MB, 1 GB, and 5 GB suite
.\benchmarks\run-benchmark.ps1

# Include 10 GB (recommended: 16+ GiB free RAM)
.\benchmarks\run-benchmark.ps1 -Sizes 100MB,1GB,5GB,10GB

# Keep generated .log files to compare manually in klogg, glogg, LogExpert, or Notepad++
.\benchmarks\run-benchmark.ps1 -Sizes 100MB,1GB,5GB -KeepFiles
```

Or run the CLI benchmark runner directly against any existing log file on your machine (read-only):

```powershell
dotnet run --project LogRAM-cli/LogRAM-cli.csproj -c Release -- --benchmark 'C:\path\your.log' --repeat 100
```

## Latest Measured Results

See [RESULTS.md](RESULTS.md) (raw machine-readable metrics for the automated suite in [results.json](results.json); §4 reports the 2026-12-11 AI-agent paired test with raw per-session data in [agent-benchmark-2026-12-11.json](agent-benchmark-2026-12-11.json)).
For the historical real-world 3.06 GB Notepad++ host integration measurement, see [LogRAM.Npp/VALIDATION.md](../LogRAM.Npp/VALIDATION.md#真实大日志).
