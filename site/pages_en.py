"""English landing pages for the LogRAM static site."""

from __future__ import annotations


def software_jsonld(ctx: dict) -> dict:
    return {
        "@context": "https://schema.org",
        "@type": "SoftwareApplication",
        "name": "LogRAM",
        "applicationCategory": "DeveloperApplication",
        "operatingSystem": "Windows 10, Windows 11",
        "softwareVersion": ctx["version"],
        "url": ctx["full_url"]("/"),
        "downloadUrl": "https://github.com/HBZHSN/LogRAM/releases/latest",
        "codeRepository": "https://github.com/HBZHSN/LogRAM",
        "license": "https://opensource.org/licenses/MIT",
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
        "description": "Free, open-source large log file viewer for Windows with in-memory SIMD search, live tail, SSH remote Linux log viewing, Notepad++ plugin, CLI, and MCP server for AI agents.",
    }


def faq_jsonld(items: list[tuple[str, str]]) -> dict:
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {"@type": "Answer", "text": a},
            }
            for q, a in items
        ],
    }


def build_en_pages(ctx: dict) -> list[dict]:
    href = ctx["href"]
    asset = ctx["asset"]
    v = ctx["version"]
    bench_html = ctx["bench_html_en"]

    home_faq = [
        (
            "How can I open a 10 GB log file on Windows?",
            "Download the 64-bit portable LogRAM-win-x64.exe or install the x64 LogRAM Notepad++ plugin. Ensure your machine has enough free physical RAM (~1.15–1.3x file size) for the raw bytes and line index. Once loaded, repeated plain and regex searches run directly in RAM across CPU cores.",
        ),
        (
            "Can Notepad++ open multi-gigabyte log files?",
            "Standard Notepad++ loads text into Scintilla and often freezes on multi-GB logs. With the official LogRAM Notepad++ plugin (Plugins Admin), .log files automatically load inside LogRAM's x64 worker while keeping Notepad++ at a tiny read-only placeholder.",
        ),
        (
            "How can AI agents analyze multi-GB log files without overflowing context?",
            "Connect Claude, Codex, Cursor, or VS Code to LogRAM.Mcp (NuGet .NET Tool or LogRAM-mcp.exe). The first search_log call loads the log into RAM once; follow-up searches run in milliseconds (27 ms on 1 GB, 86 ms on 5 GB) and read_log fetches bounded line slices.",
        ),
        (
            "How much RAM does LogRAM require?",
            "Local files are held completely in RAM plus an 8-byte-per-line index (~1.15–1.3x file size; 5.0 GB / 43.1M lines used ~5.56 GiB working set). Remote SSH logs stay indexed on the Linux host under strict Linux/cgroup memory guardrails.",
        ),
    ]

    return [
        # 1. Home
        {
            "lang": "en",
            "route": "/",
            "title": "LogRAM — Fast Large Log File Viewer for Windows",
            "description": "Free, open-source multi-GB log viewer for Windows. Fast in-memory SIMD search, live tail, SSH remote Linux logs, Notepad++ plugin, CLI & MCP server.",
            "jsonld": [software_jsonld(ctx), faq_jsonld(home_faq)],
            "body": f"""
<section class="hero">
  <span class="eyebrow">v{v} · Open Source (MIT) · Official Notepad++ Plugins Admin</span>
  <h1>Fast Large Log File Viewer for Windows</h1>
  <p class="lead"><strong>LogRAM</strong> loads multi-gigabyte logs into RAM and searches them with byte-level SIMD instructions and multi-core parallelism — available as a <strong>Notepad++ plugin</strong>, <strong>portable Windows GUI</strong>, <strong>CLI</strong>, and <strong>MCP server for AI agents</strong>.</p>
  <div class="cta-row">
    <a class="btn btn-primary" href="{href('/download/')}">Download v{v} (Portable)</a>
    <a class="btn btn-secondary" href="{href('/notepad-plus-plus/')}">Install Notepad++ Plugin</a>
    <a class="btn btn-secondary" href="{href('/benchmarks/')}">View 5 GB Benchmarks</a>
    <a class="btn btn-secondary" href="https://github.com/HBZHSN/LogRAM">GitHub Repository</a>
  </div>
  <div class="stats-grid">
    <div class="stat-card"><div class="stat-value">36.4 GB/s</div><div class="stat-label">100x repeated search on 1 GB (36.5 ms median)</div></div>
    <div class="stat-card"><div class="stat-value">13.3× faster</div><div class="stat-label">5 GB / 43.1M lines 100-query total vs ripgrep (incl. load)</div></div>
    <div class="stat-card"><div class="stat-value">85.7 ms</div><div class="stat-label">Cached MCP search_log on 5 GB (0.15 ms read_log)</div></div>
    <div class="stat-card"><div class="stat-value">77.5 MiB</div><div class="stat-label">Notepad++ host memory while inspecting a 3.06 GB log</div></div>
  </div>
</section>

<section>
  <h2>Four Entry Points, One Search Engine</h2>
  <div class="card-grid">
    <div class="card"><h3>Notepad++ Plugin</h3><p>Listed in the official Plugins Admin list (PR #1220 &amp; PR #1301). Automatically intercepts <code>.log</code> files so multi-GB logs never freeze Notepad++.</p><a href="{href('/notepad-plus-plus/')}">Install &amp; architecture →</a></div>
    <div class="card"><h3>Standalone Windows GUI</h3><p>Portable single-file WPF viewer with multi-tab browsing, timeline line pinning, Ctrl+F secondary find inside results, UTF-8/GBK, and live tail.</p><a href="{href('/large-log-viewer/')}">Explore large-log features →</a></div>
    <div class="card"><h3>SSH Remote Linux Logs</h3><p>Browse and search remote Linux logs via <code>~/.ssh/config</code> using a zero-install in-memory Python 3.7+ worker. No SFTP download required.</p><a href="{href('/ssh-log-viewer/')}">See SSH guardrails →</a></div>
    <div class="card"><h3>MCP Server for AI Agents</h3><p>Read-only stdio MCP server (<code>LogRAM.Mcp</code>) that caches multi-GB logs in RAM so Claude, Codex, and Cursor run millisecond queries safely.</p><a href="{href('/mcp/')}">Connect AI clients →</a></div>
  </div>
  <div class="shot-grid">
    <figure><img src="{asset('images/gui-light.png')}" alt="LogRAM standalone Windows GUI light theme" /><figcaption>Standalone GUI (light mode): virtualized source context and search results.</figcaption></figure>
    <figure><img src="{asset('images/gui-dark.png')}" alt="LogRAM standalone Windows GUI dark theme" /><figcaption>Standalone GUI (dark mode): pinned timeline lines and instant filtering.</figcaption></figure>
  </div>
</section>

<section>
  <h2>Compare with Popular Log Viewers</h2>
  <p>LogRAM makes a clear engineering trade-off: it uses RAM to make repeated interactive searching dramatically faster. Read detailed, honest head-to-head comparisons:</p>
  <div class="cta-row">
    <a class="btn btn-secondary" href="{href('/compare/klogg/')}">LogRAM vs klogg / glogg</a>
    <a class="btn btn-secondary" href="{href('/compare/logexpert/')}">LogRAM vs LogExpert</a>
    <a class="btn btn-secondary" href="{href('/compare/notepad-plus-plus/')}">LogRAM vs Built-in Notepad++</a>
  </div>
</section>

<section>
  <h2>Frequently Asked Questions</h2>
  <div class="faq-list">
    {''.join(f'<details open><summary>{q}</summary><p>{a}</p></details>' for q, a in home_faq)}
  </div>
</section>
""",
        },
        # 2. Large Log Viewer
        {
            "lang": "en",
            "route": "/large-log-viewer/",
            "title": "Large Log File Viewer for Windows (Multi-GB) — LogRAM",
            "description": "Open and search multi-GB log files on Windows without lag. In-memory SIMD search, pinned timelines, Ctrl+F in-results find, UTF-8/GBK & live tail.",
            "jsonld": [software_jsonld(ctx)],
            "body": f"""
<section class="hero">
  <span class="eyebrow">Multi-GB Windows Log Viewer</span>
  <h1>Open &amp; Search Multi-GB Log Files on Windows Without Lag</h1>
  <p class="lead">Ordinary text editors copy multi-gigabyte files into rich editing buffers and lock up the UI. <strong>LogRAM</strong> stores raw UTF-8/GBK bytes in chunked memory blocks with an 8-byte-per-line offset index and renders only visible viewport rows.</p>
  <div class="cta-row">
    <a class="btn btn-primary" href="{href('/download/')}">Download LogRAM-win-x64.exe</a>
    <a class="btn btn-secondary" href="{href('/benchmarks/')}">See 100 MB / 1 GB / 5 GB Benchmarks</a>
  </div>
</section>

<section>
  <h2>Built for Real Incident Troubleshooting</h2>
  <div class="card-grid">
    <div class="card"><h3>In-Memory SIMD + Multi-Core Search</h3><p>After a single 0.65 s load on 1 GB (2.97 s on 5 GB), follow-up queries scan memory at 35+ GB/s across all CPU cores.</p></div>
    <div class="card"><h3>Pin Key Lines into an Event Timeline</h3><p>Click any line number in search results to pin it to the right-hand timeline pane. Pinned lines stay sorted by original line number and survive across new searches.</p></div>
    <div class="card"><h3>Secondary Ctrl+F Find Inside Results</h3><p>Press <code>Ctrl+F</code> in the search results pane for a VS Code-style floating find bar, or open all secondary matches in a dedicated right-pane tab.</p></div>
    <div class="card"><h3>Boolean Include/Exclude &amp; Live Tail</h3><p>Combine OR/AND/NOT visually or via <code>in(error,warning);notin(retry)</code>, and follow live appended output without re-indexing the whole file.</p></div>
  </div>
</section>

<section>
  <h2>Honest Memory Requirements</h2>
  <div class="callout">LogRAM checks available physical RAM before opening a local file. Expect total memory usage around <strong>1.15–1.3× file size</strong> (raw bytes + 8 bytes per line). For 5 GB logs (~43M lines), measured working set is ~5.56 GiB; use the 64-bit build on machines with sufficient free RAM.</div>
</section>
""",
        },
        # 3. Notepad++ Plugin
        {
            "lang": "en",
            "route": "/notepad-plus-plus/",
            "title": "Notepad++ Large Log File Plugin (Official) — LogRAM",
            "description": f"Open multi-GB .log files in Notepad++ without freezing. Official Plugins Admin {v} plugin with SIMD search, SSH remote logs & live tail.",
            "jsonld": [
                software_jsonld(ctx),
                faq_jsonld([
                    ("How do I install LogRAM in Notepad++?", "Open Notepad++ 8.9.8.1+, go to Plugins -> Plugins Admin, search for LogRAM, check it, and click Install. Manual x64 and x86 self-contained ZIPs are also available on GitHub Releases."),
                    ("Does LogRAM modify my .log files?", "No. LogRAM is strictly read-only. Notepad++ only holds a tiny read-only placeholder while LogRAM loads the real file in its worker process; source files are write-protected against accidental saves."),
                ]),
            ],
            "body": f"""
<section class="hero">
  <span class="eyebrow">Official Notepad++ Plugin List · PR #1220 &amp; PR #1301 Merged</span>
  <h1>Open Multi-GB Log Files Inside Notepad++ Without Freezing</h1>
  <p class="lead"><strong>LogRAM for Notepad++</strong> intercepts <code>.log</code> / <code>.LOG</code> loading before Notepad++ fills its editor buffer. Notepad++ keeps your tabs, recent files, encoding menu, and theme, while LogRAM's background worker searches gigabytes in milliseconds.</p>
  <div class="cta-row">
    <a class="btn btn-primary" href="https://github.com/HBZHSN/LogRAM/releases/tag/npp-{v}">Download Plugin v{v} (x64 / x86)</a>
    <a class="btn btn-secondary" href="{href('/compare/notepad-plus-plus/')}">Compare vs Built-in Notepad++</a>
  </div>
</section>

<section>
  <h2>Install via Official Plugins Admin (Recommended)</h2>
  <ol>
    <li>Open <strong>Notepad++ 8.9.8.1 or later</strong> (x64 recommended for multi-GB logs).</li>
    <li>Go to <strong>Plugins → Plugins Admin...</strong></li>
    <li>Search for <strong><code>LogRAM</code></strong>, check the box, and click <strong>Install</strong>.</li>
    <li>Open any <code>.log</code> or <code>.LOG</code> file normally — LogRAM automatically replaces the edit viewport with its two-pane source/results workspace.</li>
  </ol>
  <p>Both <a href="https://github.com/notepad-plus-plus/nppPluginList/pull/1220">PR #1220</a> (initial listing) and <a href="https://github.com/notepad-plus-plus/nppPluginList/pull/1301">PR #1301</a> (v{v} update) are merged in the official <code>nppPluginList</code>. If your current Notepad++ build has not yet synced to {v}, download the self-contained ZIP from <a href="https://github.com/HBZHSN/LogRAM/releases/tag/npp-{v}">Releases</a> (includes .NET 8 runtime).</p>
  <div class="shot-grid">
    <figure><img src="{asset('images/npp-light.png')}" alt="LogRAM Notepad++ plugin light mode" /><figcaption>Notepad++ plugin (light mode): two-pane workspace and grouped toolbar.</figcaption></figure>
    <figure><img src="{asset('images/npp-dark.png')}" alt="LogRAM Notepad++ plugin dark mode" /><figcaption>Notepad++ plugin (dark mode): follows Notepad++ theme and language automatically.</figcaption></figure>
  </div>
</section>

<section>
  <h2>Key Features Inside Notepad++</h2>
  <ul>
    <li><strong>Host stays light</strong>: In 3.06 GB validation, Notepad++'s own editor buffer held only 105 bytes (77.5 MiB working set) while LogRAM searched 21.2M lines in 45–72 ms.</li>
    <li><strong>Switch back anytime</strong>: Press <code>Ctrl+Alt+L</code> to toggle between LogRAM and the standard Notepad++ editor (remappable in Shortcut Mapper).</li>
    <li><strong>Full {v} feature parity</strong>: Advanced Search dialog (<code>Adv</code>), result line pinning, secondary <code>Ctrl+F</code> find, UTF-8/GB2312 encoding menu sync, live tail, export, and <strong>SSH remote Linux logs</strong> (<code>Plugins → LogRAM → Open SSH log...</code>).</li>
  </ul>
</section>
""",
        },
        # 4. SSH Remote Log Viewer
        {
            "lang": "en",
            "route": "/ssh-log-viewer/",
            "title": "SSH Remote Linux Log Viewer for Windows — LogRAM",
            "description": "Browse, search, and live-tail multi-GB Linux logs from Windows over SSH without downloading files or installing daemons. Works in GUI & Notepad++.",
            "jsonld": [software_jsonld(ctx)],
            "body": f"""
<section class="hero">
  <span class="eyebrow">Zero-Install Remote Worker · GUI &amp; Notepad++</span>
  <h1>View &amp; Search Remote Linux Logs Over SSH — Without Downloading Them</h1>
  <p class="lead">Stop copying gigabytes of production logs via SCP or SFTP just to search for one error. <strong>LogRAM</strong> streams an embedded read-only Python 3.7+ worker directly into remote memory over your existing Windows OpenSSH connection.</p>
  <div class="cta-row">
    <a class="btn btn-primary" href="{href('/download/')}">Download LogRAM v{v}</a>
    <a class="btn btn-secondary" href="https://github.com/HBZHSN/LogRAM/blob/master/docs/ADR/001-ssh-remote-worker.md">Read SSH Architecture ADR</a>
  </div>
</section>

<section>
  <h2>How It Works</h2>
  <ol>
    <li>Reads hosts automatically from <code>%USERPROFILE%\\.ssh\\config</code> (including explicit aliases in <code>Include</code> files) and honors port, user, <code>IdentityFile</code>, <code>ProxyJump</code>, and <code>ProxyCommand</code> via system <code>ssh.exe</code>.</li>
    <li>Starts a transient in-memory Python 3.7+ read-only script on the Linux host — no remote package installation, no .NET runtime, and no extra ports.</li>
    <li>Browse remote directories with real-time prefix filtering (e.g. typing <code>/var/log/a</code> filters after a 250 ms pause) or enter any full path (<code>~</code> supported).</li>
    <li>Indexing, paging, plain/regex/advanced search, and live append run remotely; only requested viewport lines and bounded search matches cross the network.</li>
  </ol>
</section>

<section>
  <h2>Production Memory &amp; Transfer Guardrails</h2>
  <div class="table-wrap"><table>
    <thead><tr><th>Guardrail</th><th>Behavior</th></tr></thead>
    <tbody>
      <tr><td>Remote Memory Budget</td><td>Preflights line count and longest line first; keeps at least <strong>20% of available memory or 64 MiB</strong> (whichever is larger) free across both Linux host RAM and cgroup v1/v2 container limits.</td></tr>
      <tr><td>Search Result Pages</td><td>Shows the total match count. Scroll down to load the next batch of up to <strong>~10 MiB</strong>. Clicking <strong>All</strong> in secondary <code>Ctrl+F</code> find fetches all remaining remote batches before filtering. Lines exceeding <strong>16 KiB</strong> are marked as truncated.</td></tr>
      <tr><td>Live Memory Telemetry</td><td>Footer shows remote host free RAM and worker RSS every 2 seconds while idle; disconnected workers show as unavailable rather than 0.</td></tr>
      <tr><td>Clean Session Lifecycle</td><td>Closing a tab terminates its SSH process and frees all remote memory immediately.</td></tr>
    </tbody>
  </table></div>
</section>
""",
        },
        # 5. MCP Server
        {
            "lang": "en",
            "route": "/mcp/",
            "title": "MCP Server for Large Log Files (LogRAM.Mcp) — LogRAM",
            "description": "Read-only in-memory SIMD MCP server for Claude, Codex, Cursor & VS Code. Cache multi-GB logs in RAM for 27–86 ms searches and 0.15 ms line reads.",
            "jsonld": [
                software_jsonld(ctx),
                faq_jsonld([
                    ("Why use LogRAM.Mcp instead of letting an AI agent run grep or read files directly?", "Large log files overflow LLM context windows and force repeated full-file scans. LogRAM.Mcp loads the log once into RAM and exposes bounded search_log (OR/AND/NOT, regex, context) and read_log tools, answering cached 5 GB searches in ~86 ms and 50-line reads in 0.15 ms."),
                    ("Does LogRAM.Mcp work on macOS and Linux as well as Windows?", "Yes. LogRAM.Core and LogRAM.Mcp target cross-platform net8.0 and package as a standard .NET Tool (LogRAM.Mcp) runnable via dnx or dotnet tool install, in addition to the self-contained Windows LogRAM-mcp.exe."),
                ]),
            ],
            "body": f"""
<section class="hero">
  <span class="eyebrow">Model Context Protocol · Cross-Platform .NET Tool &amp; Windows EXE</span>
  <h1>MCP Server for Multi-GB Log Files</h1>
  <p class="lead"><strong>LogRAM.Mcp</strong> gives AI coding agents (Claude Code, Claude Desktop, Codex, Cursor, Windsurf, VS Code) millisecond search and bounded line inspection over multi-gigabyte logs — without blowing up context windows or re-scanning disk.</p>
  <div class="stats-grid">
    <div class="stat-card"><div class="stat-value">27.0 ms</div><div class="stat-label">Cached <code>search_log</code> on 1 GB (stdio JSON-RPC)</div></div>
    <div class="stat-card"><div class="stat-value">85.7 ms</div><div class="stat-label">Cached <code>search_log</code> on 5 GB (43.1M lines)</div></div>
    <div class="stat-card"><div class="stat-value">0.15 ms</div><div class="stat-label">Cached <code>read_log</code> (50 lines) on 5 GB</div></div>
    <div class="stat-card"><div class="stat-value">Read-Only</div><div class="stat-label">All 4 tools annotated <code>readOnlyHint: true</code></div></div>
  </div>
</section>

<section>
  <h2>Available MCP Tools</h2>
  <div class="table-wrap"><table>
    <thead><tr><th>Tool</th><th>Purpose</th></tr></thead>
    <tbody>
      <tr><td><code>search_log</code></td><td>Search plain text, regex, <code>include_any</code> (OR), <code>include_all</code> (AND), <code>exclude</code> (NOT), line ranges, context lines, <code>max_results</code>, and incremental <code>refresh</code>.</td></tr>
      <tr><td><code>read_log</code></td><td>Read 1–2,000 lines starting at any line number directly from RAM cache.</td></tr>
      <tr><td><code>list_open_logs</code></td><td>Inspect currently cached log files, line counts, and memory usage.</td></tr>
      <tr><td><code>close_log</code></td><td>Release one or all cached logs from memory without touching files on disk.</td></tr>
    </tbody>
  </table></div>
</section>

<section>
  <h2>Configuration Examples</h2>
  <h3>Option A: Self-Contained Windows Binary (Zero Dependencies)</h3>
  <p>Download <a href="https://github.com/HBZHSN/LogRAM/releases/download/{v}/LogRAM-mcp.exe">LogRAM-mcp.exe</a> and add to Claude Desktop, Cursor, Windsurf, or VS Code:</p>
  <pre><code>{{
  "mcpServers": {{
    "logram": {{
      "command": "C:\\\\path\\\\to\\\\LogRAM-mcp.exe"
    }}
  }}
}}</code></pre>
  <h3>Option B: Cross-Platform .NET Tool (<code>LogRAM.Mcp</code> on NuGet)</h3>
  <pre><code>{{
  "mcpServers": {{
    "logram": {{
      "command": "dnx",
      "args": ["LogRAM.Mcp@{v}", "--yes"]
    }}
  }}
}}</code></pre>
  <p>Or install globally: <code>dotnet tool install -g LogRAM.Mcp</code> and set <code>"command": "logram-mcp"</code>. Standard manifest: <a href="https://github.com/HBZHSN/LogRAM/blob/master/LogRAM-mcp/.mcp/server.json"><code>LogRAM-mcp/.mcp/server.json</code></a>.</p>
</section>
""",
        },
        # 6. Benchmarks
        {
            "lang": "en",
            "route": "/benchmarks/",
            "title": "LogRAM Benchmarks: 100 MB, 1 GB & 5 GB vs ripgrep",
            "description": "Reproducible Windows benchmarks for LogRAM across 100 MB, 1 GB & 5 GB logs: load time, 100x SIMD queries at 36 GB/s, RAM usage, MCP & ripgrep.",
            "jsonld": [software_jsonld(ctx)],
            "body": f"""
<section class="hero">
  <span class="eyebrow">Reproducible Benchmarks · Scripts Included</span>
  <h1>LogRAM Performance Benchmarks</h1>
  <p class="lead">Transparent, reproducible measurements comparing <strong>LogRAM</strong>'s in-memory SIMD engine, <strong>LogRAM-mcp</strong> stdio JSON-RPC server, and <strong>ripgrep</strong> across 100 MB, 1 GB, and 5 GB log files — including full RAM disclosure.</p>
</section>

<section>
  <h2>Automated Suite Results (100 MB / 1 GB / 5 GB)</h2>
  {bench_html}
</section>

<section>
  <h2>AI-Agent Paired Test: LogRAM MCP vs Shell Search (Darwin 180B, 10 Rounds)</h2>
  <p>On 2026-12-11, on the same real log (~1.4 GB / 9,779,455 lines) and the same model (Darwin 180B at highest thinking), 10 paired rounds ran the identical 4-question multi-search exam twice per round: one sub-agent restricted to LogRAM MCP, the other forbidden from using LogRAM and limited to shell (`rg`) plus small-range reads. All figures are recomputed from session records (total wall-clock excluded — local model speed is unstable); cost is modeled at ¥0.80/M input, ¥2.70/M output+reasoning, ¥0.10/M cache (the local provider reports 0 cache-read tokens).</p>
  <div class="table-wrap"><table>
    <thead><tr><th>Metric (10 rounds)</th><th>LogRAM MCP</th><th>Shell baseline</th></tr></thead>
    <tbody>
      <tr><td>Tool time (per-round median; MCP faster in 10/10 rounds, paired median ratio 12.7×)</td><td><strong>5.02 s</strong></td><td>58.01 s</td></tr>
      <tr><td>Tool time (10-round total)</td><td>53.2 s</td><td>817.5 s</td></tr>
      <tr><td>Cumulative fresh tokens (input+output+reasoning)</td><td>4,330,273</td><td>5,647,079 (−23%)</td></tr>
      <tr><td>Cumulative modeled cost</td><td>¥3.76</td><td>¥4.98 (−24%)</td></tr>
      <tr><td>Total assistant steps</td><td>135</td><td>153</td></tr>
    </tbody>
  </table></div>
  <p>In short: MCP tool calls were about <strong>12.7× faster</strong>, and over the 10 rounds used 23% fewer tokens and 24% lower cost (¥3.76 vs ¥4.98). Per-round data: <a href="https://github.com/HBZHSN/LogRAM/blob/master/benchmarks/RESULTS.md">benchmarks/RESULTS.md §4</a>; raw per-session data in <code>benchmarks/agent-benchmark-2026-12-11.json</code>.</p>
</section>

<section>
  <h2>Real-World 3.06 GB Notepad++ Host Validation</h2>
  <p>Separately verified on a real production <code>3,059,976,898</code>-byte (<code>21,217,913</code>-line) log inside Notepad++ 8.9.8.1 x64 (<a href="https://github.com/HBZHSN/LogRAM/blob/master/LogRAM.Npp/VALIDATION.md">full validation record</a>):</p>
  <ul>
    <li>Initial load &amp; index: <strong>3.674 s</strong></li>
    <li>Search <code>SendOrder</code> (1,171 hits): <strong>0.045 s</strong> · Search <code>error</code> (1 hit): <strong>0.072 s</strong></li>
    <li>Memory isolation: Notepad++ editor buffer held only <strong>105 bytes</strong> (77.5 MiB working set); LogRAM background worker held <strong>3,514.8 MiB</strong>.</li>
  </ul>
</section>

<section>
  <h2>Reproduce on Your Hardware</h2>
  <pre><code>git clone https://github.com/HBZHSN/LogRAM.git
cd LogRAM
.\\benchmarks\\run-benchmark.ps1 -Sizes '100MB','1GB','5GB'
# Include 10 GB (16+ GiB free RAM recommended) and keep files to test klogg / LogExpert / Notepad++:
.\\benchmarks\\run-benchmark.ps1 -Sizes '100MB','1GB','5GB','10GB' -KeepFiles</code></pre>
</section>
""",
        },
        # 7. Compare klogg
        {
            "lang": "en",
            "route": "/compare/klogg/",
            "title": "LogRAM vs klogg & glogg — Large Log Viewer Guide",
            "description": "Honest comparison of LogRAM vs klogg and glogg: in-memory SIMD speed vs low-RAM disk indexing, Windows vs cross-platform, Notepad++, SSH & MCP.",
            "jsonld": [software_jsonld(ctx)],
            "body": f"""
<section class="hero">
  <span class="eyebrow">Log Viewer Comparison</span>
  <h1>LogRAM vs klogg &amp; glogg</h1>
  <p class="lead">Both <strong>LogRAM</strong> and <strong>klogg</strong> (the faster Qt/SIMD successor to glogg) are open-source tools built for multi-gigabyte log files. Their core difference is <strong>in-memory caching vs disk-backed indexing</strong> plus ecosystem integrations.</p>
</section>

<section>
  <h2>Feature &amp; Architecture Comparison</h2>
  <div class="table-wrap"><table>
    <thead><tr><th>Dimension</th><th>LogRAM</th><th>klogg / glogg</th></tr></thead>
    <tbody>
      <tr><td>Platform</td><td>Windows (GUI &amp; NPP); cross-platform CLI/MCP</td><td>Windows, macOS, Linux (GUI)</td></tr>
      <tr><td>Data Model</td><td>Full file + line index in RAM (~1.15–1.3× file size)</td><td>Disk-backed index (very low RAM usage)</td></tr>
      <tr><td>Repeated Search on 1–5 GB</td><td>36–198 ms median (35+ GB/s in RAM)</td><td>Fast, bounded by disk / OS page cache</td></tr>
      <tr><td>Notepad++ Integration</td><td>Yes — official Plugins Admin automatic <code>.log</code> takeover</td><td>No</td></tr>
      <tr><td>Remote Linux Logs (SSH)</td><td>Yes — built-in zero-install Python worker</td><td>No (requires external mount/download)</td></tr>
      <tr><td>Pinned Cross-Search Timeline</td><td>Yes — right-hand chronological pinned pane + Ctrl+F secondary find</td><td>Marks / filtered view</td></tr>
      <tr><td>AI Agent MCP Server</td><td>Yes (<code>LogRAM.Mcp</code> stdio server)</td><td>No</td></tr>
      <tr><td>License</td><td>MIT</td><td>GPL-3.0</td></tr>
    </tbody>
  </table></div>
  <h3>When to choose klogg</h3>
  <p>Choose <strong>klogg</strong> if you run macOS/Linux desktops or regularly inspect 20 GB+ files on a low-RAM machine where keeping files out of RAM is essential.</p>
  <h3>When to choose LogRAM</h3>
  <p>Choose <strong>LogRAM</strong> on Windows when you have RAM headroom and want sub-200 ms repeated searches on 1–5 GB logs, native Notepad++ integration, zero-download SSH Linux log browsing, or a caching MCP server for AI agents.</p>
</section>
""",
        },
        # 8. Compare LogExpert
        {
            "lang": "en",
            "route": "/compare/logexpert/",
            "title": "LogRAM vs LogExpert — Windows Log Viewer Compare",
            "description": "Compare LogRAM vs LogExpert on Windows for multi-GB logs: SIMD multi-core search speed, native SSH remote viewing, Notepad++ plugin, CLI & MCP.",
            "jsonld": [software_jsonld(ctx)],
            "body": f"""
<section class="hero">
  <span class="eyebrow">Log Viewer Comparison</span>
  <h1>LogRAM vs LogExpert</h1>
  <p class="lead"><strong>LogExpert</strong> has been a longtime Windows tail viewer with columnizers and highlighting plugins. <strong>LogRAM</strong> focuses on modern multi-GB search throughput, Notepad++ integration, SSH remote Linux logs, and AI/CLI automation.</p>
</section>

<section>
  <h2>Side-by-Side Comparison</h2>
  <div class="table-wrap"><table>
    <thead><tr><th>Dimension</th><th>LogRAM</th><th>LogExpert</th></tr></thead>
    <tbody>
      <tr><td>Search Engine</td><td>.NET 8 byte-level SIMD + multi-core parallel in RAM</td><td>Disk-buffered .NET search</td></tr>
      <tr><td>Multi-GB Repeated Queries</td><td>36.5 ms (1 GB) / 197.7 ms (5 GB) median</td><td>Slower on multi-GB files</td></tr>
      <tr><td>Structured Columnizers</td><td>Plain/text/regex/boolean focus</td><td>Built-in columnizer plugin ecosystem</td></tr>
      <tr><td>Notepad++ Plugin</td><td>Yes (official Plugins Admin)</td><td>No</td></tr>
      <tr><td>SSH Remote Linux Logs</td><td>Built-in zero-download remote indexing</td><td>Requires SFTP/third-party plugins</td></tr>
      <tr><td>CLI &amp; MCP Server</td><td>Yes (shared search engine)</td><td>GUI only</td></tr>
      <tr><td>Installation</td><td>Single portable EXE (no installer)</td><td>Installer / ZIP</td></tr>
    </tbody>
  </table></div>
  <p>Choose <strong>LogExpert</strong> if you rely heavily on custom LogExpert columnizer plugins. Choose <strong>LogRAM</strong> when multi-GB query latency, Notepad++ integration, remote SSH logs, or AI/CLI workflows matter most.</p>
</section>
""",
        },
        # 9. Compare Notepad++
        {
            "lang": "en",
            "route": "/compare/notepad-plus-plus/",
            "title": "LogRAM vs Built-in Notepad++ for Large Log Files",
            "description": "Why standard Notepad++ freezes on multi-GB .log files and how the official LogRAM plugin searches 21M+ lines in 45–72 ms while keeping tabs intact.",
            "jsonld": [software_jsonld(ctx)],
            "body": f"""
<section class="hero">
  <span class="eyebrow">Notepad++ Large Files</span>
  <h1>LogRAM vs Built-in Notepad++</h1>
  <p class="lead">You don't have to leave Notepad++ to inspect multi-gigabyte logs. <strong>LogRAM</strong> complements Notepad++ by handling read-only large <code>.log</code> inspection while keeping Notepad++'s full editor intact for everything else.</p>
</section>

<section>
  <h2>What Changes When You Install the LogRAM Plugin</h2>
  <div class="table-wrap"><table>
    <thead><tr><th>Behavior</th><th>Built-in Notepad++</th><th>Notepad++ + LogRAM Plugin</th></tr></thead>
    <tbody>
      <tr><td>Opening a 3 GB <code>.log</code></td><td>Often hits "File is too big" or freezes UI</td><td>Loads in ~3.7 s; NPP editor stays at 77.5 MiB</td></tr>
      <tr><td>Repeated Search</td><td>Minutes or unresponsive</td><td>45–72 ms across 21.2M lines</td></tr>
      <tr><td>File Editing</td><td>Full Scintilla editor</td><td>Read-only (press <code>Ctrl+Alt+L</code> anytime to switch back)</td></tr>
      <tr><td>SSH Remote Linux Logs</td><td>NppFTP downloads whole file first</td><td>Zero-download in-memory remote Python worker</td></tr>
      <tr><td>Search Results Workflow</td><td>Basic Find Results panel</td><td>Pinned right-side timeline + secondary <code>Ctrl+F</code> find + UTF-8 export</td></tr>
    </tbody>
  </table></div>
  <div class="cta-row">
    <a class="btn btn-primary" href="{href('/notepad-plus-plus/')}">Install via Plugins Admin →</a>
  </div>
</section>
""",
        },
        # 10. Docs
        {
            "lang": "en",
            "route": "/docs/",
            "title": "LogRAM Docs — Shortcuts, CLI, SSH & Architecture",
            "description": f"Quick reference for LogRAM {v}: keyboard shortcuts, in()/notin() search syntax, CLI flags, JSON output, SSH setup & build commands.",
            "jsonld": [software_jsonld(ctx)],
            "body": f"""
<section class="hero">
  <span class="eyebrow">Documentation · v{v}</span>
  <h1>LogRAM Documentation &amp; Quick Reference</h1>
  <p class="lead">Essential syntax, keyboard shortcuts, CLI examples, and architecture references across all four LogRAM entry points.</p>
</section>

<section>
  <h2>Advanced Search Syntax</h2>
  <p>Works identically across Standalone GUI, Notepad++ plugin, and CLI:</p>
  <pre><code>in(error,warning);notin(retry,ignored)</code></pre>
</section>

<section>
  <h2>Keyboard Shortcuts (GUI &amp; Notepad++ Plugin)</h2>
  <div class="table-wrap"><table>
    <thead><tr><th>Shortcut</th><th>Action</th></tr></thead>
    <tbody>
      <tr><td><code>Ctrl+F</code></td><td>Focus search box (or open floating secondary find bar when focused in results)</td></tr>
      <tr><td><code>Ctrl+G</code></td><td>Jump to line number</td></tr>
      <tr><td><code>F3</code> / <code>Shift+F3</code></td><td>Next / previous search match</td></tr>
      <tr><td><code>Ctrl+Alt+L</code></td><td>Toggle LogRAM vs regular editor (Notepad++ plugin)</td></tr>
      <tr><td><code>Esc</code></td><td>Cancel active load/search or close secondary find bar</td></tr>
    </tbody>
  </table></div>
</section>

<section>
  <h2>CLI Reference (<code>LogRAM-cli</code>)</h2>
  <pre><code># OR + AND + NOT with context and JSON output
LogRAM-cli.exe app.log --any error --any warning --all orderId=42 --exclude retry --context 3 --max-count 100 --json

# Count matches in a specific line range
LogRAM-cli.exe app.log timeout --start-line 100000 --end-line 200000 --count-only

# Run built-in benchmark on any local log file
LogRAM-cli.exe --benchmark app.log --repeat 100 --json</code></pre>
</section>

<section>
  <h2>Deep-Dive Repository Docs</h2>
  <ul>
    <li><a href="https://github.com/HBZHSN/LogRAM/blob/master/README.md">Full README (English)</a> · <a href="https://github.com/HBZHSN/LogRAM/blob/master/README.zh-CN.md">简体中文 README</a></li>
    <li><a href="https://github.com/HBZHSN/LogRAM/blob/master/docs/ARCHITECTURE.md">Architecture Overview</a> · <a href="https://github.com/HBZHSN/LogRAM/blob/master/docs/ADR/001-ssh-remote-worker.md">ADR-001 SSH Remote Worker</a> · <a href="https://github.com/HBZHSN/LogRAM/blob/master/docs/ADR/002-notepad-host-worker.md">ADR-002 Notepad++ Host Integration</a></li>
    <li><a href="https://github.com/HBZHSN/LogRAM/blob/master/LogRAM.Npp/VALIDATION.md">Notepad++ 8.9.8.1 Validation Record</a></li>
  </ul>
</section>
""",
        },
        # 11. Download
        {
            "lang": "en",
            "route": "/download/",
            "title": f"Download LogRAM {v} — Windows EXE, Plugin & MCP",
            "description": f"Download LogRAM {v} for Windows: portable x64 GUI, CLI & MCP server, Notepad++ Plugins Admin x64/x86 plugin, with SHA-256 hashes.",
            "jsonld": [software_jsonld(ctx)],
            "body": f"""
<section class="hero">
  <span class="eyebrow">Release v{v} · Windows 10 1809+ · MIT License</span>
  <h1>Download LogRAM v{v}</h1>
  <p class="lead">All standalone executables are portable single-file binaries — no installer required. Notepad++ users can install directly from <strong>Plugins Admin</strong>.</p>
</section>

<section>
  <h2>Standalone GUI, CLI &amp; MCP Server (v{v})</h2>
  <div class="table-wrap"><table>
    <thead><tr><th>Package</th><th>Download</th><th>Runtime</th><th>SHA-256 (prefix)</th></tr></thead>
    <tbody>
      <tr><td><strong>Standalone GUI (Recommended)</strong></td><td><a href="https://github.com/HBZHSN/LogRAM/releases/download/{v}/LogRAM-win-x64.exe">LogRAM-win-x64.exe</a></td><td>Self-contained (.NET 8 included)</td><td><code>841f58e4…d87fc0</code></td></tr>
      <tr><td>Standalone GUI (framework-dependent, ~14 MB)</td><td><a href="https://github.com/HBZHSN/LogRAM/releases/download/{v}/LogRAM-win-x64-fd.exe">LogRAM-win-x64-fd.exe</a></td><td>Requires .NET 8 Desktop Runtime</td><td><code>77b4bd9a…2d98ec</code></td></tr>
      <tr><td>Command-Line Tool (CLI)</td><td><a href="https://github.com/HBZHSN/LogRAM/releases/download/{v}/LogRAM-cli.exe">LogRAM-cli.exe</a></td><td>Self-contained</td><td><code>7ae2f8f1…99bd25</code></td></tr>
      <tr><td>MCP Server for AI Agents</td><td><a href="https://github.com/HBZHSN/LogRAM/releases/download/{v}/LogRAM-mcp.exe">LogRAM-mcp.exe</a></td><td>Self-contained (or NuGet <code>LogRAM.Mcp</code>)</td><td><code>439bc9a7…755624</code></td></tr>
    </tbody>
  </table></div>
</section>

<section>
  <h2>Notepad++ Plugin (npp-{v})</h2>
  <p><strong>Recommended:</strong> Open Notepad++ → <strong>Plugins → Plugins Admin</strong> → search <code>LogRAM</code> → Install.</p>
  <div class="table-wrap"><table>
    <thead><tr><th>Archive</th><th>Download</th><th>Notes</th></tr></thead>
    <tbody>
      <tr><td>Manual x64 (Recommended)</td><td><a href="https://github.com/HBZHSN/LogRAM/releases/download/npp-{v}/LogRAM.Npp-{v}-x64.zip">LogRAM.Npp-{v}-x64.zip</a></td><td>Includes .NET 8 runtime; extract into <code>Notepad++/plugins/</code></td></tr>
      <tr><td>Manual x86 (32-bit NPP)</td><td><a href="https://github.com/HBZHSN/LogRAM/releases/download/npp-{v}/LogRAM.Npp-{v}-x86.zip">LogRAM.Npp-{v}-x86.zip</a></td><td>Includes .NET 8 runtime</td></tr>
      <tr><td>All Plugin Assets &amp; Release Notes</td><td><a href="https://github.com/HBZHSN/LogRAM/releases/tag/npp-{v}">GitHub Release npp-{v}</a></td><td>Includes <code>*-plugin-admin.zip</code></td></tr>
    </tbody>
  </table></div>
</section>

<section>
  <h2>Package Managers &amp; .NET Tool</h2>
  <p>Manifests for WinGet, Scoop, and NuGet MCP Tool are maintained in <a href="https://github.com/HBZHSN/LogRAM/tree/master/packaging"><code>packaging/</code></a> and <a href="https://github.com/HBZHSN/LogRAM/tree/master/LogRAM-mcp"><code>LogRAM-mcp/</code></a>:</p>
  <pre><code># Cross-platform MCP server (.NET Tool)
dotnet tool install -g LogRAM.Mcp

# Or run directly without global install (.NET 10+ SDK)
dnx LogRAM.Mcp@{v} --yes</code></pre>
</section>
""",
        },
    ]
