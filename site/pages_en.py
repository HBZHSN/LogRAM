"""English landing and documentation pages for the LogRAM static site."""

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
        "downloadUrl": f"https://github.com/HBZHSN/LogRAM/releases/tag/{ctx['version']}",
        "codeRepository": "https://github.com/HBZHSN/LogRAM",
        "license": "https://opensource.org/licenses/MIT",
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
        "description": "FAST IS EVERYTHING. Free, open-source multi-GB log viewer for Windows with in-memory SIMD search, live tail, Native/Python SSH remote Linux logs, Notepad++ plugin, CLI, and MCP server for AI agents.",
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


def code_box(code: str, copy_label: str = "Copy") -> str:
    return (
        f'<div class="code-block">'
        f'<button class="copy-btn" type="button">{copy_label}</button>'
        f"<pre><code>{code}</code></pre>"
        f"</div>"
    )


def theme_img(asset_fn, dark_rel: str, light_rel: str, alt: str) -> str:
    return (
        f'<img class="img-dark" src="{asset_fn(dark_rel)}" alt="{alt}" decoding="async" />'
        f'<img class="img-light" src="{asset_fn(light_rel)}" alt="{alt}" decoding="async" />'
    )


def hero_theme_img(asset_fn, dark_rel: str, light_rel: str, alt: str) -> str:
    return (
        f'<img class="img-dark" src="{asset_fn(dark_rel)}" alt="{alt}" />'
        f'<img class="img-light" src="{asset_fn(light_rel)}" alt="{alt}" />'
    )


