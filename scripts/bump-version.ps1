<#
.SYNOPSIS
    统一维护产品版本号：单一来源为仓库根目录 Directory.Build.props。

.DESCRIPTION
    版本号只在 Directory.Build.props 的 <Version> 中维护一次，其余位置全部在构建时派生：
      - .NET 程序集（GUI / CLI / MCP / Core / NPP Viewer / SshWorker）：MSBuild 自动导入该文件；
      - SSH Python 工作进程：LogRAM.Core 构建时将模板中的 __LOGRAM_VERSION__ 替换为该版本后嵌入；
      - Notepad++ 插件 DLL：CMake 配置时读取该版本生成 Version.rc（模板 Version.rc.in），
        About 对话框的版本也由同一变量编译期注入；
      - MCP .mcp/server.json：官方 Registry 清单需要字面量，由本脚本在升版时同步写入
        （构建时 LogRAM-mcp 会校验两者一致，不一致直接报错）。

    本脚本只做两件事：写入 Directory.Build.props、同步 server.json，然后自检无漂移。
    不负责发布/安装（见个人脚本 scripts/update-local.ps1）、不改官网/README/打包清单中的
    “已发布版本”指针（那些指向 GitHub Release 资产，仅在正式发布时更新）。

.PARAMETER Version
    目标版本号，如 1.6.3。省略时在当前版本上递增 Patch（配合 -Minor 递增次版本并将 Patch 归零）。

.PARAMETER Minor
    递增次版本号并将修订号归零（如 1.6.2 -> 1.7.0）。不能与 -Version 同时使用。

.PARAMETER CheckOnly
    只校验各处版本是否一致（有漂移则报错退出），不修改任何文件。

.EXAMPLE
    .\scripts\bump-version.ps1 -Version 1.7.0

.EXAMPLE
    .\scripts\bump-version.ps1 -Minor

.EXAMPLE
    .\scripts\bump-version.ps1 -CheckOnly
#>
[CmdletBinding()]
param(
    [string]$Version,
    [switch]$Minor,
    [switch]$CheckOnly
)

$ErrorActionPreference = 'Stop'

$RepoRoot = Split-Path -Parent $PSScriptRoot
$PropsPath = Join-Path $RepoRoot 'Directory.Build.props'
$ServerJsonPath = Join-Path $RepoRoot 'LogRAM-mcp\.mcp\server.json'
$SshAgentPath = Join-Path $RepoRoot 'LogRAM\Remote\ssh_agent.py'
$VersionRcTemplatePath = Join-Path $RepoRoot 'LogRAM.Npp\Version.rc.in'
$LegacyVersionRcPath = Join-Path $RepoRoot 'LogRAM.Npp\Version.rc'
$McpServerPath = Join-Path $RepoRoot 'LogRAM-mcp\McpServer.cs'
if (-not (Test-Path -LiteralPath $PropsPath)) { throw "未找到版本唯一来源文件：$PropsPath" }

function Read-TextFile([string]$Path) {
    $hasBom = $false
    $bytes = [System.IO.File]::ReadAllBytes($Path)
    if ($bytes.Length -ge 3 -and $bytes[0] -eq 0xEF -and $bytes[1] -eq 0xBB -and $bytes[2] -eq 0xBF) { $hasBom = $true }
    return @{ Text = [System.IO.File]::ReadAllText($Path); HasBom = $hasBom }
}

function Write-TextFile([string]$Path, [string]$Text, [bool]$HasBom) {
    [System.IO.File]::WriteAllText($Path, $Text, [System.Text.UTF8Encoding]::new($HasBom))
}

function Get-PropsVersion {
    $text = [System.IO.File]::ReadAllText($PropsPath)
    $match = [regex]::Match($text, '<Version>([\d]+\.[\d]+\.[\d]+)</Version>')
    if (-not $match.Success) { throw "未在 $PropsPath 中找到 <Version>。" }
    return $match.Groups[1].Value
}

function Get-ServerJsonVersions {
    $json = [System.IO.File]::ReadAllText($ServerJsonPath) | ConvertFrom-Json
    $versions = @($json.version, $json.packages[0].version)
    return ($versions | Select-Object -Unique)
}

