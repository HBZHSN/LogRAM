"""Simplified Chinese landing pages for the LogRAM static site."""

from __future__ import annotations

from pages_en import faq_jsonld, software_jsonld


def build_zh_pages(ctx: dict) -> list[dict]:
    href = ctx["href"]
    asset = ctx["asset"]
    v = ctx["version"]
    bench_html = ctx["bench_html_zh"]

    home_faq = [
        (
            "如何在 Windows 上打开 10 GB 超大日志文件？",
            "下载 64 位便携版 LogRAM-win-x64.exe 或安装 x64 Notepad++ 插件，确认本机空闲物理内存约达到文件大小的 1.15–1.3 倍（10 GB 日志建议 16 GB+ 空闲内存）。一次建立行索引后，后续纯文本与正则搜索均在内存中多核 SIMD 并行完成。",
        ),
        (
            "Notepad++ 能直接打开数 GB 的日志文件吗？",
            "原生 Notepad++ 会把整份文件载入 Scintilla 编辑缓冲区，遇到数 GB 日志容易卡死。安装已收录至官方 Plugins Admin 的 LogRAM 插件后，打开 .log 文件会自动分流到 LogRAM x64 后台进程，NPP 编辑器自身仅占极小只读占位。",
        ),
        (
            "AI Agent 如何高效分析数 GB 日志而不撑爆上下文？",
            "通过 LogRAM.Mcp（跨平台 NuGet .NET Tool 或 LogRAM-mcp.exe）接入 Claude、Codex、Cursor 或 VS Code。首次 search_log 将日志加载进内存缓存，后续查询仅需 27 ms（1 GB）至 86 ms（5 GB），并用 read_log 按行精读局部上下文。",
        ),
        (
            "LogRAM 需要多少内存？",
            "本地模式会完整驻留日志字节并建立每行 8 字节的行偏移索引（约文件体积的 1.15–1.3 倍；5 GB / 4,310 万行实测工作集约 5.56 GiB）。SSH 远程日志则将索引留在远端 Linux 主机并受 Linux/cgroup 内存预算约束。",
        ),
    ]

    return [
        # 1. Home
        {
            "lang": "zh",
            "route": "/zh/",
            "title": "LogRAM — Windows 大文件日志查看与搜索工具",
            "description": "免费开源的 Windows 数 GB 日志查看器：全内存 SIMD 检索达 35+ GB/s，支持实时跟随、SSH 远程 Linux 日志、Notepad++ 官方插件、CLI 与 AI Agent MCP 服务。",
            "jsonld": [software_jsonld(ctx), faq_jsonld(home_faq)],
            "body": f"""
<section class="hero">
  <span class="eyebrow">v{v} · MIT 免费开源 · 已收录 Notepad++ 官方 Plugins Admin</span>
  <h1>Windows 高性能大文件日志查看与分析工具</h1>
  <p class="lead"><strong>LogRAM</strong> 将数 GB 本地日志载入内存，通过字节级 SIMD 指令与多核并行实现毫秒级反复检索——同时提供 <strong>Notepad++ 官方插件</strong>、<strong>免安装独立 GUI</strong>、<strong>CLI 命令行</strong> 与 <strong>面向 AI Agent 的 MCP 服务</strong>。</p>
  <div class="cta-row">
    <a class="btn btn-primary" href="{href('/zh/download/')}">下载 v{v}（免安装）</a>
    <a class="btn btn-secondary" href="{href('/zh/notepad-plus-plus/')}">安装 Notepad++ 插件</a>
    <a class="btn btn-secondary" href="{href('/zh/benchmarks/')}">查看 5 GB 性能实测</a>
    <a class="btn btn-secondary" href="https://github.com/HBZHSN/LogRAM">GitHub 源码仓库</a>
  </div>
  <div class="stats-grid">
    <div class="stat-card"><div class="stat-value">36.4 GB/s</div><div class="stat-label">1 GB 日志 100 次连续检索吞吐（中位数 36.5 ms）</div></div>
    <div class="stat-card"><div class="stat-value">快 13.3 倍</div><div class="stat-label">5 GB / 4,310 万行 100 次查询总耗时对比 ripgrep（含加载）</div></div>
    <div class="stat-card"><div class="stat-value">85.7 ms</div><div class="stat-label">5 GB 日志 MCP 缓存态 search_log（read_log 仅 0.15 ms）</div></div>
    <div class="stat-card"><div class="stat-value">77.5 MiB</div><div class="stat-label">查看 3.06 GB 真实日志时 Notepad++ 宿主内存占用</div></div>
  </div>
</section>

<section>
  <h2>四种使用入口，共用同一高速引擎</h2>
  <div class="card-grid">
    <div class="card"><h3>Notepad++ 大文件插件</h3><p>已通过 PR #1220 与 PR #1301 合并入官方 Plugins Admin 列表。打开 <code>.log</code> 自动接管，不再卡死 Notepad++。</p><a href="{href('/zh/notepad-plus-plus/')}">安装与原理 →</a></div>
    <div class="card"><h3>独立 Windows GUI</h3><p>单文件免安装 WPF 桌面端，支持多标签、结果行号固定时间线、结果区内 Ctrl+F 二次查找、UTF-8/GBK 与实时跟随。</p><a href="{href('/zh/large-log-viewer/')}">了解大文件特性 →</a></div>
    <div class="card"><h3>SSH 远程 Linux 日志</h3><p>复用 <code>~/.ssh/config</code> 将内置只读 Python 3.7+ 工作进程送入远端内存，无需下载整份数 GB 日志即可浏览与检索。</p><a href="{href('/zh/ssh-log-viewer/')}">查看 SSH 内存保护 →</a></div>
    <div class="card"><h3>AI Agent MCP 服务</h3><p>只读 stdio MCP 服务（<code>LogRAM.Mcp</code>），一次加载内存复用，让 Claude、Codex、Cursor 毫秒级检索数 GB 日志。</p><a href="{href('/zh/mcp/')}">接入 AI 客户端 →</a></div>
  </div>
  <div class="shot-grid">
    <figure><img src="{asset('images/gui-light.png')}" alt="LogRAM 独立 GUI 浅色主题" /><figcaption>独立 GUI（浅色主题）：虚拟化原文上下文与搜索结果。</figcaption></figure>
    <figure><img src="{asset('images/gui-dark.png')}" alt="LogRAM 独立 GUI 深色主题" /><figcaption>独立 GUI（深色主题）：固定关键行时间线与即时过滤。</figcaption></figure>
  </div>
</section>

<section>
  <h2>与主流日志工具对比</h2>
  <p>LogRAM 明确采用「用内存换取反复检索速度」的工程取舍，以下页面客观对比了适用边界：</p>
  <div class="cta-row">
    <a class="btn btn-secondary" href="{href('/zh/compare/klogg/')}">LogRAM vs klogg / glogg</a>
    <a class="btn btn-secondary" href="{href('/zh/compare/logexpert/')}">LogRAM vs LogExpert</a>
    <a class="btn btn-secondary" href="{href('/zh/compare/notepad-plus-plus/')}">LogRAM vs 原生 Notepad++</a>
  </div>
</section>

<section>
  <h2>常见问题（FAQ）</h2>
  <div class="faq-list">
    {''.join(f'<details open><summary>{q}</summary><p>{a}</p></details>' for q, a in home_faq)}
  </div>
</section>
""",
        },
        # 2. Large Log Viewer
        {
            "lang": "zh",
            "route": "/zh/large-log-viewer/",
            "title": "Windows 超大日志文件查看器（数 GB）— LogRAM",
            "description": "在 Windows 上无卡顿打开与搜索数 GB 日志文件：全内存 SIMD 多核搜索、行号固定时间线、结果内 Ctrl+F 二次查找、UTF-8/GBK 与实时跟随。",
            "jsonld": [software_jsonld(ctx)],
            "body": f"""
<section class="hero">
  <span class="eyebrow">Windows 数 GB 日志查看器</span>
  <h1>在 Windows 上无卡顿打开与反复搜索数 GB 日志</h1>
  <p class="lead">普通文本编辑器会把大文件全部解码进富文本编辑缓冲，导致界面假死甚至崩溃。<strong>LogRAM</strong> 按分块字节常驻内存并建立每行 8 字节偏移索引，界面只渲染当前可见行。</p>
  <div class="cta-row">
    <a class="btn btn-primary" href="{href('/zh/download/')}">下载 LogRAM-win-x64.exe</a>
    <a class="btn btn-secondary" href="{href('/zh/benchmarks/')}">查看 100 MB / 1 GB / 5 GB 实测</a>
  </div>
</section>

<section>
  <h2>面向真实线上故障排查的交互能力</h2>
  <div class="card-grid">
    <div class="card"><h3>全内存 SIMD + 多核并行搜索</h3><p>1 GB 文件加载仅 0.65 秒（5 GB 约 2.97 秒），加载完成后反复搜索吞吐可达 35+ GB/s。</p></div>
    <div class="card"><h3>搜索结果行号固定（右侧事件时间线）</h3><p>点击结果行号即可将关键日志固定至右侧栏，自动按原始行号升序排列并在多次跨关键词搜索中持久保留。</p></div>
    <div class="card"><h3>结果区内 Ctrl+F 二次查找</h3><p>焦点位于结果区时按 <code>Ctrl+F</code> 弹出 VS Code 风格浮动查找条，支持「全部」结果在右侧双标签页自由切换。</p></div>
    <div class="card"><h3>包含/排除组合与实时追加</h3><p>支持可视化高级搜索或 <code>in(error,warning);notin(retry)</code> 语法，并支持 Live Tail 实时跟随增量日志。</p></div>
  </div>
</section>

<section>
  <h2>内存需求说明</h2>
  <div class="callout">独立 GUI 打开本地文件前会自动检查物理可用内存。本地模式占用约 <strong>文件体积的 1.15–1.3 倍</strong>（原文 + 每行 8 字节索引）；5 GB（4,310 万行）实测工作集约 5.56 GiB，数 GB 日志请务必使用 64 位版本。</div>
</section>
""",
        },
        # 3. Notepad++ Plugin
        {
            "lang": "zh",
            "route": "/zh/notepad-plus-plus/",
            "title": "Notepad++ 大文件日志插件（官方收录）— LogRAM",
            "description": f"在 Notepad++ 中无卡顿打开数 GB .log 文件。已收录至官方 Plugins Admin（{v}），支持 SIMD 检索、SSH 远程日志、行号固定与实时跟随。",
            "jsonld": [
                software_jsonld(ctx),
                faq_jsonld([
                    ("如何在 Notepad++ 中安装 LogRAM 插件？", "在 Notepad++ 8.9.8.1 及以上版本中，打开 插件 -> 插件管理（Plugins Admin），搜索 LogRAM 勾选安装即可；也可从 GitHub Releases 下载含 .NET 8 运行时的 x64/x86 手动包。"),
                    ("插件会修改我的原始 .log 文件吗？", "不会。LogRAM 全程只读，NPP 宿主仅持有简短只读占位，源日志受写保护不会被误覆盖。"),
                ]),
            ],
            "body": f"""
<section class="hero">
  <span class="eyebrow">Notepad++ 官方插件列表已收录 · PR #1220 &amp; PR #1301 已合并</span>
  <h1>在 Notepad++ 中无卡顿打开数 GB 日志文件</h1>
  <p class="lead"><strong>LogRAM Notepad++ 插件</strong>在宿主加载阶段自动分流 <code>.log</code> / <code>.LOG</code> 正文：继续使用 NPP 的标签、最近文件、编码菜单与深浅主题，把数 GB 索引与检索交给独立后台进程。</p>
  <div class="cta-row">
    <a class="btn btn-primary" href="https://github.com/HBZHSN/LogRAM/releases/tag/npp-{v}">下载插件 v{v}（x64 / x86）</a>
    <a class="btn btn-secondary" href="{href('/zh/compare/notepad-plus-plus/')}">对比原生 Notepad++</a>
  </div>
</section>

<section>
  <h2>推荐安装方式：官方 Plugins Admin</h2>
  <ol>
    <li>确认使用 <strong>Notepad++ 8.9.8.1 或更高版本</strong>（数 GB 日志推荐使用 x64）。</li>
    <li>点击顶部菜单 <strong>插件（Plugins）→ 插件管理（Plugins Admin...）</strong>。</li>
    <li>搜索 <strong><code>LogRAM</code></strong>，勾选并点击 <strong>安装（Install）</strong>。</li>
    <li>之后像往常一样打开任意 <code>.log</code> / <code>.LOG</code> 文件，工作区会自动切换为 LogRAM 上下双栏视图。</li>
  </ol>
  <p>官方列表仓库 <a href="https://github.com/notepad-plus-plus/nppPluginList/pull/1220">PR #1220</a>（初始收录）与 <a href="https://github.com/notepad-plus-plus/nppPluginList/pull/1301">PR #1301</a>（同步 {v}）均已合并。若当前本机 NPP 自带的插件列表尚未同步 {v}，可直接从 <a href="https://github.com/HBZHSN/LogRAM/releases/tag/npp-{v}">Releases</a> 下载免装 .NET 的自包含手动包。</p>
  <div class="shot-grid">
    <figure><img src="{asset('images/npp-light.png')}" alt="LogRAM Notepad++ 插件浅色中文界面" /><figcaption>Notepad++ 插件（浅色中文界面）：上下双栏与五组工具栏。</figcaption></figure>
    <figure><img src="{asset('images/npp-dark.png')}" alt="LogRAM Notepad++ 插件深色界面" /><figcaption>Notepad++ 插件（深色界面）：自动跟随 NPP 主题与语言。</figcaption></figure>
  </div>
</section>

<section>
  <h2>插件核心特性</h2>
  <ul>
    <li><strong>宿主极低内存</strong>：3.06 GB 真实日志实测中，NPP 编辑器缓冲仅 105 字节（工作集 77.5 MiB），LogRAM 后台 45–72 ms 完成全文件检索。</li>
    <li><strong>随时切回原编辑区</strong>：按 <code>Ctrl+Alt+L</code> 在 LogRAM 与普通 NPP 编辑器间切换（可在 Shortcut Mapper 自定义）。</li>
    <li><strong>{v} 全能力同步</strong>：高级搜索弹窗（<code>高级/Adv</code>）、结果行号固定、结果区 <code>Ctrl+F</code> 二次查找、UTF-8/GB2312 菜单联动、实时追加、导出与 <strong>SSH 远程 Linux 日志</strong>。</li>
  </ul>
</section>
""",
        },
        # 4. SSH Remote Log Viewer
        {
            "lang": "zh",
            "route": "/zh/ssh-log-viewer/",
            "title": "SSH 远程 Linux 日志查看器（免下载）— LogRAM",
            "description": "在 Windows GUI 与 Notepad++ 中通过 SSH 直接浏览、搜索与追踪 Linux 远程大日志，免 SFTP 下载与远端部署，带 Linux/cgroup 内存保护。",
            "jsonld": [software_jsonld(ctx)],
            "body": f"""
<section class="hero">
  <span class="eyebrow">零部署远端工作进程 · GUI 与 Notepad++ 均支持</span>
  <h1>通过 SSH 直接查看与搜索 Linux 远程大日志——无需下载到本地</h1>
  <p class="lead">排查线上 Linux 服务器数 GB 日志时，无需再用 SCP/SFTP 漫长拉取。<strong>LogRAM</strong> 通过本机 OpenSSH 将内置只读 Python 3.7+ 工作进程送入远端内存，索引与搜索全部在远端就地完成。</p>
  <div class="cta-row">
    <a class="btn btn-primary" href="{href('/zh/download/')}">下载 LogRAM v{v}</a>
    <a class="btn btn-secondary" href="https://github.com/HBZHSN/LogRAM/blob/master/docs/ADR/001-ssh-remote-worker.md">阅读 SSH 架构决策 ADR</a>
  </div>
</section>

<section>
  <h2>工作流程</h2>
  <ol>
    <li>自动读取 <code>%USERPROFILE%\\.ssh\\config</code>（含 <code>Include</code> 中的明确别名），调用系统 <code>ssh.exe</code> 沿用端口、用户、<code>IdentityFile</code>、<code>ProxyJump</code> 与 <code>ProxyCommand</code>。</li>
    <li>经 SSH 在远端内存启动只读 Python 3.7+ 工作进程，无需安装服务端、.NET 或开放额外端口。</li>
    <li>支持路径框实时前缀筛选（输入 <code>/var/log/a</code> 停顿 250 ms 自动列出匹配项），也支持直接输入完整路径与 <code>~</code>。</li>
    <li>翻页、普通/正则/高级搜索与实时追加都在远端执行，网络仅传输当前视口与受限命中行。</li>
  </ol>
</section>

<section>
  <h2>生产环境内存与流量保护机制</h2>
  <div class="table-wrap"><table>
    <thead><tr><th>保护项</th><th>具体机制</th></tr></thead>
    <tbody>
      <tr><td>远端内存预算</td><td>打开前固定缓冲预检行数与最长行，同时受 Linux 可用内存与 cgroup v1/v2 剩余额度约束，强制预留 <strong>20% 或 64 MiB（取较大值）</strong>；不足时拒绝分配并保留原有有效索引。</td></tr>
      <tr><td>搜索结果分页</td><td>显示完整命中数，向下滚动自动加载下一批，每批最多约 <strong>10 MiB</strong>；结果区 <code>Ctrl+F</code> 二次搜索点击「全部」会自动回传全部剩余结果后再筛选。单行超过 <strong>16 KiB</strong> 时标记截断。</td></tr>
      <tr><td>远端实时内存状态</td><td>状态栏空闲每 2 秒刷新远端可用内存与工作进程物理 RSS；断线明确显示不可用而非误报为 0。</td></tr>
      <tr><td>标签生命周期管理</td><td>关闭远程标签即自动结束对应 SSH 会话并释放全部远端内存。</td></tr>
    </tbody>
  </table></div>
</section>
""",
        },
        # 5. MCP Server
        {
            "lang": "zh",
            "route": "/zh/mcp/",
            "title": "大文件日志 MCP Server（LogRAM.Mcp）",
            "description": "只读跨平台内存 SIMD 日志 MCP 服务，支持 Claude、Codex、Cursor 与 VS Code。1 GB 缓存检索 27 ms，5 GB 仅 86 ms，read_log 低至 0.15 ms。",
            "jsonld": [
                software_jsonld(ctx),
                faq_jsonld([
                    ("为什么 AI Agent 需要 LogRAM.Mcp 而不是直接读文件或反复 grep？", "数 GB 日志会直接撑爆模型上下文，反复调用 grep 又会多次扫盘。LogRAM.Mcp 首次加载后将日志常驻内存并提供受控的 search_log（OR/AND/NOT、正则、上下文）与 read_log，5 GB 缓存查询仅需约 86 ms，读取 50 行仅 0.15 ms。"),
                    ("LogRAM.Mcp 是否支持 macOS 和 Linux？", "支持。LogRAM.Core 与 LogRAM.Mcp 已原生面向跨平台 net8.0，打包为标准 .NET Tool（LogRAM.Mcp），在 Windows/macOS/Linux 均可通过 dnx 或 dotnet tool install 运行；同时继续提供 Windows 免依赖单文件 LogRAM-mcp.exe。"),
                ]),
            ],
            "body": f"""
<section class="hero">
  <span class="eyebrow">Model Context Protocol · 跨平台 .NET Tool 与 Windows 单文件</span>
  <h1>面向 AI Coding Agent 的数 GB 日志 MCP 服务</h1>
  <p class="lead"><strong>LogRAM.Mcp</strong> 为 Claude Code、Claude Desktop、Codex、Cursor、Windsurf、VS Code 提供毫秒级大日志检索与按行精读能力——避免上下文爆炸，告别重复扫盘。</p>
  <div class="stats-grid">
    <div class="stat-card"><div class="stat-value">27.0 ms</div><div class="stat-label">1 GB 缓存态 <code>search_log</code>（stdio JSON-RPC）</div></div>
    <div class="stat-card"><div class="stat-value">85.7 ms</div><div class="stat-label">5 GB（4,310 万行）缓存态 <code>search_log</code></div></div>
    <div class="stat-card"><div class="stat-value">0.15 ms</div><div class="stat-label">5 GB 缓存态 <code>read_log</code>（50 行精读）</div></div>
    <div class="stat-card"><div class="stat-value">全程只读</div><div class="stat-label">全部 4 个工具声明 <code>readOnlyHint: true</code></div></div>
  </div>
</section>

<section>
  <h2>内置 MCP 工具</h2>
  <div class="table-wrap"><table>
    <thead><tr><th>工具名</th><th>功能说明</th></tr></thead>
    <tbody>
      <tr><td><code>search_log</code></td><td>支持纯文本、正则、<code>include_any</code>（OR）、<code>include_all</code>（AND）、<code>exclude</code>（NOT）、行号范围、上下文、<code>max_results</code> 与增量 <code>refresh</code>。</td></tr>
      <tr><td><code>read_log</code></td><td>直接从内存缓存按行号读取 1–2,000 行精准上下文。</td></tr>
      <tr><td><code>list_open_logs</code></td><td>查看当前缓存的日志路径、总行数与内存占用。</td></tr>
      <tr><td><code>close_log</code></td><td>释放指定或全部缓存日志，绝不修改磁盘源文件。</td></tr>
    </tbody>
  </table></div>
</section>

<section>
  <h2>快速接入配置</h2>
  <h3>方式一：Windows 免依赖单文件（开箱即用）</h3>
  <p>下载 <a href="https://github.com/HBZHSN/LogRAM/releases/download/{v}/LogRAM-mcp.exe">LogRAM-mcp.exe</a> 并加入 MCP 客户端配置：</p>
  <pre><code>{{
  "mcpServers": {{
    "logram": {{
      "command": "C:\\\\path\\\\to\\\\LogRAM-mcp.exe"
    }}
  }}
}}</code></pre>
  <h3>方式二：跨平台 NuGet .NET Tool（<code>LogRAM.Mcp</code>）</h3>
  <pre><code>{{
  "mcpServers": {{
    "logram": {{
      "command": "dnx",
      "args": ["LogRAM.Mcp@{v}", "--yes"]
    }}
  }}
}}</code></pre>
  <p>或全局安装：<code>dotnet tool install -g LogRAM.Mcp</code> 并将 <code>command</code> 设为 <code>logram-mcp</code>。官方 Registry 清单见 <a href="https://github.com/HBZHSN/LogRAM/blob/master/LogRAM-mcp/.mcp/server.json"><code>LogRAM-mcp/.mcp/server.json</code></a>。</p>
</section>
""",
        },
        # 6. Benchmarks
        {
            "lang": "zh",
            "route": "/zh/benchmarks/",
            "title": "LogRAM 性能基准测试（1 GB / 5 GB 对比）",
            "description": "公开可复现的 LogRAM 性能测试报告：覆盖 100 MB、1 GB、5 GB 加载、100 次 SIMD 连续检索、内存占用、MCP 缓存延迟及 ripgrep 15.2.0 对照。",
            "jsonld": [software_jsonld(ctx)],
            "body": f"""
<section class="hero">
  <span class="eyebrow">公开可复现 · 附完整脚本与原始 JSON</span>
  <h1>LogRAM 性能基准测试</h1>
  <p class="lead">透明展示 <strong>LogRAM</strong> 内存 SIMD 引擎、<strong>LogRAM-mcp</strong> 服务端与 <strong>ripgrep</strong> 在 100 MB、1 GB、5 GB 样本上的实测表现，并如实披露内存占用与正则取舍。</p>
</section>

<section>
  <h2>自动化基准套件实测（100 MB / 1 GB / 5 GB）</h2>
  {bench_html}
</section>

<section>
  <h2>AI Agent 配对实测：LogRAM MCP vs shell 搜索（Darwin 180B，10 轮）</h2>
  <p>2026-12-11 在同一真实日志（约 1.4 GB / 9,779,455 行）上用同一模型（Darwin 180B 最高 thinking）跑了 10 轮配对测试：每轮两个子代理回答同一套 4 题多搜索考题，一组只能用 LogRAM MCP，另一组禁用 LogRAM、只能用 shell（rg）+ 小范围读行。所有数字由会话记录复算（不取总墙钟——本地模型速度不稳定），费用按输入 ¥0.80/M、输出与推理 ¥2.70/M、缓存 ¥0.10/M 模型化计算（本地接口未上报缓存 tokens）。</p>
  <div class="table-wrap"><table>
    <thead><tr><th>指标（10 轮）</th><th>LogRAM MCP</th><th>shell 基线</th></tr></thead>
    <tbody>
      <tr><td>工具时长（每轮中位数；MCP 在 10/10 轮更快，配对中位比值 12.7×）</td><td><strong>5.02 秒</strong></td><td>58.01 秒</td></tr>
      <tr><td>工具时长总量</td><td>53.2 秒</td><td>817.5 秒</td></tr>
      <tr><td>累计新鲜 tokens（输入+输出+推理）</td><td>4,330,273</td><td>5,647,079（−23%）</td></tr>
      <tr><td>累计模型化费用</td><td>¥3.76</td><td>¥4.98（−24%）</td></tr>
      <tr><td>总步数</td><td>135</td><td>153</td></tr>
    </tbody>
  </table></div>
  <p>简单说：MCP 工具调用约快 <strong>12.7 倍</strong>，10 轮下来 tokens 少用 23%、费用省 24%（¥3.76 对 ¥4.98）。逐轮明细见 <a href="https://github.com/HBZHSN/LogRAM/blob/master/benchmarks/RESULTS.md">benchmarks/RESULTS.md 第 4 节</a>，原始逐会话数据存于仓库 <code>benchmarks/agent-benchmark-2026-12-11.json</code>。</p>
</section>

<section>
  <h2>真实 3.06 GB 日志 Notepad++ 宿主集成实测</h2>
  <p>另在 Notepad++ 8.9.8.1 x64 中对本机真实 <code>3,059,976,898</code> 字节（<code>21,217,913</code> 行）只读日志完成完整回归（<a href="https://github.com/HBZHSN/LogRAM/blob/master/LogRAM.Npp/VALIDATION.md">完整验证记录</a>）：</p>
  <ul>
    <li>首次加载与行索引：<strong>3.674 秒</strong></li>
    <li>搜索 <code>SendOrder</code>（1,171 条）：<strong>0.045 秒</strong> · 搜索 <code>error</code>（1 条）：<strong>0.072 秒</strong></li>
    <li>内存隔离：Notepad++ 编辑器缓冲仅 <strong>105 字节</strong>（工作集 77.5 MiB），LogRAM 后台工作集 <strong>3,514.8 MiB</strong>。</li>
  </ul>
</section>

<section>
  <h2>在本机一键复现</h2>
  <pre><code>git clone https://github.com/HBZHSN/LogRAM.git
cd LogRAM
.\\benchmarks\\run-benchmark.ps1 -Sizes '100MB','1GB','5GB'
# 如需测试 10 GB（建议 16+ GiB 空闲内存）并保留日志供 klogg / LogExpert / Notepad++ 对照：
.\\benchmarks\\run-benchmark.ps1 -Sizes '100MB','1GB','5GB','10GB' -KeepFiles</code></pre>
</section>
""",
        },
        # 7. Compare klogg
        {
            "lang": "zh",
            "route": "/zh/compare/klogg/",
            "title": "LogRAM vs klogg / glogg 大日志查看器对比",
            "description": "客观对比 LogRAM 与 klogg、glogg：全内存 SIMD 高速检索对比低内存磁盘索引、Windows 与跨平台、Notepad++ 插件、SSH 远程日志与 MCP 支持。",
            "jsonld": [software_jsonld(ctx)],
            "body": f"""
<section class="hero">
  <span class="eyebrow">工具选型对比</span>
  <h1>LogRAM vs klogg / glogg</h1>
  <p class="lead"><strong>LogRAM</strong> 与 <strong>klogg</strong>（glogg 的高速 SIMD 继承者）都是面向数 GB 日志的开源查看器。两者的核心分水岭在于<strong>全内存缓存 vs 磁盘索引</strong>以及生态集成能力。</p>
</section>

<section>
  <h2>架构与能力对照</h2>
  <div class="table-wrap"><table>
    <thead><tr><th>对比维度</th><th>LogRAM</th><th>klogg / glogg</th></tr></thead>
    <tbody>
      <tr><td>支持平台</td><td>Windows（GUI 与 NPP 插件）；CLI/MCP 跨平台</td><td>Windows、macOS、Linux（GUI）</td></tr>
      <tr><td>存储模型</td><td>本地全文 + 行索引驻留内存（约 1.15–1.3× 体积）</td><td>基于磁盘索引（内存占用极低）</td></tr>
      <tr><td>1–5 GB 反复检索</td><td>中位数 36–198 ms（35+ GB/s 内存吞吐）</td><td>较快，受磁盘与 OS 页缓存限制</td></tr>
      <tr><td>Notepad++ 深度集成</td><td>支持（官方 Plugins Admin 自动接管 <code>.log</code>）</td><td>不支持</td></tr>
      <tr><td>SSH 远程 Linux 日志</td><td>内置零部署远端 Python 内存工作进程</td><td>不支持（需外部挂载或下载）</td></tr>
      <tr><td>跨搜索时间线固定</td><td>右侧按行号升序固定栏 + 结果区 Ctrl+F 二次查找</td><td>书签 / 过滤视图</td></tr>
      <tr><td>AI Agent MCP 服务</td><td>内置 <code>LogRAM.Mcp</code> stdio 服务端</td><td>不支持</td></tr>
      <tr><td>开源协议</td><td>MIT</td><td>GPL-3.0</td></tr>
    </tbody>
  </table></div>
  <h3>何时优先选 klogg</h3>
  <p>如果你日常使用 macOS / Linux 桌面，或者在内存紧张的机器上查看 20 GB+ 文件，<strong>klogg</strong> 是更稳妥的选择。</p>
  <h3>何时优先选 LogRAM</h3>
  <p>如果你在 Windows 上内存充裕，希望 1–5 GB 日志反复搜索稳定在数十至两百毫秒内，或需要 Notepad++ 自动接管、SSH 免下载查 Linux 日志以及 AI Agent MCP 接入，选 <strong>LogRAM</strong>。</p>
</section>
""",
        },
        # 8. Compare LogExpert
        {
            "lang": "zh",
            "route": "/zh/compare/logexpert/",
            "title": "LogRAM vs LogExpert 日志查看器对比",
            "description": "客观对比 LogRAM 与 LogExpert：SIMD 多核大文件检索速度、SSH 远程查看、Notepad++ 插件、CLI 命令行与 AI Agent MCP 服务。",
            "jsonld": [software_jsonld(ctx)],
            "body": f"""
<section class="hero">
  <span class="eyebrow">工具选型对比</span>
  <h1>LogRAM vs LogExpert</h1>
  <p class="lead"><strong>LogExpert</strong> 以列解析器（Columnizer）插件生态闻名；<strong>LogRAM</strong> 聚焦现代 .NET 8 下的数 GB 极速检索、Notepad++ 生态、SSH 远程 Linux 日志与 AI/CLI 自动化。</p>
</section>

<section>
  <h2>核心差异一览</h2>
  <div class="table-wrap"><table>
    <thead><tr><th>对比维度</th><th>LogRAM</th><th>LogExpert</th></tr></thead>
    <tbody>
      <tr><td>搜索引擎</td><td>.NET 8 字节级 SIMD + 内存多核并行</td><td>磁盘缓冲 .NET 搜索</td></tr>
      <tr><td>数 GB 反复查询</td><td>1 GB 36.5 ms / 5 GB 197.7 ms 中位数</td><td>数 GB 文件响应较慢</td></tr>
      <tr><td>结构化列解析插件</td><td>聚焦纯文本/正则/组合条件过滤</td><td>内置成熟 Columnizer 生态</td></tr>
      <tr><td>Notepad++ 插件</td><td>官方 Plugins Admin 支持</td><td>不支持</td></tr>
      <tr><td>SSH 远程 Linux 日志</td><td>内置免下载远端索引工作进程</td><td>依赖 SFTP/第三方插件</td></tr>
      <tr><td>CLI 与 MCP</td><td>共用同一引擎</td><td>仅 GUI</td></tr>
      <tr><td>分发形态</td><td>单文件便携 EXE（免安装）</td><td>安装包 / ZIP</td></tr>
    </tbody>
  </table></div>
  <p>如果团队高度依赖现成 LogExpert Columnizer 插件，可继续沿用 LogExpert；若更看重数 GB 查询速度、Notepad++ 集成、SSH 远程日志或 AI/CLI 流水线，推荐切换到 <strong>LogRAM</strong>。</p>
</section>
""",
        },
        # 9. Compare Notepad++
        {
            "lang": "zh",
            "route": "/zh/compare/notepad-plus-plus/",
            "title": "LogRAM 插件 vs 原生 Notepad++ 大日志对比",
            "description": "解析原生 Notepad++ 打开数 GB .log 卡死的原因，以及安装官方 LogRAM 插件后如何实现 45–72 ms 检索并保留原有编辑体验。",
            "jsonld": [software_jsonld(ctx)],
            "body": f"""
<section class="hero">
  <span class="eyebrow">Notepad++ 大文件方案</span>
  <h1>LogRAM 插件 vs 原生 Notepad++</h1>
  <p class="lead">无需放弃习惯的 Notepad++。<strong>LogRAM 插件</strong>接管只读大 <code>.log</code> 文件查看，普通代码与小文本继续由 Notepad++ 原生编辑。</p>
</section>

<section>
  <h2>安装插件前后的直观变化</h2>
  <div class="table-wrap"><table>
    <thead><tr><th>使用场景</th><th>原生 Notepad++</th><th>Notepad++ + LogRAM 插件</th></tr></thead>
    <tbody>
      <tr><td>打开 3 GB <code>.log</code></td><td>常提示文件过大或界面长时间无响应</td><td>约 3.7 秒完成索引，NPP 自身工作集仅 77.5 MiB</td></tr>
      <tr><td>反复搜索关键词</td><td>数分钟或卡顿</td><td>2,121 万行 45–72 ms 完成检索</td></tr>
      <tr><td>文件编辑</td><td>完整 Scintilla 编辑器</td><td>只读保护（按 <code>Ctrl+Alt+L</code> 随时切回原生编辑器）</td></tr>
      <tr><td>SSH 远程日志</td><td>NppFTP 需先下载整份文件</td><td>零部署远端内存 Python 工作进程，免下载</td></tr>
      <tr><td>结果分析</td><td>基础查找结果栏</td><td>右侧固定时间线 + 结果内 <code>Ctrl+F</code> 二次查找 + UTF-8 导出</td></tr>
    </tbody>
  </table></div>
  <div class="cta-row">
    <a class="btn btn-primary" href="{href('/zh/notepad-plus-plus/')}">查看 Plugins Admin 安装步骤 →</a>
  </div>
</section>
""",
        },
        # 10. Docs
        {
            "lang": "zh",
            "route": "/zh/docs/",
            "title": "LogRAM 使用文档 — 快捷键、CLI 与架构参考",
            "description": f"LogRAM {v} 速查文档：GUI 与 Notepad++ 快捷键、in/notin 高级搜索语法、CLI 参数示例、性能自测命令与源码架构链接。",
            "jsonld": [software_jsonld(ctx)],
            "body": f"""
<section class="hero">
  <span class="eyebrow">使用文档 · v{v}</span>
  <h1>LogRAM 使用文档与速查手册</h1>
  <p class="lead">汇总独立 GUI、Notepad++ 插件、CLI 命令行与 MCP 服务的常用语法、快捷键和架构文档入口。</p>
</section>

<section>
  <h2>高级包含/排除语法</h2>
  <p>在独立 GUI、Notepad++ 插件与 CLI 中完全通用：</p>
  <pre><code>in(error,warning);notin(retry,ignored)</code></pre>
</section>

<section>
  <h2>常用快捷键（GUI 与 Notepad++ 插件）</h2>
  <div class="table-wrap"><table>
    <thead><tr><th>快捷键</th><th>功能</th></tr></thead>
    <tbody>
      <tr><td><code>Ctrl+F</code></td><td>聚焦搜索框（焦点在搜索结果区时弹出浮动二次查找条）</td></tr>
      <tr><td><code>Ctrl+G</code></td><td>跳转到指定行号</td></tr>
      <tr><td><code>F3</code> / <code>Shift+F3</code></td><td>下一个 / 上一个搜索结果</td></tr>
      <tr><td><code>Ctrl+Alt+L</code></td><td>在 LogRAM 与普通 Notepad++ 编辑区之间切换（插件版）</td></tr>
      <tr><td><code>Esc</code></td><td>取消当前加载/搜索，或关闭浮动查找条</td></tr>
    </tbody>
  </table></div>
</section>

<section>
  <h2>命令行速查（<code>LogRAM-cli</code>）</h2>
  <pre><code># 组合 OR / AND / NOT、上下文与 JSON 输出
LogRAM-cli.exe app.log --any error --any warning --all orderId=42 --exclude retry --context 3 --max-count 100 --json

# 仅统计指定行号区间内的命中数量
LogRAM-cli.exe app.log timeout --start-line 100000 --end-line 200000 --count-only

# 对本机任意日志运行内置基准测试
LogRAM-cli.exe --benchmark app.log --repeat 100 --json</code></pre>
</section>

<section>
  <h2>仓库深度文档</h2>
  <ul>
    <li><a href="https://github.com/HBZHSN/LogRAM/blob/master/README.zh-CN.md">完整中文 README</a> · <a href="https://github.com/HBZHSN/LogRAM/blob/master/README.md">English README</a></li>
    <li><a href="https://github.com/HBZHSN/LogRAM/blob/master/docs/ARCHITECTURE.md">架构说明</a> · <a href="https://github.com/HBZHSN/LogRAM/blob/master/docs/ADR/001-ssh-remote-worker.md">ADR-001 SSH 远端工作进程</a> · <a href="https://github.com/HBZHSN/LogRAM/blob/master/docs/ADR/002-notepad-host-worker.md">ADR-002 Notepad++ 宿主集成</a></li>
    <li><a href="https://github.com/HBZHSN/LogRAM/blob/master/LogRAM.Npp/VALIDATION.md">Notepad++ 8.9.8.1 验证记录</a></li>
  </ul>
</section>
""",
        },
        # 11. Download
        {
            "lang": "zh",
            "route": "/zh/download/",
            "title": f"下载 LogRAM {v} — 便携版、插件与 MCP",
            "description": f"下载 LogRAM {v}：Windows 免安装单文件 GUI、小于 2 MB 精简版、Notepad++ 官方 Plugins Admin 插件（x64/x86）、CLI 与 MCP（附 SHA256）。",
            "jsonld": [software_jsonld(ctx)],
            "body": f"""
<section class="hero">
  <span class="eyebrow">最新版本 v{v} · Windows 10 1809+ · MIT 开源</span>
  <h1>下载 LogRAM v{v}</h1>
  <p class="lead">独立程序均为单文件绿色便携版，下载即用；Notepad++ 用户可直接通过 <strong>Plugins Admin</strong> 一键安装。</p>
</section>

<section>
  <h2>独立 GUI、CLI 与 MCP 服务（v{v}）</h2>
  <div class="table-wrap"><table>
    <thead><tr><th>文件</th><th>下载链接</th><th>运行环境</th><th>SHA-256（前/后 6 位）</th></tr></thead>
    <tbody>
      <tr><td><strong>独立 GUI（推荐）</strong></td><td><a href="https://github.com/HBZHSN/LogRAM/releases/download/{v}/LogRAM-win-x64.exe">LogRAM-win-x64.exe</a></td><td>自包含（内置 .NET 8）</td><td><code>2ccba8e9…762266</code></td></tr>
      <tr><td>独立 GUI（精简 &lt; 2 MB）</td><td><a href="https://github.com/HBZHSN/LogRAM/releases/download/{v}/LogRAM-win-x64-fd.exe">LogRAM-win-x64-fd.exe</a></td><td>需预装 .NET 8 Desktop Runtime</td><td><code>a17bba1f…8b419e</code></td></tr>
      <tr><td>命令行工具（CLI）</td><td><a href="https://github.com/HBZHSN/LogRAM/releases/download/{v}/LogRAM-cli.exe">LogRAM-cli.exe</a></td><td>自包含单文件</td><td><code>1afaba25…95cbaa</code></td></tr>
      <tr><td>AI Agent MCP 服务</td><td><a href="https://github.com/HBZHSN/LogRAM/releases/download/{v}/LogRAM-mcp.exe">LogRAM-mcp.exe</a></td><td>自包含（或跨平台 NuGet <code>LogRAM.Mcp</code>）</td><td><code>0ab7cf1c…896d8e</code></td></tr>
    </tbody>
  </table></div>
</section>

<section>
  <h2>Notepad++ 插件（npp-{v}）</h2>
  <p><strong>推荐：</strong>在 Notepad++ 中打开 <strong>插件 → 插件管理（Plugins Admin）</strong>，搜索 <code>LogRAM</code> 一键安装。</p>
  <div class="table-wrap"><table>
    <thead><tr><th>压缩包</th><th>下载链接</th><th>说明</th></tr></thead>
    <tbody>
      <tr><td>手动包 x64（推荐）</td><td><a href="https://github.com/HBZHSN/LogRAM/releases/download/npp-{v}/LogRAM.Npp-{v}-x64.zip">LogRAM.Npp-{v}-x64.zip</a></td><td>含 .NET 8 运行时，解压 <code>LogRAM.Npp</code> 至 <code>plugins/</code></td></tr>
      <tr><td>手动包 x86（32 位 NPP）</td><td><a href="https://github.com/HBZHSN/LogRAM/releases/download/npp-{v}/LogRAM.Npp-{v}-x86.zip">LogRAM.Npp-{v}-x86.zip</a></td><td>含 .NET 8 运行时</td></tr>
      <tr><td>全部插件包与更新日志</td><td><a href="https://github.com/HBZHSN/LogRAM/releases/tag/npp-{v}">GitHub Release npp-{v}</a></td><td>包含 <code>*-plugin-admin.zip</code></td></tr>
    </tbody>
  </table></div>
</section>

<section>
  <h2>包管理器与 .NET Tool</h2>
  <p>WinGet、Scoop 与 NuGet MCP Tool 清单均维护于 <a href="https://github.com/HBZHSN/LogRAM/tree/master/packaging"><code>packaging/</code></a> 与 <a href="https://github.com/HBZHSN/LogRAM/tree/master/LogRAM-mcp"><code>LogRAM-mcp/</code></a>：</p>
  <pre><code># 跨平台 MCP 服务（.NET Tool）
dotnet tool install -g LogRAM.Mcp

# 或使用 .NET 10+ SDK 免全局安装直接运行
dnx LogRAM.Mcp@{v} --yes</code></pre>
</section>
""",
        },
    ]