def build_en_pages(ctx: dict) -> list[dict]:
    href = ctx["href"]
    asset = ctx["asset"]
    v = ctx["version"]
    bench_html = ctx["bench_html_en"]
    agent_rounds = ctx["agent_rounds_en"]
    ssh_bars = ctx["ssh_bars_en"]
    race_json = ctx["race_json"]
    ag = ctx["agent_summary"]

    home_faq = [
        (
            "How can I open a 10 GB log file on Windows?",
            "Download the portable 64-bit LogRAM-win-x64.exe or install the x64 Notepad++ plugin. Ensure free physical RAM is roughly 1.15–1.3× file size (16 GB+ free recommended for 10 GB). After one indexing pass, repeated searches scan RAM across all CPU cores.",
        ),
        (
            "Can Notepad++ open multi-gigabyte log files?",
            "Standard Notepad++ loads files into Scintilla and often stalls on multi-GB logs. The official LogRAM plugin intercepts .log/.LOG loading into an isolated x64 worker while keeping Notepad++ at 77.5 MiB working set in 3.06 GB validation.",
        ),
        (
            "How does LogRAM speed up AI coding agents?",
            "LogRAM-mcp loads a local or ssh:// log once into RAM and serves bounded search_log (27 ms on 1 GB, 85.7 ms on 5 GB) and read_log (0.15 ms) calls. In a 10-round paired Darwin 180B test, tool time was 12.7× faster with 23% fewer tokens.",
        ),
        (
            "What is the RAM trade-off?",
            "Local logs and Native SSH hold raw bytes plus an 8-byte-per-line index in memory (~1.15–1.3× file size). LogRAM is read-only and optimized for repeated searches; for low-RAM one-shot scans or macOS/Linux GUIs, prefer ripgrep or klogg.",
        ),
    ]

    dl_icon = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v12m0 0-4-4m4 4 4-4M4 19h16"/></svg>'
    gh_icon = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2C6.48 2 2 6.58 2 12.26c0 4.54 2.87 8.39 6.84 9.75.5.09.68-.22.68-.49 0-.24-.01-1.04-.01-1.88-2.78.62-3.37-1.21-3.37-1.21-.45-1.18-1.11-1.49-1.11-1.49-.91-.64.07-.63.07-.63 1 .07 1.53 1.06 1.53 1.06.89 1.56 2.34 1.11 2.91.85.09-.66.35-1.11.63-1.37-2.22-.26-4.56-1.14-4.56-5.08 0-1.12.39-2.04 1.03-2.76-.1-.26-.45-1.3.1-2.71 0 0 .84-.28 2.75 1.05A9.38 9.38 0 0 1 12 6.84c.85 0 1.71.12 2.51.35 1.91-1.33 2.75-1.05 2.75-1.05.55 1.41.2 2.45.1 2.71.64.72 1.03 1.64 1.03 2.76 0 3.95-2.34 4.82-4.57 5.07.36.32.68.94.68 1.9 0 1.37-.01 2.48-.01 2.82 0 .27.18.59.69.49A10.26 10.26 0 0 0 22 12.26C22 6.58 17.52 2 12 2Z"/></svg>'
    play_icon = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M8 5.14v14l11-7-11-7z"/></svg>'

    return [
        # 1. Home
        {
            "lang": "en",
            "route": "/",
            "full_bleed": True,
            "title": "LogRAM — Fast Large Log File Viewer for Windows",
            "description": "FAST IS EVERYTHING. Open-source multi-GB in-memory SIMD log viewer for Windows — 36.4 GB/s search, Notepad++ plugin, SSH remote Linux, CLI & AI MCP.",
            "jsonld": [software_jsonld(ctx), faq_jsonld(home_faq)],
            "body": f"""
<section class="home-hero">
  <div class="container">
    <a class="release-pill" href="{href('/download/')}">
      <span class="pill-dot"></span>
      <span>v{v} · Windows 10/11 · Open Source MIT</span>
    </a>
    <h1 class="hero-slogan">FAST IS EVERYTHING</h1>
    <p class="hero-sub"><strong>Multi-GB in-memory SIMD log viewer for Windows.</strong> Load once, search at <strong>36.4 GB/s</strong> — across standalone GUI, Notepad++, SSH Linux, CLI, and AI agents.</p>
    <div class="hero-actions">
      <a class="btn btn-primary" href="{href('/download/')}">{dl_icon} Download v{v}</a>
      <a class="btn btn-ghost" href="https://github.com/HBZHSN/LogRAM">{gh_icon} GitHub</a>
    </div>
    <p class="hero-meta">Free portable x64 binary · Also on <a href="{href('/notepad-plus-plus/')}">Notepad++ Plugins Admin</a></p>

    <div class="product-stage" data-tabs>
      <div class="stage-toolbar">
        <div class="seg-control" role="tablist" aria-label="Product interface preview">
          <button class="seg-btn active" type="button" role="tab" aria-selected="true" data-tab-target="gui">Standalone GUI</button>
          <button class="seg-btn" type="button" role="tab" aria-selected="false" data-tab-target="npp">Notepad++ Plugin</button>
        </div>
        <span class="stage-caption">Real UI · Auto dark / light</span>
      </div>
      <div class="stage-frame">
        <div class="stage-panel active" data-tab-panel="gui">
          {hero_theme_img(asset, 'images/gui-dark.png', 'images/gui-light.png', 'LogRAM standalone Windows GUI showing source context and instant search results')}
        </div>
        <div class="stage-panel" data-tab-panel="npp">
          {theme_img(asset, 'images/npp-dark.png', 'images/npp-light.png', 'LogRAM Notepad++ plugin workspace embedded inside Notepad++')}
        </div>
      </div>
    </div>

    <div class="telemetry-strip">
      <div class="telemetry-item">
        <div class="telemetry-val">36.4 <span>GB/s</span></div>
        <div class="telemetry-lbl">1 GB repeated search throughput</div>
      </div>
      <div class="telemetry-item">
        <div class="telemetry-val">36.5 <span>ms</span></div>
        <div class="telemetry-lbl">1 GB median query across 8.6M lines</div>
      </div>
      <div class="telemetry-item">
        <div class="telemetry-val">13.3<span>×</span></div>
        <div class="telemetry-lbl">Faster on 5 GB (100 queries vs ripgrep)</div>
      </div>
      <div class="telemetry-item">
        <div class="telemetry-val">12.7<span>×</span></div>
        <div class="telemetry-lbl">Faster AI agent tool calls via MCP</div>
      </div>
    </div>
  </div>
</section>

<section class="band">
  <div class="container">
    <div class="section-head">
      <div>
        <span class="eyebrow">Measured Performance</span>
        <h2 class="section-title">Don't read it. Watch it.</h2>
        <p class="section-sub">Load the file into RAM once. Every follow-up search scans memory across CPU cores with SIMD instead of re-reading gigabytes.</p>
      </div>
      <a class="link-arrow" href="{href('/benchmarks/')}">Full benchmarks &amp; scripts →</a>
    </div>

    <div id="speed-race" class="race-arena" data-default-size="1 GB">
      <script id="race-data" type="application/json">{race_json}</script>
      <div class="race-top">
        <div class="race-controls">
          <div class="seg-control" role="group" aria-label="Log file size">
            <button class="seg-btn" type="button" data-race-size="100 MB">100 MB</button>
            <button class="seg-btn active" type="button" data-race-size="1 GB">1 GB</button>
            <button class="seg-btn" type="button" data-race-size="5 GB">5 GB</button>
          </div>
          <span class="race-status" data-race-status>1 GB · 8,620,675 lines · 100 queries (incl. 1× load)</span>
        </div>
        <button class="btn btn-accent btn-sm" type="button" data-race-replay>{play_icon} Replay 100-Query Race</button>
      </div>

      <div class="race-lanes">
        <div class="race-lane race-lane-logram">
          <div class="lane-head">
            <div class="lane-name">
              <span>LogRAM</span>
              <span class="lane-tag">In-memory SIMD · measured</span>
              <span class="lane-tag lane-tag-win" data-race-tag="logram">12.8× faster</span>
            </div>
            <div class="lane-time" data-race-time="logram">3.40 s</div>
          </div>
          <div class="race-track">
            <div class="race-bar race-bar-logram" data-race-bar="logram" style="width:7.8%"></div>
          </div>
        </div>

        <div class="race-lane">
          <div class="lane-head">
            <div class="lane-name">
              <span>ripgrep 15.2.0</span>
              <span class="lane-tag">Streaming CLI · extrapolated from 10 runs</span>
            </div>
            <div class="lane-time lane-time-muted" data-race-time="rg">~43.38 s</div>
          </div>
          <div class="race-track">
            <div class="race-bar race-bar-rg" data-race-bar="rg" style="width:100%"></div>
          </div>
        </div>
      </div>

      <div class="race-metrics">
        <div class="race-metric">
          <div class="race-metric-val" data-m="load">653.3 ms</div>
          <div class="race-metric-lbl">Initial Load + Index</div>
        </div>
        <div class="race-metric">
          <div class="race-metric-val accent" data-m="median">36.5 ms</div>
          <div class="race-metric-lbl">100× Query Median</div>
        </div>
        <div class="race-metric">
          <div class="race-metric-val emerald" data-m="throughput">36.4 GB/s</div>
          <div class="race-metric-lbl">100× Mean Throughput</div>
        </div>
        <div class="race-metric">
          <div class="race-metric-val" data-m="rss">1.14 GiB</div>
          <div class="race-metric-lbl">Working Set RAM</div>
        </div>
      </div>
      <p class="disclosure-note">Measured on Windows 11 · Intel Core Ultra 7 270K Plus (24C) · 63.4 GiB RAM · warm OS page cache · exact match counts cross-verified. Streaming tools like <code>ripgrep</code> remain faster for single one-shot scans; LogRAM trades RAM (~1.15–1.3× file size) for instant repeated queries.</p>
    </div>
  </div>
</section>

<section class="band">
  <div class="container">
    <div class="section-head">
      <div>
        <span class="eyebrow">Built for AI Agents</span>
        <h2 class="section-title">{ag['paired_median_ratio']:.1f}× faster tool calls. 23% fewer tokens.</h2>
        <p class="section-sub">Stop wasting agent turns re-grepping gigabytes or overflowing context windows. Cache local or <code>ssh://</code> logs in RAM via stdio MCP.</p>
      </div>
      <a class="link-arrow" href="{href('/mcp/')}">Connect Claude / Cursor / Codex →</a>
    </div>

    <div class="agent-grid">
      <div class="chart-panel">
        {theme_img(asset, 'images/charts/bench-agent-en-dark.svg', 'images/charts/bench-agent-en-light.svg', 'AI Agent 10-round paired benchmark chart comparing LogRAM MCP vs shell search')}
      </div>
      <div class="protocol-card">
        <div>
          <div class="proto-header">
            <span>LogRAM-mcp · stdio JSON-RPC</span>
            <span class="proto-badge">readOnlyHint: true</span>
          </div>
          <div class="proto-calls" style="margin-top:14px">
            <div class="proto-call">
              <div><span class="proto-fn">search_log</span>(<span class="proto-arg">"ssh://prod/var/log/app.log"</span>, query=<span class="proto-arg">"REJECTED"</span>)</div>
              <div class="proto-res"><span>cacheHit: true · 4,310 hits (top 20)</span><span>27.0 ms (1 GB)</span></div>
            </div>
            <div class="proto-call">
              <div><span class="proto-fn">read_log</span>(<span class="proto-arg">"app.log"</span>, start_line=<span class="proto-arg">48210</span>, lines=<span class="proto-arg">50</span>)</div>
              <div class="proto-res"><span>Bounded context · zero overflow</span><span>0.15 ms (5 GB)</span></div>
            </div>
            <div class="proto-call">
              <div><span class="proto-fn">close_log</span>(<span class="proto-arg">"app.log"</span>)</div>
              <div class="proto-res"><span>Frees RAM &amp; SSH worker immediately</span><span>clean exit</span></div>
            </div>
          </div>
        </div>
        {code_box('{\n  "mcpServers": {\n    "logram": {\n      "command": "C:\\\\path\\\\to\\\\LogRAM-mcp.exe"\n    }\n  }\n}')}
      </div>
    </div>
  </div>
</section>

<section class="band">
  <div class="container">
    <div class="section-head">
      <div>
        <span class="eyebrow">Core Architecture</span>
        <h2 class="section-title">Built for real production incidents.</h2>
      </div>
    </div>

    <div class="bento-grid">
      <div class="bento-card bento-wide">
        <div>
          <span class="eyebrow">Multi-GB Local Engine</span>
          <h3>Search, filter, and pin timelines without lag</h3>
          <p>Chunked raw bytes + 8 B/line offset index + virtualized rendering. Handles multi-gigabyte UTF-8 and GBK logs smoothly.</p>
          <ul class="check-list">
            <li><strong>Byte-fast Unicode &amp; Chinese</strong> — ~24 ms case-insensitive search on 2.2M Chinese lines</li>
            <li><strong>Boolean queries</strong> — arbitrary-character <code>in(...);notin(...)</code>, regex, and <code>Ctrl+F</code> secondary find</li>
            <li><strong>Synchronized 3-pane pinning</strong> — click any line number in source or results to build a chronological timeline</li>
            <li><strong>Live Tail &amp; cross-page selection</strong> — follow appended logs and drag-select across pages</li>
          </ul>
          <div style="margin-top:20px"><a class="link-arrow" href="{href('/large-log-viewer/')}">Explore large-log workflow →</a></div>
        </div>
        <div class="ui-mini" aria-label="LogRAM query and pinned timeline preview">
          <div class="ui-mini-bar">
            <span class="ui-query-expr">in(error,timeout);notin(retry)</span>
            <span class="ui-query-stat">36.5 ms · 4,310 hits · 3 pinned</span>
          </div>
          <div class="ui-mini-rows">
            <div class="ui-line pinned"><span class="ui-ln">104,812</span><span>09:30:06.120 [<span class="ui-err">ERROR</span>] orderId=94821 <span class="ui-hit">timeout</span> waiting upstream</span></div>
            <div class="ui-line"><span class="ui-ln">104,819</span><span>09:30:06.185 [WARN ] circuit-breaker half-open on gw-02</span></div>
            <div class="ui-line pinned"><span class="ui-ln">104,901</span><span>09:30:07.004 [<span class="ui-err">ERROR</span>] orderId=94821 <span class="ui-hit">error</span> gateway 504</span></div>
            <div class="ui-line pinned"><span class="ui-ln">105,044</span><span>09:30:08.412 [<span class="ui-err">ERROR</span>] failover completed · worker-3 active</span></div>
          </div>
        </div>
      </div>

      <div class="bento-card">
        <div>
          <span class="eyebrow">SSH Remote Linux</span>
          <h3>Zero-download remote logs</h3>
          <p>Reuses <code>~/.ssh/config</code> and system <code>ssh.exe</code>. Defaults to a bundled <strong>Native AOT</strong> Linux x64/arm64 worker with automatic <strong>Python 3.7+</strong> fallback — only viewport &amp; matches cross the wire.</p>
          <div class="pipeline" style="margin-top:16px">
            <span class="pipe-node">Windows</span>
            <span class="pipe-arrow">── ssh.exe ──▶</span>
            <span class="pipe-node brand">Linux Native AOT</span>
            <span class="pipe-arrow">/ Python</span>
          </div>
          <div class="mini-bars">
            {ssh_bars}
          </div>
          <p class="disclosure-note">Measured on 514.7 MiB Linux log (WSL2, warm cache, 183 hits). SHA-256 cached · 20% / 64 MiB cgroup memory reserve.</p>
        </div>
        <a class="link-arrow" href="{href('/ssh-log-viewer/')}">SSH architecture &amp; guardrails →</a>
      </div>

      <div class="bento-card">
        <div>
          <span class="eyebrow">Notepad++ Host Isolation</span>
          <h3>Open 3 GB inside Notepad++</h3>
          <p>Listed in official <strong>Plugins Admin</strong>. Intercepts <code>.log</code> / <code>.LOG</code> into an isolated background worker so Notepad++ never freezes. Press <code>Ctrl+Alt+L</code> to switch editors anytime.</p>
          <div class="mini-bars" style="margin-top:18px">
            <div class="mini-bar-row">
              <div class="mini-bar-head"><span>Notepad++ Host Process <span class="pill-win">105 B buffer</span></span><strong class="mono">77.5 MiB</strong></div>
              <div class="bar-track"><div class="bar-fill bar-fill-emerald" style="width:2.5%"></div></div>
            </div>
            <div class="mini-bar-row">
              <div class="mini-bar-head"><span>LogRAM Worker (3.06 GB · 21.2M lines)</span><strong class="mono">3,514.8 MiB</strong></div>
              <div class="bar-track"><div class="bar-fill bar-fill-brand" style="width:100%"></div></div>
            </div>
          </div>
          <div class="pill-row">
            <span class="meta-pill">3.67 s load</span>
            <span class="meta-pill">45–72 ms search</span>
            <span class="meta-pill">x64 &amp; x86</span>
          </div>
        </div>
        <a class="link-arrow" href="{href('/notepad-plus-plus/')}">Install Notepad++ plugin →</a>
      </div>
    </div>
  </div>
</section>

<section class="band">
  <div class="container">
    <div class="section-head">
      <div>
        <span class="eyebrow">Four Entry Points</span>
        <h2 class="section-title">One search engine, everywhere you debug.</h2>
      </div>
    </div>

    <div class="modes-shell" data-tabs>
      <div class="modes-tabs" role="tablist" aria-label="LogRAM entry points">
        <button class="mode-tab active" type="button" role="tab" aria-selected="true" data-tab-target="m-gui">Standalone GUI</button>
        <button class="mode-tab" type="button" role="tab" aria-selected="false" data-tab-target="m-npp">Notepad++ Plugin</button>
        <button class="mode-tab" type="button" role="tab" aria-selected="false" data-tab-target="m-cli">CLI</button>
        <button class="mode-tab" type="button" role="tab" aria-selected="false" data-tab-target="m-mcp">MCP Server</button>
      </div>

      <div class="mode-panel active" data-tab-panel="m-gui">
        <div>
          <h3>Portable Windows Desktop</h3>
          <p>Zero installer single-file EXE. Multi-tab browsing, pinned timelines, SSH remote Linux, dark/light themes, and live tail.</p>
          <div class="mode-actions">
            <a class="btn btn-primary btn-sm" href="https://github.com/HBZHSN/LogRAM/releases/download/{v}/LogRAM-win-x64.exe">{dl_icon} LogRAM-win-x64.exe</a>
            <a class="link-arrow" href="{href('/download/')}">All downloads →</a>
          </div>
        </div>
        {code_box('# Open any multi-GB log directly:\nLogRAM-win-x64.exe C:\\logs\\production.log')}
      </div>

      <div class="mode-panel" data-tab-panel="m-npp">
        <div>
          <h3>Official Notepad++ Plugin</h3>
          <p>Keep your Notepad++ tabs, shortcuts, and encoding menu while offloading multi-GB <code>.log</code> files to LogRAM's SIMD worker.</p>
          <div class="mode-actions">
            <a class="btn btn-primary btn-sm" href="{href('/notepad-plus-plus/')}">Install Guide</a>
            <a class="link-arrow" href="https://github.com/HBZHSN/LogRAM/releases/tag/{v}">Manual x64 / x86 ZIP →</a>
          </div>
        </div>
        {code_box('Notepad++ → Plugins → Plugins Admin...\nSearch "LogRAM" → Check → Install\n# Press Ctrl+Alt+L anytime to toggle regular editor')}
      </div>

      <div class="mode-panel" data-tab-panel="m-cli">
        <div>
          <h3>Scriptable Terminal &amp; JSON</h3>
          <p>Same OR/AND/NOT, regex, line ranges, context lines, and built-in benchmarking in a single portable CLI binary.</p>
          <div class="mode-actions">
            <a class="btn btn-primary btn-sm" href="https://github.com/HBZHSN/LogRAM/releases/download/{v}/LogRAM-cli.exe">{dl_icon} LogRAM-cli.exe</a>
            <a class="link-arrow" href="{href('/docs/')}">CLI reference →</a>
          </div>
        </div>
        {code_box('LogRAM-cli.exe app.log --any error --any warning --all orderId=42 --exclude retry --context 3 --json')}
      </div>

      <div class="mode-panel" data-tab-panel="m-mcp">
        <div>
          <h3>Caching MCP for AI Agents</h3>
          <p>Read-only stdio server for Claude, Cursor, Codex, VS Code, and OpenCode. Supports both local paths and <code>ssh://host/path</code>.</p>
          <div class="mode-actions">
            <a class="btn btn-primary btn-sm" href="https://github.com/HBZHSN/LogRAM/releases/download/{v}/LogRAM-mcp.exe">{dl_icon} LogRAM-mcp.exe</a>
            <a class="link-arrow" href="{href('/mcp/')}">MCP setup →</a>
          </div>
        </div>
        {code_box('{\n  "mcpServers": {\n    "logram": {\n      "command": "C:\\\\path\\\\to\\\\LogRAM-mcp.exe"\n    }\n  }\n}')}
      </div>
    </div>
  </div>
</section>

<section class="band">
  <div class="container">
    <div class="section-head">
      <div>
        <span class="eyebrow">Quick Answers</span>
        <h2 class="section-title">Honest engineering boundaries.</h2>
      </div>
      <a class="link-arrow" href="{href('/compare/klogg/')}">Compare with klogg &amp; LogExpert →</a>
    </div>
    <div class="faq-list">
      {''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in home_faq)}
    </div>
  </div>
</section>

<section class="closing-cta">
  <div class="container">
    <h2>FAST IS EVERYTHING</h2>
    <p>Free, open-source, zero installer. Inspect gigabytes of logs at memory speed.</p>
    <div class="hero-actions">
      <a class="btn btn-primary" href="{href('/download/')}">{dl_icon} Download LogRAM v{v}</a>
      <a class="btn btn-ghost" href="{href('/benchmarks/')}">View Benchmarks</a>
    </div>
    <div class="closing-links">
      <a href="{href('/compare/klogg/')}">vs klogg</a>
      <span>·</span>
      <a href="{href('/compare/logexpert/')}">vs LogExpert</a>
      <span>·</span>
      <a href="{href('/compare/notepad-plus-plus/')}">vs Notepad++</a>
      <span>·</span>
      <a href="{href('/docs/')}">Documentation</a>
    </div>
  </div>
</section>
""",
        },
        # 2. Large Log Viewer
        {
            "lang": "en",
            "route": "/large-log-viewer/",
            "title": "Large Log File Viewer for Windows (Multi-GB) — LogRAM",
            "description": "Open and search multi-GB log files on Windows without lag. In-memory SIMD search, Unicode speed, pinned timelines, Ctrl+F secondary find & live tail.",
            "jsonld": [software_jsonld(ctx)],
            "body": f"""
<section class="page-hero">
  <span class="eyebrow">Multi-GB Windows Log Viewer</span>
  <h1>Search multi-GB logs without freezing Windows</h1>
  <p class="lead">Ordinary editors copy gigabytes into rich editing buffers and lock up. <strong>LogRAM</strong> stores raw UTF-8/GBK bytes in chunked memory with an 8-byte-per-line offset index and renders only visible viewport rows.</p>
  <div class="cta-row">
    <a class="btn btn-primary" href="{href('/download/')}">Download LogRAM-win-x64.exe</a>
    <a class="btn btn-ghost" href="{href('/benchmarks/')}">See 100 MB / 1 GB / 5 GB Benchmarks</a>
  </div>
</section>

<section class="sub-section">
  <h2>Designed for repeated interactive investigation</h2>
  <div class="card-grid">
    <div class="card"><h3>36.4 GB/s SIMD + Multi-Core</h3><p>After a 0.65 s load on 1 GB (2.97 s on 5 GB), follow-up searches scan memory across all CPU cores in 36.5 ms (1 GB) to 197.7 ms (5 GB).</p></div>
    <div class="card"><h3>Fast Unicode &amp; Chinese Search</h3><p>Caseless scripts (Chinese, emoji, numbers) and mixed queries run byte-level fast search (~24 ms on 2.2M Chinese lines) with exact decode verification where needed.</p></div>
    <div class="card"><h3>Synchronized 3-Pane Pinning</h3><p>Click any line number in search results or the source pane (or right-click) to pin events into a chronological right-hand timeline that persists across searches.</p></div>
    <div class="card"><h3>Secondary Ctrl+F &amp; Boolean Queries</h3><p>Use arbitrary-character <code>in(...);notin(...)</code> with escaping, regex, VS Code-style floating <code>Ctrl+F</code> inside results, cross-page drag selection, and Live Tail.</p></div>
  </div>
  <div class="shot-grid">
    <figure>{theme_img(asset, 'images/gui-dark.png', 'images/gui-light.png', 'LogRAM standalone Windows GUI')}<figcaption>Standalone Windows GUI — adapts automatically to dark and light themes.</figcaption></figure>
  </div>
</section>

<section class="sub-section">
  <h2>Memory requirements &amp; trade-offs</h2>
  <div class="callout">LogRAM checks available physical RAM before loading a local file. Expect total working set around <strong>1.15–1.3× file size</strong> (raw bytes + 8 bytes per line; 5 GB / 43.1M lines used 5.56 GiB). Use the 64-bit build on machines with sufficient RAM, or enable auto-unload on window inactivity in Settings.</div>
</section>
""",
        },
        # 3. Notepad++ Plugin
        {
            "lang": "en",
            "route": "/notepad-plus-plus/",
            "title": "Notepad++ Large Log File Plugin (Official) — LogRAM",
            "description": f"Open multi-GB .log files in Notepad++ without freezing. Official Plugins Admin plugin (v{v}) with SIMD search, SSH Native/Python logs & live tail.",
            "jsonld": [
                software_jsonld(ctx),
                faq_jsonld([
                    ("How do I install LogRAM in Notepad++?", "Open Notepad++ 8.9.8.1+, go to Plugins -> Plugins Admin, search LogRAM, check it, and click Install. Self-contained x64 and x86 manual ZIPs are also included in the unified GitHub Release."),
                    ("Does LogRAM modify my .log files?", "No. LogRAM is strictly read-only. Notepad++ holds only a 105-byte read-only placeholder while LogRAM loads the real file in its isolated worker process."),
                ]),
            ],
            "body": f"""
<section class="page-hero">
  <span class="eyebrow">Official Notepad++ Plugins Admin · Isolated Worker</span>
  <h1>Open multi-GB logs inside Notepad++ without freezing</h1>
  <p class="lead"><strong>LogRAM for Notepad++</strong> intercepts <code>.log</code> / <code>.LOG</code> loading before Scintilla allocates memory. Keep your tabs, recent files, encoding menu, and theme while searching gigabytes in milliseconds.</p>
  <div class="cta-row">
    <a class="btn btn-primary" href="https://github.com/HBZHSN/LogRAM/releases/tag/{v}">Download Plugin v{v} (x64 / x86)</a>
    <a class="btn btn-ghost" href="{href('/compare/notepad-plus-plus/')}">Compare vs Built-in Notepad++</a>
  </div>
  <div class="stats-grid">
    <div class="stat-card"><div class="stat-value">77.5 MiB</div><div class="stat-label">Notepad++ host working set on 3.06 GB log</div></div>
    <div class="stat-card"><div class="stat-value">45–72 ms</div><div class="stat-label">Search across 21.2M real log lines</div></div>
    <div class="stat-card"><div class="stat-value">105 B</div><div class="stat-label">Read-only placeholder in Notepad++ buffer</div></div>
    <div class="stat-card"><div class="stat-value">Ctrl+Alt+L</div><div class="stat-label">Switch back to regular editor anytime</div></div>
  </div>
</section>

<section class="sub-section">
  <h2>Install via Official Plugins Admin (Recommended)</h2>
  <ol>
    <li>Open <strong>Notepad++ 8.9.8.1 or later</strong> (x64 strongly recommended for multi-GB logs).</li>
    <li>Go to <strong>Plugins → Plugins Admin...</strong></li>
    <li>Search <strong><code>LogRAM</code></strong>, check the box, and click <strong>Install</strong>.</li>
    <li>Open any <code>.log</code> or <code>.LOG</code> file normally — LogRAM activates its two-pane source/results workspace automatically.</li>
  </ol>
  <p>Listed in official <code>nppPluginList</code> (<a href="https://github.com/notepad-plus-plus/nppPluginList/pull/1220">PR #1220</a> &amp; <a href="https://github.com/notepad-plus-plus/nppPluginList/pull/1301">PR #1301</a> merged; <a href="https://github.com/notepad-plus-plus/nppPluginList/pull/1329">PR #1329</a> submitted for {v}). To install v{v} immediately before your local plugin list refreshes, extract the self-contained ZIP from <a href="https://github.com/HBZHSN/LogRAM/releases/tag/{v}">GitHub Releases</a> into <code>Notepad++/plugins/</code> (includes .NET 8 runtime).</p>
  <div class="shot-grid">
    <figure><img src="{asset('images/npp-light.png')}" alt="LogRAM Notepad++ plugin light mode" loading="lazy" /><figcaption>Notepad++ plugin (light mode): two-pane workspace and grouped toolbar.</figcaption></figure>
    <figure><img src="{asset('images/npp-dark.png')}" alt="LogRAM Notepad++ plugin dark mode" loading="lazy" /><figcaption>Notepad++ plugin (dark mode): follows Notepad++ theme and language automatically.</figcaption></figure>
  </div>
</section>

<section class="sub-section">
  <h2>Full v{v} parity inside Notepad++</h2>
  <ul>
    <li><strong>Same search engine</strong>: Plain text, Unicode/Chinese byte-fast search, regex, and arbitrary-character <code>in(...);notin(...)</code> advanced dialog.</li>
    <li><strong>Investigation workflow</strong>: Synchronized line pinning from source or results, floating <code>Ctrl+F</code> secondary find, UTF-8 / GB2312 menu sync, live tail, and export.</li>
    <li><strong>SSH remote Linux logs</strong>: Open via toolbar <strong>SSH</strong> or <code>Plugins → LogRAM → Open SSH log...</code> with Native AOT (default) and Python fallback.</li>
  </ul>
</section>
""",
        },
        # 4. SSH Remote Log Viewer
        {
            "lang": "en",
            "route": "/ssh-log-viewer/",
            "title": "SSH Remote Linux Log Viewer for Windows — LogRAM",
            "description": "Browse, search, and live-tail multi-GB Linux logs over SSH without downloading files. Bundled Native AOT worker + Python fallback, GUI, NPP & MCP.",
            "jsonld": [software_jsonld(ctx)],
            "body": f"""
<section class="page-hero">
  <span class="eyebrow">Native AOT (Default) + Python Auto-Fallback · GUI, Notepad++ &amp; MCP</span>
  <h1>Search remote Linux logs over SSH — without downloading them</h1>
  <p class="lead">Stop waiting on SCP or SFTP transfers just to grep a production incident. <strong>LogRAM</strong> connects over your existing Windows OpenSSH config and runs indexing, SIMD search, and live tail directly on the Linux host.</p>
  <div class="cta-row">
    <a class="btn btn-primary" href="{href('/download/')}">Download LogRAM v{v}</a>
    <a class="btn btn-ghost" href="https://github.com/HBZHSN/LogRAM/blob/master/docs/ADR/001-ssh-remote-worker.md">Read SSH Architecture ADR</a>
  </div>
</section>

<section class="sub-section">
  <h2>Native AOT vs Python Remote Worker (Measured on 514.7 MiB Linux Log)</h2>
  <p>By default, LogRAM deploys its bundled <strong>Linux Native AOT worker</strong> (x64 &amp; arm64) built from the exact same C# SIMD engine. If Native is unavailable for the host's architecture or glibc, that session automatically falls back to the <strong>Python 3.7+ worker</strong> (status bar shows the active backend and remote version).</p>
  <div class="bento-card" style="max-width:720px;margin:18px 0">
    <div class="mini-bars">
      {ssh_bars}
    </div>
    <p class="disclosure-note">WSL2 Linux on Core Ultra 7 270K Plus · 514.7 MiB synthetic ASCII log · warm OS cache · 183 exact hits · median of 6 warm queries (stdio round-trip). Open time: Native AOT 401.6 ms · Optimized Python 635.3 ms · Legacy Python 1,418.7 ms.</p>
  </div>
</section>

<section class="sub-section">
  <h2>How it works</h2>
  <ol>
    <li>Reads hosts automatically from <code>%USERPROFILE%\\.ssh\\config</code> (including explicit aliases in <code>Include</code> files), honoring port, user, <code>IdentityFile</code>, <code>ProxyJump</code>, and <code>ProxyCommand</code> via system <code>ssh.exe</code>.</li>
    <li>Caches the selected worker under remote <code>~/.cache/logram-ssh/</code>, verifying SHA-256 and version on every connection and uploading only when missing or updated (atomic replacement with <code>flock</code>).</li>
    <li>Filter remote paths as you type (e.g. <code>/var/log/a</code> lists matching entries after a 250 ms pause) or pass <code>ssh://host-alias/var/log/app.log</code> directly to <code>LogRAM-mcp</code>.</li>
    <li>Only requested viewport pages and bounded match batches cross the network; full file bytes stay on Linux.</li>
  </ol>
</section>

<section class="sub-section">
  <h2>Production memory &amp; transfer guardrails</h2>
  <div class="table-wrap"><table>
    <thead><tr><th>Guardrail</th><th>Behavior</th></tr></thead>
    <tbody>
      <tr><td>Remote Memory Budget</td><td>Enforces both Linux host RAM and cgroup v1/v2 container limits, reserving at least <strong>20% of available memory or 64 MiB</strong> (whichever is larger).</td></tr>
      <tr><td>Full-Count Scrollbar &amp; Paging</td><td>Reports full match count; scrollbar spans all matches. Dragging to the bottom or scrolling past loaded rows automatically fetches successive batches of up to <strong>~10 MiB</strong>.</td></tr>
      <tr><td>Secondary <code>Ctrl+F</code> "All"</td><td>Clicking <strong>All</strong> in secondary find automatically loads remaining remote batches (cancellable) before filtering.</td></tr>
      <tr><td>Per-Line &amp; Telemetry Limits</td><td>Lines cap at <strong>16 KiB</strong> (marked when truncated); directory listings cap at 1,000 entries. Footer refreshes remote free RAM and worker RSS every 2 s while idle.</td></tr>
      <tr><td>Clean Session Lifecycle</td><td>Closing a tab (or MCP <code>close_log</code>) terminates its SSH worker and frees remote memory immediately.</td></tr>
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
            "description": "Read-only in-memory SIMD MCP server for Claude, Codex, Cursor & VS Code. 12.7× faster AI agent tool calls, 23% fewer tokens, local & ssh:// logs.",
            "jsonld": [
                software_jsonld(ctx),
                faq_jsonld([
                    ("Why use LogRAM-mcp instead of shell grep for AI agents?", "Multi-GB logs force repeated full-file scans and risk context overflow. LogRAM-mcp loads a log into RAM once and answers cached searches in 27 ms (1 GB) to 85.7 ms (5 GB), achieving 12.7× faster tool time and 23% fewer tokens in paired 10-round testing."),
                    ("Can LogRAM-mcp inspect remote Linux logs over SSH?", "Yes. Pass ssh://host-alias/var/log/app.log as the path parameter. LogRAM-mcp reuses your local OpenSSH config, defaults to Native AOT with automatic Python fallback, and supports LOGRAM_SSH_BACKEND=python."),
                ]),
            ],
            "body": f"""
<section class="page-hero">
  <span class="eyebrow">Model Context Protocol · Local &amp; SSH Remote Logs</span>
  <h1>MCP server built for multi-GB log analysis</h1>
  <p class="lead"><strong>LogRAM-mcp</strong> gives Claude, Codex, Cursor, Windsurf, VS Code, and OpenCode millisecond search and bounded line inspection over multi-gigabyte local or <code>ssh://</code> logs — without blowing up context windows.</p>
  <div class="stats-grid">
    <div class="stat-card"><div class="stat-value">{ag['paired_median_ratio']:.1f}×</div><div class="stat-label">Faster agent tool time (10/10 rounds won)</div></div>
    <div class="stat-card"><div class="stat-value">−23.3%</div><div class="stat-label">Fewer fresh tokens (4.33M vs 5.65M)</div></div>
    <div class="stat-card"><div class="stat-value">27.0 ms</div><div class="stat-label">Cached <code>search_log</code> on 1 GB (85.7 ms on 5 GB)</div></div>
    <div class="stat-card"><div class="stat-value">0.15 ms</div><div class="stat-label">Cached <code>read_log</code> (50 lines) on 5 GB</div></div>
  </div>
</section>

<section class="sub-section">
  <h2>Paired AI Agent Benchmark (Darwin 180B, 10 Rounds)</h2>
  <div class="chart-panel" style="margin:18px 0">
    {theme_img(asset, 'images/charts/bench-agent-en-dark.svg', 'images/charts/bench-agent-en-light.svg', 'AI Agent 10-round paired benchmark comparing LogRAM MCP vs shell search')}
  </div>
  <p>Across 10 paired rounds on a real 1.43 GB (9.78M-line) log, LogRAM MCP cut median tool execution time from <strong>58.01 s to 5.02 s</strong> while reducing total tokens by <strong>23.3%</strong> and modeled cost by <strong>24.5%</strong> (¥3.76 vs ¥4.98). <a href="{href('/benchmarks/')}">Inspect full per-round data →</a></p>
</section>

<section class="sub-section">
  <h2>Four Read-Only Tools (Local + <code>ssh://</code>)</h2>
  <div class="table-wrap"><table>
    <thead><tr><th>Tool</th><th>Purpose</th></tr></thead>
    <tbody>
      <tr><td><code>search_log</code></td><td>Search local files or <code>ssh://host/path</code> with plain text, regex, <code>include_any</code> (OR), <code>include_all</code> (AND), <code>exclude</code> (NOT), line ranges, context lines, <code>max_results</code>, and <code>refresh</code>.</td></tr>
      <tr><td><code>read_log</code></td><td>Read 1–2,000 bounded lines starting at any line number directly from RAM cache or active SSH session.</td></tr>
      <tr><td><code>list_open_logs</code></td><td>Inspect cached paths, line counts, active <code>sshBackend</code> / <code>sshWorkerVersion</code>, and memory usage.</td></tr>
      <tr><td><code>close_log</code></td><td>Release one or all cached logs and terminate their SSH sessions cleanly.</td></tr>
    </tbody>
  </table></div>
</section>

<section class="sub-section">
  <h2>Quick Setup</h2>
  <h3>Option A: Self-Contained Windows Binary (Recommended)</h3>
  <p>Download <a href="https://github.com/HBZHSN/LogRAM/releases/download/{v}/LogRAM-mcp.exe">LogRAM-mcp.exe</a> and register it in Claude Desktop, Cursor, Windsurf, VS Code, or Codex:</p>
  {code_box('{\n  "mcpServers": {\n    "logram": {\n      "command": "C:\\\\path\\\\to\\\\LogRAM-mcp.exe"\n    }\n  }\n}')}
  <h3>Remote Linux via SSH</h3>
  <p>Pass any <code>ssh://host-alias/absolute/path</code> as <code>path</code>. Defaults to the bundled Native AOT worker with automatic Python fallback; set <code>LOGRAM_SSH_BACKEND=python</code> in environment variables to force Python. SSH replies are bounded to ~1 MiB per call (16 KiB per line).</p>
  {code_box('{\n  "path": "ssh://prod/var/log/app.log",\n  "query": "ERROR",\n  "max_results": 20,\n  "before": 1,\n  "after": 1\n}')}
  <h3>Option B: Build Cross-Platform .NET Tool from Source</h3>
  <p><code>LogRAM.Core</code> and <code>LogRAM-mcp</code> target cross-platform <code>net8.0</code> (Windows / macOS / Linux) with a NuGet &amp; Official MCP Registry manifest in <a href="https://github.com/HBZHSN/LogRAM/blob/master/LogRAM-mcp/README.md"><code>LogRAM-mcp/README.md</code></a>.</p>
</section>
""",
        },
        # 6. Benchmarks
        {
            "lang": "en",
            "route": "/benchmarks/",
            "title": "LogRAM Benchmarks: 100 MB, 1 GB & 5 GB vs ripgrep",
            "description": "Reproducible Windows benchmarks for LogRAM across 100 MB, 1 GB & 5 GB logs: 36.4 GB/s SIMD search, 13.3× vs ripgrep, AI agent MCP & SSH Native AOT.",
            "jsonld": [software_jsonld(ctx)],
            "body": f"""
<section class="page-hero">
  <span class="eyebrow">Reproducible Benchmarks · Measured vs Extrapolated Clearly Marked</span>
  <h1>LogRAM Performance Benchmarks</h1>
  <p class="lead">Transparent measurements of <strong>LogRAM</strong>'s in-memory SIMD engine, <strong>LogRAM-mcp</strong> AI agent performance, <strong>Linux SSH workers</strong>, and <strong>Notepad++ 3.06 GB</strong> host isolation — with full RAM disclosure.</p>
</section>

<section class="sub-section">
  <h2>1. Automated Search Engine Suite (100 MB / 1 GB / 5 GB)</h2>
  <div class="chart-panel" style="margin:18px 0">
    {theme_img(asset, 'images/charts/bench-search-en-dark.svg', 'images/charts/bench-search-en-light.svg', 'LogRAM vs ripgrep 100-query cumulative search benchmark chart')}
  </div>
  {bench_html}
</section>

<section class="sub-section">
  <h2>2. AI Agent Paired Test: LogRAM MCP vs Shell Search (10 Rounds)</h2>
  <p>Measured 2026-12-11 on a real trading log (1.43 GB / 9,779,455 lines, warm OS page cache). The same model (<code>local/darwin-180b#xhigh</code>) answered the identical 4-question multi-search task concurrently per round: one restricted to LogRAM MCP, the other restricted to shell (<code>rg</code>) + small reads. All metrics were recomputed directly from OpenCode session records (wall-clock excluded because local model speed varies).</p>
  <div class="chart-panel" style="margin:18px 0">
    {theme_img(asset, 'images/charts/bench-agent-en-dark.svg', 'images/charts/bench-agent-en-light.svg', 'AI Agent 10-round paired benchmark chart')}
  </div>
  <div class="table-wrap"><table>
    <thead><tr><th>Metric (10 paired rounds)</th><th>LogRAM MCP</th><th>Shell baseline</th><th>Delta</th></tr></thead>
    <tbody>
      <tr><td>Tool time per round (median; MCP faster 10/10 rounds)</td><td class="num"><strong>{ag['mcp_median_s']:.2f} s</strong></td><td class="num">{ag['base_median_s']:.2f} s</td><td class="num"><span class="badge-win">{ag['paired_median_ratio']:.1f}× paired median</span></td></tr>
      <tr><td>Tool time total (union of intervals)</td><td class="num"><strong>{ag['mcp_total_s']:.1f} s</strong></td><td class="num">{ag['base_total_s']:.1f} s</td><td class="num">−93.5%</td></tr>
      <tr><td>Fresh tokens (input + output + reasoning)</td><td class="num"><strong>{ag['mcp_tokens']:,}</strong></td><td class="num">{ag['base_tokens']:,}</td><td class="num"><span class="badge-win">{ag['tokens_delta_pct']:.1f}%</span></td></tr>
      <tr><td>Modeled cost (¥0.80/M in · ¥2.70/M out+think, modeled)</td><td class="num"><strong>¥{ag['mcp_cost']:.2f}</strong></td><td class="num">¥{ag['base_cost']:.2f}</td><td class="num"><span class="badge-win">{ag['cost_delta_pct']:.1f}%</span></td></tr>
      <tr><td>Assistant steps (total)</td><td class="num">{ag['mcp_steps']}</td><td class="num">{ag['base_steps']}</td><td class="num">{ag['steps_delta_pct']:.1f}%</td></tr>
    </tbody>
  </table></div>
  <h3>Per-Round Breakdown (Raw Data from <code>agent-benchmark-2026-12-11.json</code>)</h3>
  {agent_rounds}
  <p class="disclosure-note">* Round 6 baseline 347.4 s is an outlier caused by one misused <code>rg</code> emitting ~251 MB before truncation; excluding it leaves baseline median at ~58 s and 10/10 direction unchanged. Each MCP session called <code>close_log</code> at the end so the ~1.5 GB reload is included in every round. Full notes: <a href="https://github.com/HBZHSN/LogRAM/blob/master/benchmarks/RESULTS.md">benchmarks/RESULTS.md</a>.</p>
</section>

<section class="sub-section">
  <h2>3. Linux SSH Worker &amp; Chinese Byte-Fast Search</h2>
  <div class="card-grid">
    <div class="card">
      <h3>SSH Native AOT vs Python (514.7 MiB Linux Log)</h3>
      <div class="mini-bars" style="margin-top:12px">{ssh_bars}</div>
      <p class="disclosure-note">WSL2 Ubuntu · 183 exact hits · warm OS cache. Open latency: 401.6 ms (Native) vs 635.3 ms (Python opt.) vs 1,418.7 ms (legacy).</p>
    </div>
    <div class="card">
      <h3>Real 3.06 GB Notepad++ Validation &amp; Chinese Search</h3>
      <ul>
        <li><strong>3.06 GB (21.22M lines) in Notepad++ 8.9.8.1 x64</strong>: <code>3.674 s</code> load, <code>45–72 ms</code> search, Notepad++ host buffer <code>105 B</code> (<code>77.5 MiB</code> RSS) vs worker <code>3,514.8 MiB</code> (<a href="https://github.com/HBZHSN/LogRAM/blob/master/LogRAM.Npp/VALIDATION.md">VALIDATION.md</a>).</li>
        <li><strong>Chinese fast byte search (199 MB / 2.2M lines)</strong>: case-insensitive <code>委托失败</code> ~<code>24 ms</code> locally, ~<code>20 ms</code> on Native SSH (down from ~<code>470 ms</code> prior to v1.6.2).</li>
      </ul>
    </div>
  </div>
</section>

<section class="sub-section">
  <h2>Reproduce on Your Hardware</h2>
  {code_box("git clone https://github.com/HBZHSN/LogRAM.git\ncd LogRAM\n.\\benchmarks\\run-benchmark.ps1 -Sizes '100MB','1GB','5GB'\n\n# Benchmark directly against any local log file (read-only):\nLogRAM-cli.exe --benchmark 'C:\\path\\large.log' --repeat 100")}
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
<section class="page-hero">
  <span class="eyebrow">Tool Comparison</span>
  <h1>LogRAM vs klogg &amp; glogg</h1>
  <p class="lead">Both <strong>LogRAM</strong> and <strong>klogg</strong> (the SIMD successor to glogg) are open-source multi-GB log viewers. The core architectural split is <strong>in-memory speed vs low-RAM disk indexing</strong> plus ecosystem integrations.</p>
</section>

<section class="sub-section">
  <h2>Side-by-Side Comparison</h2>
  <div class="table-wrap"><table>
    <thead><tr><th>Dimension</th><th>LogRAM</th><th>klogg / glogg</th></tr></thead>
    <tbody>
      <tr><td>Platform</td><td>Windows (GUI &amp; NPP); cross-platform CLI/MCP source</td><td>Windows, macOS, Linux (GUI)</td></tr>
      <tr><td>Data Model</td><td>Full file + line index in RAM (~1.15–1.3× size)</td><td>Disk-backed index (very low RAM usage)</td></tr>
      <tr><td>Repeated Search (1–5 GB)</td><td><strong>36.5–197.7 ms</strong> median (35+ GB/s in RAM)</td><td>Fast, bounded by disk / OS page cache</td></tr>
      <tr><td>Notepad++ Integration</td><td>Yes — official Plugins Admin auto <code>.log</code> takeover</td><td>No</td></tr>
      <tr><td>SSH Remote Linux Logs</td><td>Yes — bundled Native AOT + Python fallback</td><td>No (requires external mount/download)</td></tr>
      <tr><td>Cross-Search Timeline</td><td>Synchronized 3-pane pinning + floating <code>Ctrl+F</code> secondary find</td><td>Marks / filtered view</td></tr>
      <tr><td>AI Agent MCP Server</td><td>Yes (<code>LogRAM-mcp</code>, local + <code>ssh://</code>)</td><td>No</td></tr>
      <tr><td>License</td><td>MIT</td><td>GPL-3.0</td></tr>
    </tbody>
  </table></div>
  <div class="card-grid">
    <div class="card"><h3>Choose klogg when</h3><p>You use macOS or Linux desktops, or routinely inspect 20 GB+ files on low-RAM machines where keeping file content out of RAM is critical.</p></div>
    <div class="card"><h3>Choose LogRAM when</h3><p>You work on Windows with RAM headroom and want sub-200 ms repeated search on 1–5 GB logs, native Notepad++ integration, zero-download SSH Linux viewing, or AI Agent MCP.</p></div>
  </div>
</section>
""",
        },
        # 8. Compare LogExpert
        {
            "lang": "en",
            "route": "/compare/logexpert/",
            "title": "LogRAM vs LogExpert — Windows Log Viewer Compare",
            "description": "Compare LogRAM vs LogExpert on Windows for multi-GB logs: SIMD multi-core search speed, Native SSH remote viewing, Notepad++ plugin, CLI & MCP.",
            "jsonld": [software_jsonld(ctx)],
            "body": f"""
<section class="page-hero">
  <span class="eyebrow">Tool Comparison</span>
  <h1>LogRAM vs LogExpert</h1>
  <p class="lead"><strong>LogExpert</strong> is a classic Windows tail viewer with columnizer plugins. <strong>LogRAM</strong> focuses on modern .NET 8 multi-GB search throughput, Notepad++ host isolation, SSH remote Linux logs, and AI/CLI automation.</p>
</section>

<section class="sub-section">
  <h2>Side-by-Side Comparison</h2>
  <div class="table-wrap"><table>
    <thead><tr><th>Dimension</th><th>LogRAM</th><th>LogExpert</th></tr></thead>
    <tbody>
      <tr><td>Search Engine</td><td>.NET 8 byte-level SIMD + multi-core parallel in RAM</td><td>Disk-buffered .NET search</td></tr>
      <tr><td>Multi-GB Repeated Queries</td><td><strong>36.5 ms</strong> (1 GB) / <strong>197.7 ms</strong> (5 GB) median</td><td>Slower on multi-GB files</td></tr>
      <tr><td>Structured Columnizers</td><td>Plain / Unicode / regex / boolean focus</td><td>Built-in columnizer plugin ecosystem</td></tr>
      <tr><td>Notepad++ Plugin</td><td>Yes (official Plugins Admin)</td><td>No</td></tr>
      <tr><td>SSH Remote Linux Logs</td><td>Built-in Native AOT + Python zero-download worker</td><td>Requires SFTP / third-party plugins</td></tr>
      <tr><td>CLI &amp; MCP Server</td><td>Yes (shared engine + <code>ssh://</code> MCP)</td><td>GUI only</td></tr>
      <tr><td>Distribution</td><td>Single portable EXE (no installer)</td><td>Installer / ZIP</td></tr>
    </tbody>
  </table></div>
  <div class="card-grid">
    <div class="card"><h3>Choose LogExpert when</h3><p>Your workflow relies heavily on custom LogExpert columnizer plugins for tabular log parsing.</p></div>
    <div class="card"><h3>Choose LogRAM when</h3><p>Multi-GB query speed, Notepad++ integration, zero-download SSH Linux logs, or AI/CLI workflows matter most.</p></div>
  </div>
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
<section class="page-hero">
  <span class="eyebrow">Notepad++ Large Files</span>
  <h1>LogRAM Plugin vs Built-in Notepad++</h1>
  <p class="lead">Keep using Notepad++ for everything you edit. Install <strong>LogRAM</strong> so multi-gigabyte <code>.log</code> files open in seconds without touching Scintilla's memory limit.</p>
</section>

<section class="sub-section">
  <h2>What Changes When You Install LogRAM</h2>
  <div class="table-wrap"><table>
    <thead><tr><th>Scenario</th><th>Built-in Notepad++</th><th>Notepad++ + LogRAM Plugin</th></tr></thead>
    <tbody>
      <tr><td>Opening a 3.06 GB <code>.log</code></td><td>Often hits "File is too big" or freezes UI</td><td>Loads in <strong>3.67 s</strong>; NPP stays at <strong>77.5 MiB</strong> (105 B buffer)</td></tr>
      <tr><td>Repeated Search</td><td>Minutes or unresponsive</td><td><strong>45–72 ms</strong> across 21.2M lines</td></tr>
      <tr><td>File Editing</td><td>Full Scintilla editor</td><td>Read-only (press <code>Ctrl+Alt+L</code> anytime to switch back)</td></tr>
      <tr><td>SSH Remote Linux Logs</td><td>NppFTP downloads whole file first</td><td>Bundled Native AOT + Python remote worker, zero download</td></tr>
      <tr><td>Result Workflow</td><td>Basic Find Results panel</td><td>3-pane pinned timeline + secondary <code>Ctrl+F</code> + UTF-8 export</td></tr>
    </tbody>
  </table></div>
  <div class="cta-row" style="margin-top:20px">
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
            "description": f"Quick reference for LogRAM {v}: keyboard shortcuts, in()/notin() escaping syntax, CLI flags, SSH Native/Python config, MCP tools & build steps.",
            "jsonld": [software_jsonld(ctx)],
            "body": f"""
<section class="page-hero">
  <span class="eyebrow">Documentation · v{v}</span>
  <h1>LogRAM Documentation &amp; Reference</h1>
  <p class="lead">Concise syntax, keyboard shortcuts, CLI flags, SSH configuration, and architecture references across all four LogRAM entry points.</p>
</section>

<section class="sub-section">
  <h2>Advanced Search Syntax</h2>
  <p>Works identically in Standalone GUI, Notepad++ plugin, and CLI. Keywords accept any text (Unicode, Chinese, emoji, fullwidth punctuation). Escape literal <code>, ; ( ) \\</code> as <code>\\, \\; \\( \\) \\\\</code> when typing manually:</p>
  {code_box('in(error,warning);notin(retry,ignored)')}
</section>

<section class="sub-section">
  <h2>Keyboard Shortcuts (GUI &amp; Notepad++ Plugin)</h2>
  <div class="table-wrap"><table>
    <thead><tr><th>Shortcut</th><th>Action</th></tr></thead>
    <tbody>
      <tr><td><code>Ctrl+F</code></td><td>Focus search box (or open floating secondary find bar when focused in results)</td></tr>
      <tr><td><code>Ctrl+G</code></td><td>Jump to line number</td></tr>
      <tr><td><code>F3</code> / <code>Shift+F3</code></td><td>Next / previous search match</td></tr>
      <tr><td><code>Ctrl+Alt+L</code></td><td>Toggle LogRAM vs regular editor (Notepad++ plugin; remappable)</td></tr>
      <tr><td><code>Esc</code></td><td>Cancel active load/search or close floating find bar</td></tr>
    </tbody>
  </table></div>
  <p>Click any line number in search results or the source pane (or right-click → <strong>Pin line</strong>) to pin key events chronologically to the right timeline pane.</p>
</section>

<section class="sub-section">
  <h2>CLI Reference (<code>LogRAM-cli</code>)</h2>
  {code_box("# OR + AND + NOT with context and JSON output\nLogRAM-cli.exe app.log --any error --any warning --all orderId=42 --exclude retry --context 3 --max-count 100 --json\n\n# Count matches in a specific line range\nLogRAM-cli.exe app.log timeout --start-line 100000 --end-line 200000 --count-only\n\n# Run built-in read-only benchmark on any local log\nLogRAM-cli.exe --benchmark app.log --repeat 100 --json")}
</section>

<section class="sub-section">
  <h2>Deep-Dive Repository Guides</h2>
  <ul>
    <li><a href="https://github.com/HBZHSN/LogRAM/blob/master/docs/GUIDE.md">Complete User Guide (English)</a> · <a href="https://github.com/HBZHSN/LogRAM/blob/master/docs/GUIDE.zh-CN.md">完整使用指南（中文）</a></li>
    <li><a href="https://github.com/HBZHSN/LogRAM/blob/master/LogRAM.Npp/README.md">Notepad++ Plugin Manual</a> · <a href="https://github.com/HBZHSN/LogRAM/blob/master/LogRAM-mcp/README.md">MCP Server Reference</a></li>
    <li><a href="https://github.com/HBZHSN/LogRAM/blob/master/docs/ARCHITECTURE.md">Architecture</a> · <a href="https://github.com/HBZHSN/LogRAM/blob/master/docs/ADR/001-ssh-remote-worker.md">ADR-001 SSH Worker</a> · <a href="https://github.com/HBZHSN/LogRAM/blob/master/docs/ADR/002-notepad-host-worker.md">ADR-002 Notepad++ Host</a></li>
    <li><a href="https://github.com/HBZHSN/LogRAM/blob/master/LogRAM.Npp/VALIDATION.md">Notepad++ 3.06 GB Validation Record</a> · <a href="https://github.com/HBZHSN/LogRAM/blob/master/benchmarks/RESULTS.md">Benchmark Results</a></li>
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
<section class="page-hero">
  <span class="eyebrow">Release v{v} · Windows 10 1809+ · MIT License</span>
  <h1>Download LogRAM v{v}</h1>
  <p class="lead">Portable single-file binaries — no installer required. Main apps and Notepad++ plugin ship together in one unified GitHub Release.</p>
</section>

<section class="sub-section">
  <div class="download-hero-grid">
    <div class="dl-card featured">
      <div>
        <span class="eyebrow">Recommended · Zero Dependencies</span>
        <h3>Standalone Windows GUI</h3>
        <p>Self-contained x64 binary with .NET 8 included. Includes bundled Linux x64/arm64 SSH workers.</p>
        <div class="dl-meta">LogRAM-win-x64.exe · SHA-256: 841f58e4…d87fc0</div>
      </div>
      <a class="btn btn-primary" href="https://github.com/HBZHSN/LogRAM/releases/download/{v}/LogRAM-win-x64.exe">{dl_icon} Download x64 EXE</a>
    </div>
    <div class="dl-card">
      <div>
        <span class="eyebrow">Official Plugins Admin</span>
        <h3>Notepad++ Plugin</h3>
        <p>Install directly inside Notepad++ 8.9.8.1+ via <strong>Plugins → Plugins Admin → LogRAM</strong>, or grab the manual x64 ZIP.</p>
        <div class="dl-meta">LogRAM.Npp-{v}-x64.zip · includes .NET 8 runtime</div>
      </div>
      <a class="btn btn-ghost" href="https://github.com/HBZHSN/LogRAM/releases/download/{v}/LogRAM.Npp-{v}-x64.zip">{dl_icon} Download Plugin x64 ZIP</a>
    </div>
  </div>
</section>

<section class="sub-section">
  <h2>All Standalone Binaries (v{v})</h2>
  <div class="table-wrap"><table>
    <thead><tr><th>Package</th><th>Download</th><th>Runtime</th><th>SHA-256 (prefix…suffix)</th></tr></thead>
    <tbody>
      <tr><td><strong>Standalone GUI (Recommended)</strong></td><td><a href="https://github.com/HBZHSN/LogRAM/releases/download/{v}/LogRAM-win-x64.exe">LogRAM-win-x64.exe</a></td><td>Self-contained (.NET 8 included)</td><td><code>841f58e4…d87fc0</code></td></tr>
      <tr><td>Standalone GUI (framework-dependent, ~14 MB)</td><td><a href="https://github.com/HBZHSN/LogRAM/releases/download/{v}/LogRAM-win-x64-fd.exe">LogRAM-win-x64-fd.exe</a></td><td>Requires .NET 8 Desktop Runtime</td><td><code>77b4bd9a…2d98ec</code></td></tr>
      <tr><td>Command-Line Tool (CLI)</td><td><a href="https://github.com/HBZHSN/LogRAM/releases/download/{v}/LogRAM-cli.exe">LogRAM-cli.exe</a></td><td>Self-contained</td><td><code>7ae2f8f1…99bd25</code></td></tr>
      <tr><td>MCP Server for AI Agents</td><td><a href="https://github.com/HBZHSN/LogRAM/releases/download/{v}/LogRAM-mcp.exe">LogRAM-mcp.exe</a></td><td>Self-contained</td><td><code>439bc9a7…755624</code></td></tr>
    </tbody>
  </table></div>
</section>

<section class="sub-section">
  <h2>Notepad++ Plugin Archives (v{v})</h2>
  <div class="table-wrap"><table>
    <thead><tr><th>Archive</th><th>Download</th><th>Notes</th></tr></thead>
    <tbody>
      <tr><td>Manual x64 (Recommended)</td><td><a href="https://github.com/HBZHSN/LogRAM/releases/download/{v}/LogRAM.Npp-{v}-x64.zip">LogRAM.Npp-{v}-x64.zip</a></td><td>Includes .NET 8 runtime; extract into <code>Notepad++/plugins/</code></td></tr>
      <tr><td>Manual x86 (32-bit NPP)</td><td><a href="https://github.com/HBZHSN/LogRAM/releases/download/{v}/LogRAM.Npp-{v}-x86.zip">LogRAM.Npp-{v}-x86.zip</a></td><td>Includes .NET 8 runtime</td></tr>
      <tr><td>All 8 Assets &amp; Release Notes</td><td><a href="https://github.com/HBZHSN/LogRAM/releases/tag/{v}">GitHub Release v{v}</a></td><td>Includes <code>*-plugin-admin.zip</code> packages</td></tr>
    </tbody>
  </table></div>
</section>

<section class="sub-section">
  <h2>System Requirements &amp; Packaging</h2>
  <ul>
    <li>Windows 10 1809 (build 17763) or later; x64 strongly recommended for multi-GB logs.</li>
    <li>Notepad++ plugin requires Notepad++ 8.9.8.1+ matching host architecture (x64 / x86).</li>
    <li>Free physical RAM around 1.15–1.3× open local log size (accumulates across tabs).</li>
    <li>Validated WinGet &amp; Scoop manifests are maintained in <a href="https://github.com/HBZHSN/LogRAM/tree/master/packaging"><code>packaging/</code></a>; cross-platform .NET Tool packaging for MCP is in <a href="https://github.com/HBZHSN/LogRAM/tree/master/LogRAM-mcp"><code>LogRAM-mcp/</code></a>.</li>
  </ul>
</section>
""",
        },
    ]