function Test-VersionConsistency([string]$ExpectedVersion) {
    $problems = [System.Collections.Generic.List[string]]::new()
    # 1) 各 .csproj 不得再写 <Version>（统一从 Directory.Build.props 导入）
    $csprojs = Get-ChildItem -LiteralPath $RepoRoot -Recurse -Filter '*.csproj' |
        Where-Object { $_.FullName -notmatch '\\(bin|obj|artifacts|\.vs)\\' }
    foreach ($csproj in $csprojs) {
        if ([System.IO.File]::ReadAllText($csproj.FullName) -match '<Version>') {
            $problems.Add("csproj 中存在独立 <Version>（应删除，改从 Directory.Build.props 导入）：$($csproj.FullName.Substring($RepoRoot.Length))")
        }
    }
    # 2) MCP server.json 两个版本字段必须等于唯一版本源
    foreach ($v in (Get-ServerJsonVersions)) {
        if ($v -ne $ExpectedVersion) { $problems.Add("LogRAM-mcp\.mcp\server.json 版本 $v 与 Directory.Build.props 的 $ExpectedVersion 不一致。") }
    }
    # 3) SSH Python 模板不得写死版本号
    $agentText = [System.IO.File]::ReadAllText($SshAgentPath)
    if (-not $agentText.Contains('__LOGRAM_VERSION__')) { $problems.Add('LogRAM\Remote\ssh_agent.py 缺少 __LOGRAM_VERSION__ 占位符。') }
    if ($agentText -match 'WORKER_VERSION\s*=\s*"\d') { $problems.Add('LogRAM\Remote\ssh_agent.py 中 WORKER_VERSION 写死了版本号。') }
    # 4) MCP 版本回退值不得写死版本号（程序集版本始终存在，回退仅为 unknown）
    if ([System.IO.File]::ReadAllText($McpServerPath) -match '\?\?\s*"\d+\.\d+\.\d+"') {
        $problems.Add('LogRAM-mcp\McpServer.cs 的版本回退值写死了版本号，应为 "unknown"。')
    }
    # 5) NPP 版本资源走模板生成，模板外不得再放字面量 Version.rc
    if (-not (Test-Path -LiteralPath $VersionRcTemplatePath)) { $problems.Add('缺少 LogRAM.Npp\Version.rc.in 模板。') }
    elseif (-not ([System.IO.File]::ReadAllText($VersionRcTemplatePath).Contains('@LOGRAM_VERSION@'))) { $problems.Add('LogRAM.Npp\Version.rc.in 未使用 @LOGRAM_VERSION@ 占位符。') }
    if (Test-Path -LiteralPath $LegacyVersionRcPath) { $problems.Add('LogRAM.Npp\Version.rc 仍存在，应改为构建时由 Version.rc.in 生成并删除该文件。') }
    return $problems
}

$currentVersion = Get-PropsVersion

if ($CheckOnly) {
    $problems = Test-VersionConsistency $currentVersion
    if ($problems.Count -gt 0) {
        foreach ($p in $problems) { Write-Host "漂移：$p" }
        throw "版本一致性校验失败（共 $($problems.Count) 处），请运行 .\scripts\bump-version.ps1 同步或手工修正后复验。"
    }
    Write-Host "OK：版本 $currentVersion 在仓库中一致（唯一来源 Directory.Build.props）。"
    return
}

if ($Version -and $Minor) { throw '-Version 与 -Minor 不能同时使用。' }
if ($Version) {
    $targetVersion = $Version
} else {
    $p = $currentVersion.Split('.')
    $targetVersion = if ($Minor) { "$($p[0]).$([int]$p[1] + 1).0" } else { "$($p[0]).$($p[1]).$([int]$p[2] + 1)" }
}
if ($targetVersion -notmatch '^\d+\.\d+\.\d+$') { throw "版本号格式不正确：$targetVersion（应为 主.次.修订，如 1.6.3）。" }

Write-Host "当前版本：$currentVersion -> 目标版本：$targetVersion"

# 1) 唯一版本源
if ($targetVersion -ne $currentVersion) {
    $read = Read-TextFile $PropsPath
    $newText = $read.Text.Replace("<Version>$currentVersion</Version>", "<Version>$targetVersion</Version>")
    if ($newText -eq $read.Text) { throw "未能在 Directory.Build.props 中定位当前版本号 $currentVersion。" }
    Write-TextFile $PropsPath $newText $read.HasBom
    Write-Host '  更新 Directory.Build.props（唯一版本源）'
} else {
    Write-Host '  版本号不变，仅同步派生文件。'
}

# 2) MCP server.json（字面量派生文件）：所有 "version" 字段指向目标版本
$read = Read-TextFile $ServerJsonPath
$updatedJson = [regex]::Replace($read.Text, '("version"\s*:\s*")[^"]+(")', "`${1}$targetVersion`${2}")
if ($updatedJson -ne $read.Text) {
    Write-TextFile $ServerJsonPath $updatedJson $read.HasBom
    Write-Host '  更新 LogRAM-mcp\.mcp\server.json'
}

# 3) 自检无漂移
$problems = Test-VersionConsistency $targetVersion
if ($problems.Count -gt 0) {
    foreach ($p in $problems) { Write-Host "漂移：$p" }
    throw "同步后仍存在版本漂移（共 $($problems.Count) 处），请手工修正后运行 -CheckOnly 复验。"
}

Write-Host "完成：版本 $targetVersion 已写入 Directory.Build.props 并同步派生文件，请构建验证后按变更内容提交。"
Write-Host '提示：官网/打包清单/README 中的“已发布版本”指针不在本脚本范围，正式发布到 GitHub Release 时再更新（官网 Pages 工作流会自动跟随最新 Release）。'
