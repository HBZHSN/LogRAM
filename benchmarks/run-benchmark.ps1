<#
.SYNOPSIS
    Reproducible performance benchmark suite for LogRAM (GUI/CLI engine + MCP server) vs ripgrep and .NET StreamReader.

.EXAMPLE
    .\benchmarks\run-benchmark.ps1
    .\benchmarks\run-benchmark.ps1 -Sizes 100MB,1GB,5GB
    .\benchmarks\run-benchmark.ps1 -Sizes 100MB,1GB,5GB,10GB -KeepFiles
#>
[CmdletBinding()]
param(
    [string[]]$Sizes = @('100MB', '1GB', '5GB'),
    [int]$Repeat = 100,
    [int]$McpRepeat = 10,
    [int]$RgRepeat = 10,
    [string]$WorkDir = '',
    [switch]$KeepFiles,
    [switch]$SkipBuild,
    [string]$OutputMarkdown = '',
    [string]$OutputJson = ''
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$repoRoot = Split-Path -Parent $PSScriptRoot
if ([string]::IsNullOrWhiteSpace($WorkDir)) {
    $WorkDir = Join-Path ([System.IO.Path]::GetTempPath()) ("LogRAM-bench-" + [Guid]::NewGuid().ToString('N').Substring(0, 8))
}
if ([string]::IsNullOrWhiteSpace($OutputMarkdown)) {
    $OutputMarkdown = Join-Path $PSScriptRoot 'RESULTS.md'
}
if ([string]::IsNullOrWhiteSpace($OutputJson)) {
    $OutputJson = Join-Path $PSScriptRoot 'results.json'
}

function Resolve-SizeSpec([string]$raw) {
    if ($raw -match '^(\d+(?:\.\d+)?)\s*(MB|GB)$') {
        $num = [double]$matches[1]
        $unit = $matches[2].ToUpperInvariant()
        $bytes = if ($unit -eq 'MB') { [long]($num * 1000L * 1000L) } else { [long]($num * 1000L * 1000L * 1000L) }
        return [pscustomobject]@{ Label = "$($matches[1]) $unit"; FileTag = "$($matches[1])$unit"; Bytes = $bytes }
    }
    $numeric = 0L
    if ([long]::TryParse($raw, [ref]$numeric) -and $numeric -gt 0) {
        if (($numeric % (1024L * 1024L * 1024L)) -eq 0) {
            $g = [long]($numeric / (1024L * 1024L * 1024L))
            return [pscustomobject]@{ Label = "$g GiB"; FileTag = "${g}GiB"; Bytes = $numeric }
        }
        if (($numeric % (1024L * 1024L)) -eq 0) {
            $m = [long]($numeric / (1024L * 1024L))
            return [pscustomobject]@{ Label = "$m MiB"; FileTag = "${m}MiB"; Bytes = $numeric }
        }
        return [pscustomobject]@{ Label = "$([math]::Round($numeric / 1e6, 1)) MB"; FileTag = "${numeric}B"; Bytes = $numeric }
    }
    throw "Unsupported size label '$raw'. Use e.g. '100MB','1GB','5GB','10GB'."
}

function New-DeterministicLog([string]$Path, [long]$TargetBytes) {
    $blockBuilder = [System.Text.StringBuilder]::new(2 * 1024 * 1024)
    $lineIndex = 0L
    # Build a deterministic ~2 MiB block of 16,384 realistic structured log lines (~128 B each)
    # Match rates: SendOrder every 2,000 lines, ERROR+orderId every 10,000 lines
    for ($i = 0; $i -lt 10000; $i++) {
        $worker = ($i % 8) + 1
        $sec = $i % 60
        $ms = $i % 1000
        if (($i % 10000) -eq 4242) {
            [void]$blockBuilder.AppendFormat("2026-12-01 09:30:{0:D2}.{1:D3} [ERROR] [worker-{2}] request_id=req-{3:D8} orderId={4} timeout upstream=gateway-02 retry=0`n", $sec, $ms, $worker, $i, 100000 + $i)
        } elseif (($i % 2000) -eq 1000) {
            [void]$blockBuilder.AppendFormat("2026-12-01 09:30:{0:D2}.{1:D3} [WARN ] [worker-{2}] request_id=req-{3:D8} orderId={4} SendOrder latency=48ms status=202`n", $sec, $ms, $worker, $i, 200000 + $i)
        } else {
            [void]$blockBuilder.AppendFormat("2026-12-01 09:30:{0:D2}.{1:D3} [INFO ] [worker-{2}] request_id=req-{3:D8} status=200 elapsed=12ms msg=Request completed ok`n", $sec, $ms, $worker, $i)
        }
        $lineIndex++
    }
    $blockBytes = [System.Text.Encoding]::UTF8.GetBytes($blockBuilder.ToString())
    $written = 0L
    $sw = [System.Diagnostics.Stopwatch]::StartNew()
    $fs = [System.IO.FileStream]::new($Path, [System.IO.FileMode]::Create, [System.IO.FileAccess]::Write, [System.IO.FileShare]::None, 4 * 1024 * 1024)
    try {
        while ($written + $blockBytes.Length -le $TargetBytes) {
            $fs.Write($blockBytes, 0, $blockBytes.Length)
            $written += $blockBytes.Length
        }
        if ($written -lt $TargetBytes) {
            # Finish on a complete line boundary >= remaining target
            $rem = $TargetBytes - $written
            $cut = [Array]::IndexOf($blockBytes, [byte]10, [int][Math]::Min($rem, $blockBytes.Length - 1))
            if ($cut -lt 0) { $cut = $blockBytes.Length - 1 }
            $fs.Write($blockBytes, 0, $cut + 1)
            $written += ($cut + 1)
        }
    } finally {
        $fs.Dispose()
    }
    $sw.Stop()
    return [pscustomobject]@{
        Bytes = $written
        GenerateMs = [math]::Round($sw.Elapsed.TotalMilliseconds, 1)
    }
}

function Measure-McpLatency([string]$McpExe, [string]$LogPath, [string]$Pattern, [int]$CachedRuns) {
    $psi = [System.Diagnostics.ProcessStartInfo]::new($McpExe)
    $psi.UseShellExecute = $false
    $psi.RedirectStandardInput = $true
    $psi.RedirectStandardOutput = $true
    $psi.RedirectStandardError = $true
    $psi.StandardInputEncoding = [System.Text.UTF8Encoding]::new($false)
    $psi.StandardOutputEncoding = [System.Text.UTF8Encoding]::new($false)
    $psi.CreateNoWindow = $true

    $proc = [System.Diagnostics.Process]::Start($psi)
    try {
        function Invoke-Rpc([hashtable]$Payload) {
            $json = $Payload | ConvertTo-Json -Depth 8 -Compress
            $sw = [System.Diagnostics.Stopwatch]::StartNew()
            $proc.StandardInput.WriteLine($json)
            $proc.StandardInput.Flush()
            $respLine = $proc.StandardOutput.ReadLine()
            $sw.Stop()
            if ([string]::IsNullOrEmpty($respLine)) {
                $err = $proc.StandardError.ReadToEnd()
                throw "MCP process exited unexpectedly. Stderr: $err"
            }
            return [pscustomobject]@{
                ElapsedMs = $sw.Elapsed.TotalMilliseconds
                Response = ($respLine | ConvertFrom-Json)
            }
        }

        [void](Invoke-Rpc @{ jsonrpc = '2.0'; id = 1; method = 'initialize'; params = @{ protocolVersion = '2025-11-25'; capabilities = @{}; clientInfo = @{ name = 'logram-bench'; version = '1.0' } } })

        $cold = Invoke-Rpc @{
            jsonrpc = '2.0'; id = 2; method = 'tools/call'
            params = @{ name = 'search_log'; arguments = @{ path = $LogPath; query = $Pattern; case_sensitive = $true; max_results = 20 } }
        }
        $coldBody = ($cold.Response.result.content[0].text | ConvertFrom-Json)
        if ($coldBody.cacheHit -ne $false) { throw "Expected cacheHit=false on first MCP call." }

        $warmSamples = [System.Collections.Generic.List[double]]::new()
        $id = 3
        for ($i = 0; $i -lt $CachedRuns; $i++) {
            $w = Invoke-Rpc @{
                jsonrpc = '2.0'; id = $id++; method = 'tools/call'
                params = @{ name = 'search_log'; arguments = @{ path = $LogPath; query = $Pattern; case_sensitive = $true; max_results = 20 } }
            }
            $wb = ($w.Response.result.content[0].text | ConvertFrom-Json)
            if ($wb.cacheHit -ne $true) { throw "Expected cacheHit=true on cached MCP call." }
            $warmSamples.Add($w.ElapsedMs)
        }

        $readSamples = [System.Collections.Generic.List[double]]::new()
        for ($i = 0; $i -lt $CachedRuns; $i++) {
            $r = Invoke-Rpc @{
                jsonrpc = '2.0'; id = $id++; method = 'tools/call'
                params = @{ name = 'read_log'; arguments = @{ path = $LogPath; start_line = 4240; line_count = 50 } }
            }
            $readSamples.Add($r.ElapsedMs)
        }

        [void](Invoke-Rpc @{ jsonrpc = '2.0'; id = $id++; method = 'tools/call'; params = @{ name = 'close_log'; arguments = @{ path = $LogPath } } })
        $proc.StandardInput.Close()
        $proc.WaitForExit(5000) | Out-Null

        $warmSorted = @($warmSamples | Sort-Object)
        $readSorted = @($readSamples | Sort-Object)
        return [pscustomobject]@{
            ColdSearchMs = [math]::Round($cold.ElapsedMs, 2)
            WarmSearchRuns = $CachedRuns
            WarmSearchMedianMs = [math]::Round($warmSorted[[int]($warmSorted.Count / 2)], 2)
            WarmSearchMeanMs = [math]::Round(($warmSamples | Measure-Object -Average).Average, 2)
            ReadLinesMedianMs = [math]::Round($readSorted[[int]($readSorted.Count / 2)], 2)
            MatchCount = $coldBody.matchCount
        }
    } finally {
        if (-not $proc.HasExited) { $proc.Kill() }
        $proc.Dispose()
    }
}

function Measure-Ripgrep([string]$RgPath, [string]$LogPath, [string]$Pattern, [string]$CiPattern, [string]$RegexPattern, [int]$Runs) {
    function Run-Rg([string[]]$RgArgs) {
        $sw = [System.Diagnostics.Stopwatch]::StartNew()
        $out = & $RgPath @RgArgs 2>$null
        $sw.Stop()
        $cnt = 0L
        if ($out -and [long]::TryParse(($out | Select-Object -First 1).Trim(), [ref]$cnt)) { }
        return [pscustomobject]@{ ElapsedMs = $sw.Elapsed.TotalMilliseconds; Count = $cnt }
    }

    $singlePlain = Run-Rg @('--no-config', '-F', '-c', '--', $Pattern, $LogPath)
    $singleCi = Run-Rg @('--no-config', '-F', '-i', '-c', '--', $CiPattern, $LogPath)
    $regex = Run-Rg @('--no-config', '-c', '--', $RegexPattern, $LogPath)

    $samples = [System.Collections.Generic.List[double]]::new()
    $totalSw = [System.Diagnostics.Stopwatch]::StartNew()
    for ($i = 0; $i -lt $Runs; $i++) {
        if (($i % 2) -eq 0) {
            $res = Run-Rg @('--no-config', '-F', '-c', '--', $Pattern, $LogPath)
        } else {
            $res = Run-Rg @('--no-config', '-F', '-i', '-c', '--', $CiPattern, $LogPath)
        }
        $samples.Add($res.ElapsedMs)
    }
    $totalSw.Stop()
    $sorted = @($samples | Sort-Object)
    $meanMs = ($samples | Measure-Object -Average).Average
    return [pscustomobject]@{
        SinglePlainMs = [math]::Round($singlePlain.ElapsedMs, 2)
        PlainMatches = $singlePlain.Count
        SingleCiMs = [math]::Round($singleCi.ElapsedMs, 2)
        CiMatches = $singleCi.Count
        RegexMs = [math]::Round($regex.ElapsedMs, 2)
        RegexMatches = $regex.Count
        MeasuredRuns = $Runs
        MeasuredTotalMs = [math]::Round($totalSw.Elapsed.TotalMilliseconds, 2)
        MedianMs = [math]::Round($sorted[[int]($sorted.Count / 2)], 2)
        MeanMs = [math]::Round($meanMs, 2)
        Projected100Ms = [math]::Round($meanMs * 100.0, 1)
    }
}

if (-not $SkipBuild) {
    Write-Host "Building LogRAM-cli and LogRAM-mcp (Release)..." -ForegroundColor Cyan
    & dotnet build (Join-Path $repoRoot 'LogRAM-cli\LogRAM-cli.csproj') -c Release -v minimal
    if ($LASTEXITCODE -ne 0) { throw "Failed to build LogRAM-cli." }
    & dotnet build (Join-Path $repoRoot 'LogRAM-mcp\LogRAM-mcp.csproj') -c Release -v minimal
    if ($LASTEXITCODE -ne 0) { throw "Failed to build LogRAM-mcp." }
}

$cliExe = Join-Path $repoRoot 'LogRAM-cli\bin\Release\net8.0\LogRAM-cli.exe'
$mcpExe = Join-Path $repoRoot 'LogRAM-mcp\bin\Release\net8.0\LogRAM-mcp.exe'
if (-not (Test-Path $cliExe)) { throw "Missing CLI binary: $cliExe" }
if (-not (Test-Path $mcpExe)) { throw "Missing MCP binary: $mcpExe" }

# 版本取自本次构建的程序集，缺失时回退到唯一版本源 Directory.Build.props
$cliDll = Join-Path $repoRoot 'LogRAM-cli\bin\Release\net8.0\LogRAM-cli.dll'
$logRamVersion = 'unknown'
if (Test-Path -LiteralPath $cliDll) {
    $rawVersion = (Get-Item -LiteralPath $cliDll).VersionInfo.FileVersion
    if ($rawVersion) { $logRamVersion = (($rawVersion.Split('.') | Select-Object -First 3) -join '.') }
}
if ($logRamVersion -eq 'unknown') {
    $propsText = [IO.File]::ReadAllText((Join-Path $repoRoot 'Directory.Build.props'))
    if ($propsText -match '<Version>([\d.]+)</Version>') { $logRamVersion = $matches[1] }
}

$rgCmd = Get-Command rg -ErrorAction SilentlyContinue
$rgVersion = if ($rgCmd) { (& $rgCmd.Source --version | Select-Object -First 1).Trim() } else { $null }

$cpu = Get-CimInstance Win32_Processor | Select-Object -First 1
$cs = Get-CimInstance Win32_ComputerSystem
$os = Get-CimInstance Win32_OperatingSystem
$dotnetVer = (& dotnet --version).Trim()

$envMeta = [ordered]@{
    dateUtc = (Get-Date).ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ssZ')
    os = "$($os.Caption.Trim()) ($($os.Version))"
    cpu = "$($cpu.Name.Trim()) ($($cpu.NumberOfCores)C/$($cpu.NumberOfLogicalProcessors)T)"
    totalRamGiB = [math]::Round($cs.TotalPhysicalMemory / 1GB, 1)
    dotnetSdk = $dotnetVer
    ripgrep = $rgVersion
    logRamVersion = $logRamVersion
    repeatQueries = $Repeat
    mcpCachedRuns = $McpRepeat
    ripgrepRepeatRuns = $RgRepeat
}

New-Item -ItemType Directory -Path $WorkDir -Force | Out-Null
$results = [System.Collections.Generic.List[object]]::new()

try {
    foreach ($rawSize in $Sizes) {
        $spec = Resolve-SizeSpec $rawSize
        $label = $spec.Label
        $targetBytes = $spec.Bytes
        $logPath = Join-Path $WorkDir ("bench-$($spec.FileTag).log")
        Write-Host "`n[$label] Generating deterministic log ($logPath)..." -ForegroundColor Cyan
        $gen = New-DeterministicLog -Path $logPath -TargetBytes $targetBytes
        Write-Host "  Generated $($gen.Bytes.ToString('N0')) bytes in $($gen.GenerateMs) ms"

        # Note: file is freshly written, so OS page cache is warm (disclosed honestly in report).
        Write-Host "[$label] Running LogRAM in-memory benchmark ($Repeat repeated queries)..." -ForegroundColor Cyan
        $benchArgs = @('--benchmark', $logPath, '--pattern', 'SendOrder', '--ci-pattern', 'error', '--regex', 'ERROR.*orderId=\d+', '--repeat', "$Repeat", '--json')
        if ($targetBytes -ge 5000000000L) {
            # Verify exactness via ripgrep on 5 GB+ to avoid slow 20s single-threaded StreamReader pass, or keep baseline on <= 1 GB
            $benchArgs += '--no-baseline'
        }
        $cliJsonText = & $cliExe @benchArgs
        if ($LASTEXITCODE -ne 0) { throw "LogRAM benchmark failed on $label." }
        $logram = ($cliJsonText -join "`n") | ConvertFrom-Json

        Write-Host "[$label] Running LogRAM-mcp stdio JSON-RPC latency test..." -ForegroundColor Cyan
        $mcp = Measure-McpLatency -McpExe $mcpExe -LogPath $logPath -Pattern 'SendOrder' -CachedRuns $McpRepeat

        $rg = $null
        if ($rgCmd) {
            Write-Host "[$label] Running $rgVersion baseline ($RgRepeat repeated invocations)..." -ForegroundColor Cyan
            $rg = Measure-Ripgrep -RgPath $rgCmd.Source -LogPath $logPath -Pattern 'SendOrder' -CiPattern 'error' -RegexPattern 'ERROR.*orderId=\d+' -Runs $RgRepeat
            if ($rg.PlainMatches -ne $logram.plainMatches -or $rg.CiMatches -ne $logram.ciMatches -or $rg.RegexMatches -ne $logram.regexMatches) {
                throw "Match count mismatch between LogRAM and ripgrep on ${label}: plain $($logram.plainMatches)/$($rg.PlainMatches), ci $($logram.ciMatches)/$($rg.CiMatches), regex $($logram.regexMatches)/$($rg.RegexMatches)"
            }
        }

        $results.Add([ordered]@{
            label = $label
            cacheState = 'warm OS page cache (freshly generated file)'
            logram = $logram
            mcp = $mcp
            ripgrep = $rg
        })

        if (-not $KeepFiles) {
            Remove-Item -LiteralPath $logPath -Force -ErrorAction SilentlyContinue
        }
    }
} finally {
    if (-not $KeepFiles -and (Test-Path $WorkDir)) {
        Remove-Item -LiteralPath $WorkDir -Recurse -Force -ErrorAction SilentlyContinue
    }
}

$payload = [ordered]@{
    environment = $envMeta
    benchmarks = $results
}
$payload | ConvertTo-Json -Depth 10 | Set-Content -LiteralPath $OutputJson -Encoding UTF8

# Render reproducible Markdown report
$md = [System.Text.StringBuilder]::new()
[void]$md.AppendLine('# LogRAM Performance Benchmark Results')
[void]$md.AppendLine()
[void]$md.AppendLine('> Reproducible automated benchmark generated by [`benchmarks/run-benchmark.ps1`](run-benchmark.ps1). Timings reflect the specific hardware and warm OS page-cache conditions listed below and are not universal guarantees.')
[void]$md.AppendLine()
[void]$md.AppendLine('## Test Environment')
[void]$md.AppendLine()
[void]$md.AppendLine('| Property | Value |')
[void]$md.AppendLine('| --- | --- |')
[void]$md.AppendLine("| Date (UTC) | ``$($envMeta.dateUtc)`` |")
[void]$md.AppendLine("| OS | $($envMeta.os) |")
[void]$md.AppendLine("| CPU | $($envMeta.cpu) |")
[void]$md.AppendLine("| Physical RAM | $($envMeta.totalRamGiB) GiB |")
[void]$md.AppendLine("| .NET SDK | ``$($envMeta.dotnetSdk)`` (``net8.0``) |")
[void]$md.AppendLine("| LogRAM Version | ``$($envMeta.logRamVersion)`` |")
if ($rgVersion) {
    [void]$md.AppendLine("| Baseline CLI | ``$rgVersion`` |")
}
[void]$md.AppendLine('| Cache State | Warm OS page cache (deterministic synthetic structured UTF-8 logs, ~128 B/line) |')
[void]$md.AppendLine()

[void]$md.AppendLine('## 1. LogRAM In-Memory Engine (Load, Search, 100x Repeated Queries & Memory)')
[void]$md.AppendLine()
[void]$md.AppendLine('| File Size | Lines | Initial Load | Single Plain (`SendOrder`) | Single CI (`error`) | 100x Repeated Total | 100x Median / Query | Throughput (100x Mean) | Regex (`ERROR.*orderId=\d+`) | Working Set RSS / Peak |')
[void]$md.AppendLine('| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |')
foreach ($r in $results) {
    $l = $r.logram
    [void]$md.AppendLine("| **$($r.label)** | $([long]$l.lineCount | ForEach-Object { $_.ToString('N0') }) | $($l.loadMs) ms | $($l.singlePlainMs) ms | $($l.singleCiMs) ms | **$($l.repeatTotalMs) ms** | **$($l.repeatMedianMs) ms** | **$($l.repeatThroughputGBps) GB/s** | $($l.regexMs) ms | $($l.workingSetMiB) / $($l.peakWorkingSetMiB) MiB |")
}
[void]$md.AppendLine()

if ($rgVersion) {
    [void]$md.AppendLine("## 2. Repeated Interactive Query Workload: LogRAM vs ``$rgVersion``")
    [void]$md.AppendLine()
    [void]$md.AppendLine("Exact match counts verified identical between LogRAM and ``$rgVersion`` on every workload (plain, case-insensitive, and regex). Because LogRAM pays a one-time load cost into RAM, ``ripgrep`` wins single one-shot queries while LogRAM's advantage compounds dramatically across repeated searches on the same file:")
    [void]$md.AppendLine()
    [void]$md.AppendLine('| File Size | Tool | Single Plain | Single CI | Regex | Per-Query Median (Repeated) | 100-Query Total (Incl. 1x Load for LogRAM) |')
    [void]$md.AppendLine('| --- | --- | ---: | ---: | ---: | ---: | ---: |')
    foreach ($r in $results) {
        $l = $r.logram
        $g = $r.ripgrep
        $logramWithLoad = [math]::Round($l.loadMs + $l.repeatTotalMs, 1)
        $speedup = if ($logramWithLoad -gt 0) { [math]::Round($g.Projected100Ms / $logramWithLoad, 1) } else { 0 }
        [void]$md.AppendLine("| **$($r.label)** | **LogRAM (in-memory)** | $($l.singlePlainMs) ms | $($l.singleCiMs) ms | $($l.regexMs) ms | **$($l.repeatMedianMs) ms** | **$logramWithLoad ms** (~${speedup}x faster incl. load) |")
        [void]$md.AppendLine("| $($r.label) | $rgVersion | $($g.SinglePlainMs) ms | $($g.SingleCiMs) ms | $($g.RegexMs) ms | $($g.MedianMs) ms | ~$($g.Projected100Ms) ms (extrapolated from $($g.MeasuredRuns) runs) |")
    }
    [void]$md.AppendLine()
}

[void]$md.AppendLine('## 3. MCP Server (`LogRAM-mcp` over stdio JSON-RPC)')
[void]$md.AppendLine()
[void]$md.AppendLine('Measured end-to-end across real stdio JSON-RPC 2.0 `tools/call` round-trips (`search_log` returning top 20 matches + total count, and `read_log` returning 50 lines):')
[void]$md.AppendLine()
[void]$md.AppendLine('| File Size | First `search_log` (Cold Load, `cacheHit: false`) | Cached `search_log` Median (`cacheHit: true`) | Cached `read_log` Median (50 lines) | Matches |')
[void]$md.AppendLine('| --- | ---: | ---: | ---: | ---: |')
foreach ($r in $results) {
    $m = $r.mcp
    [void]$md.AppendLine("| **$($r.label)** | $($m.ColdSearchMs) ms | **$($m.WarmSearchMedianMs) ms** | **$($m.ReadLinesMedianMs) ms** | $([long]$m.MatchCount | ForEach-Object { $_.ToString('N0') }) |")
}
[void]$md.AppendLine()
[void]$md.AppendLine('## Reproduce on Your Machine')
[void]$md.AppendLine()
[void]$md.AppendLine('```powershell')
[void]$md.AppendLine('.\benchmarks\run-benchmark.ps1 -Sizes 100MB,1GB,5GB')
[void]$md.AppendLine('# Or include 10 GB (requires ~16+ GiB free RAM) and keep logs to test GUI viewers such as klogg / LogExpert / Notepad++:')
[void]$md.AppendLine('.\benchmarks\run-benchmark.ps1 -Sizes 100MB,1GB,5GB,10GB -KeepFiles')
[void]$md.AppendLine('```')

$md.ToString() | Set-Content -LiteralPath $OutputMarkdown -Encoding UTF8
Write-Host "`nBenchmark complete!" -ForegroundColor Green
Write-Host "  Markdown: $OutputMarkdown"
Write-Host "  JSON:     $OutputJson"
