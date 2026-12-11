"""Simplified Chinese landing and documentation pages for the LogRAM static site."""

from __future__ import annotations

from pages_en import code_box, faq_jsonld, hero_theme_img, software_jsonld, theme_img


def build_zh_pages(ctx: dict) -> list[dict]:
    href = ctx["href"]
    asset = ctx["asset"]
    v = ctx["version"]
    bench_html = ctx["bench_html_zh"]
    agent_rounds = ctx["agent_rounds_zh"]
    ssh_bars = ctx["ssh_bars_zh"]
    race_json = ctx["race_json"]
    ag = ctx["agent_summary"]

    home_faq = [
        (
            "如何在 Windows 上打开 10 GB 超大日志文件？",
            "下载 64 位便携版 LogRAM-win-x64.exe 或安装 x64 Notepad++ 插件，确认本机空闲物理内存达到文件体积的 1.15–1.3 倍（10 GB 日志建议 16 GB+ 空闲内存）。一次建索引后，后续检索均在内存中多核 SIMD 并行完成。",
        ),
        (
            "Notepad++ 能直接打开数 GB 的日志文件吗？",
            "原生 Notepad++ 会把全文加载进 Scintilla 缓冲而卡死。安装官方 Plugins Admin 的 LogRAM 插件后，打开 .log/.LOG 会自动分流到独立 x64 后台进程，3.06 GB 实测中 NPP 自身工作集仅 77.5 MiB。",
        ),
        (
            "LogRAM 如何加速 AI Coding Agent 分析大日志？",
            "LogRAM-mcp 将本地或 ssh:// 日志载入内存缓存一次，后续 search_log 仅需 27 ms（1 GB）至 85.7 ms（5 GB），read_log 仅 0.15 ms。10 轮配对实测中工具调用快 12.7 倍，tokens 少耗 23%。",
        ),
        (
            "全内存架构的代价与适用边界是什么？",
            "本地模式与 Native SSH 会驻留原文与每行 8 字节索引（约 1.15–1.3× 体积），全程只读。如果内存受限、只需一次性扫描或使用 macOS/Linux 桌面，优先选择 ripgrep 或 klogg。",
        ),
    ]

    dl_icon = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v12m0 0-4-4m4 4 4-4M4 19h16"/></svg>'
    gh_icon = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2C6.48 2 2 6.58 2 12.26c0 4.54 2.87 8.39 6.84 9.75.5.09.68-.22.68-.49 0-.24-.01-1.04-.01-1.88-2.78.62-3.37-1.21-3.37-1.21-.45-1.18-1.11-1.49-1.11-1.49-.91-.64.07-.63.07-.63 1 .07 1.53 1.06 1.53 1.06.89 1.56 2.34 1.11 2.91.85.09-.66.35-1.11.63-1.37-2.22-.26-4.56-1.14-4.56-5.08 0-1.12.39-2.04 1.03-2.76-.1-.26-.45-1.3.1-2.71 0 0 .84-.28 2.75 1.05A9.38 9.38 0 0 1 12 6.84c.85 0 1.71.12 2.51.35 1.91-1.33 2.75-1.05 2.75-1.05.55 1.41.2 2.45.1 2.71.64.72 1.03 1.64 1.03 2.76 0 3.95-2.34 4.82-4.57 5.07.36.32.68.94.68 1.9 0 1.37-.01 2.48-.01 2.82 0 .27.18.59.69.49A10.26 10.26 0 0 0 22 12.26C22 6.58 17.52 2 12 2Z"/></svg>'
    play_icon = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M8 5.14v14l11-7-11-7z"/></svg>'

    return [
        # 1. Home
        {
            "lang": "zh",
            "route": "/zh/",
            "full_bleed": True,
            "title": "LogRAM — Windows 大文件日志查看与搜索工具",
            "description": "FAST IS EVERYTHING。免费开源的 Windows 全内存 SIMD 大日志查看器：36.4 GB/s 检索、Notepad++ 官方插件、SSH 远程 Linux、CLI 与 AI Agent MCP。",
            "jsonld": [software_jsonld(ctx), faq_jsonld(home_faq)],
            "body": f"""
<section class="home-hero">
  <div class="container">
    <a class="release-pill" href="{href('/zh/download/')}">
      <span class="pill-dot"></span>
      <span>v{v} · Windows 10/11 · MIT 免费开源</span>
    </a>
    <h1 class="hero-slogan">FAST IS EVERYTHING</h1>
    <p class="hero-sub"><strong>Windows 全内存 SIMD 大日志搜索引擎。</strong>一次加载，以 <strong>36.4 GB/s</strong> 瞬时检索数 GB 日志——覆盖独立 GUI、Notepad++、SSH 远程 Linux、CLI 与 AI Agent。</p>
    <div class="hero-actions">
      <a class="btn btn-primary" href="{href('/zh/download/')}">{dl_icon} 下载 v{v}</a>
      <a class="btn btn-ghost" href="https://github.com/HBZHSN/LogRAM">{gh_icon} GitHub</a>
    </div>
    <p class="hero-meta">单文件免安装 x64 · 已收录 <a href="{href('/zh/notepad-plus-plus/')}">Notepad++ 官方 Plugins Admin</a></p>

    <div class="product-stage" data-tabs>
      <div class="stage-toolbar">
        <div class="seg-control" role="tablist" aria-label="产品界面预览">
          <button class="seg-btn active" type="button" role="tab" aria-selected="true" data-tab-target="gui">独立 GUI</button>
          <button class="seg-btn" type="button" role="tab" aria-selected="false" data-tab-target="npp">Notepad++ 插件</button>
        </div>
        <span class="stage-caption">真实界面 · 跟随深浅主题</span>
      </div>
      <div class="stage-frame">
        <div class="stage-panel active" data-tab-panel="gui">
          {hero_theme_img(asset, 'images/gui-dark.png', 'images/gui-light.png', 'LogRAM 独立 GUI 真实界面：原文上下文与瞬时搜索结果')}
        </div>
        <div class="stage-panel" data-tab-panel="npp">
          {theme_img(asset, 'images/npp-dark.png', 'images/npp-light.png', 'LogRAM Notepad++ 插件真实界面')}
        </div>
      </div>
    </div>

    <div class="telemetry-strip">
      <div class="telemetry-item">
        <div class="telemetry-val">36.4 <span>GB/s</span></div>
        <div class="telemetry-lbl">1 GB 反复检索平均吞吐</div>
      </div>
      <div class="telemetry-item">
        <div class="telemetry-val">36.5 <span>ms</span></div>
        <div class="telemetry-lbl">1 GB（862 万行）检索中位数</div>
      </div>
      <div class="telemetry-item">
        <div class="telemetry-val">13.3<span>×</span></div>
        <div class="telemetry-lbl">5 GB 百次检索总耗时快于 ripgrep</div>
      </div>
      <div class="telemetry-item">
        <div class="telemetry-val">12.7<span>×</span></div>
        <div class="telemetry-lbl">MCP 加速 AI Agent 工具调用</div>
      </div>
    </div>
  </div>
</section>

<section class="band">
  <div class="container">
    <div class="section-head">
      <div>
        <span class="eyebrow">Measured Performance · 实测性能</span>
        <h2 class="section-title">不止于快，一眼可见。</h2>
        <p class="section-sub">一次将数 GB 日志载入内存，后续每次检索都在多核 CPU 上以 SIMD 满速扫过，不再反复读盘等待。</p>
      </div>
      <a class="link-arrow" href="{href('/zh/benchmarks/')}">完整基准报告与复现脚本 →</a>
    </div>

    <div id="speed-race" class="race-arena" data-default-size="1 GB">
      <script id="race-data" type="application/json">{race_json}</script>
      <div class="race-top">
        <div class="race-controls">
          <div class="seg-control" role="group" aria-label="测试日志体积">
            <button class="seg-btn" type="button" data-race-size="100 MB">100 MB</button>
            <button class="seg-btn active" type="button" data-race-size="1 GB">1 GB</button>
            <button class="seg-btn" type="button" data-race-size="5 GB">5 GB</button>
          </div>
          <span class="race-status" data-race-status>1 GB · 8,620,675 行 · 100 次检索（含首次加载）</span>
        </div>
        <button class="btn btn-accent btn-sm" type="button" data-race-replay>{play_icon} 重播 100 次检索竞赛</button>
      </div>

      <div class="race-lanes">
        <div class="race-lane race-lane-logram">
          <div class="lane-head">
            <div class="lane-name">
              <span>LogRAM</span>
              <span class="lane-tag">全内存 SIMD · 实测</span>
              <span class="lane-tag lane-tag-win" data-race-tag="logram">快 12.8×</span>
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
              <span class="lane-tag">流式 CLI · 由 10 次实测外推</span>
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
          <div class="race-metric-lbl">首次加载与建索引</div>
        </div>
        <div class="race-metric">
          <div class="race-metric-val accent" data-m="median">36.5 ms</div>
          <div class="race-metric-lbl">100 次检索中位数</div>
        </div>
        <div class="race-metric">
          <div class="race-metric-val emerald" data-m="throughput">36.4 GB/s</div>
          <div class="race-metric-lbl">100 次平均吞吐</div>
        </div>
        <div class="race-metric">
          <div class="race-metric-val" data-m="rss">1.14 GiB</div>
          <div class="race-metric-lbl">工作集内存 RSS</div>
        </div>
      </div>
      <p class="disclosure-note">实测环境：Windows 11 · Intel Core Ultra 7 270K Plus (24C) · 63.4 GiB RAM · 热 OS 页缓存 · 命中数与 ripgrep 校验 100% 一致。单次扫描 <code>ripgrep</code> 更快；LogRAM 以约 1.15–1.3× 文件体积的内存换取反复检索的极致响应。</p>
    </div>
  </div>
</section>

<section class="band">
  <div class="container">
    <div class="section-head">
      <div>
        <span class="eyebrow">Built for AI Agents · 为 AI 而生</span>
        <h2 class="section-title">工具调用快 {ag['paired_median_ratio']:.1f} 倍，少耗 23% Tokens。</h2>
        <p class="section-sub">让 AI 告别反复扫盘和上下文爆炸。通过只读 stdio MCP 将本地或 <code>ssh://</code> 大日志缓存一次、毫秒级按需检索精读。</p>
      </div>
      <a class="link-arrow" href="{href('/zh/mcp/')}">接入 Claude / Cursor / Codex →</a>
    </div>

    <div class="agent-grid">
      <div class="chart-panel">
        {theme_img(asset, 'images/charts/bench-agent-zh-dark.svg', 'images/charts/bench-agent-zh-light.svg', 'AI Agent 10 轮配对实测图表：LogRAM MCP 对比 Shell 搜索')}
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
              <div class="proto-res"><span>cacheHit: true · 命中 4,310 条（返回前 20）</span><span>27.0 ms (1 GB)</span></div>
            </div>
            <div class="proto-call">
              <div><span class="proto-fn">read_log</span>(<span class="proto-arg">"app.log"</span>, start_line=<span class="proto-arg">48210</span>, lines=<span class="proto-arg">50</span>)</div>
              <div class="proto-res"><span>精准按行读取 · 不撑爆上下文</span><span>0.15 ms (5 GB)</span></div>
            </div>
            <div class="proto-call">
              <div><span class="proto-fn">close_log</span>(<span class="proto-arg">"app.log"</span>)</div>
              <div class="proto-res"><span>即时释放内存与远端 SSH 进程</span><span>干净回收</span></div>
            </div>
          </div>
        </div>
        {code_box('{\n  "mcpServers": {\n    "logram": {\n      "command": "C:\\\\path\\\\to\\\\LogRAM-mcp.exe"\n    }\n  }\n}', '复制')}
      </div>
    </div>
  </div>
</section>

<section class="band">
  <div class="container">
    <div class="section-head">
      <div>
        <span class="eyebrow">Core Architecture · 核心能力</span>
        <h2 class="section-title">为真实线上故障排查而造。</h2>
      </div>
    </div>

    <div class="bento-grid">
      <div class="bento-card bento-wide">
        <div>
          <span class="eyebrow">数 GB 本地搜索引擎</span>
          <h3>组合过滤、三栏联动固定、丝滑追踪</h3>
          <p>分块原始字节驻留 + 每行 8 字节索引 + 虚拟化渲染，流畅驾驭数 GB UTF-8 与 GBK 日志。</p>
          <ul class="check-list">
            <li><strong>中文与 Unicode 字节级快搜</strong> — 220 万行中文日志忽略大小写检索仅约 24 ms</li>
            <li><strong>全字符组合过滤</strong> — 任意字符 <code>in(...);notin(...)</code>、正则及结果内 <code>Ctrl+F</code> 二次查找</li>
            <li><strong>三栏同步行号固定</strong> — 点击原文或结果行号即可跨搜索沉淀升序事件时间线</li>
            <li><strong>实时跟随与跨页拖选</strong> — 增量追踪最新日志，按住左键滚轮跨页复制不丢选区</li>
          </ul>
          <div style="margin-top:20px"><a class="link-arrow" href="{href('/zh/large-log-viewer/')}">了解大文件排查体验 →</a></div>
        </div>
        <div class="ui-mini" aria-label="LogRAM 查询与固定时间线示意">
          <div class="ui-mini-bar">
            <span class="ui-query-expr">in(error,委托失败);notin(retry)</span>
            <span class="ui-query-stat">36.5 ms · 命中 4,310 条 · 已固定 3 行</span>
          </div>
          <div class="ui-mini-rows">
            <div class="ui-line pinned"><span class="ui-ln">104,812</span><span>09:30:06.120 [<span class="ui-err">ERROR</span>] orderId=94821 <span class="ui-hit">委托失败</span>：上游超时</span></div>
            <div class="ui-line"><span class="ui-ln">104,819</span><span>09:30:06.185 [WARN ] circuit-breaker half-open on gw-02</span></div>
            <div class="ui-line pinned"><span class="ui-ln">104,901</span><span>09:30:07.004 [<span class="ui-err">ERROR</span>] orderId=94821 <span class="ui-hit">error</span> gateway 504</span></div>
            <div class="ui-line pinned"><span class="ui-ln">105,044</span><span>09:30:08.412 [<span class="ui-err">ERROR</span>] failover completed · worker-3 active</span></div>
          </div>
        </div>
      </div>

      <div class="bento-card">
        <div>
          <span class="eyebrow">SSH 远程 Linux 日志</span>
          <h3>免下载，远端原生 SIMD 检索</h3>
          <p>自动复用 <code>~/.ssh/config</code> 与系统 <code>ssh.exe</code>。默认使用内置 <strong>Native AOT</strong>（Linux x64/arm64）工作进程，不可用时自动回退 <strong>Python 3.7+</strong>——仅当前页与命中结果过网。</p>
          <div class="pipeline" style="margin-top:16px">
            <span class="pipe-node">Windows</span>
            <span class="pipe-arrow">── ssh.exe ──▶</span>
            <span class="pipe-node brand">Linux Native AOT</span>
            <span class="pipe-arrow">/ Python</span>
          </div>
          <div class="mini-bars">
            {ssh_bars}
          </div>
          <p class="disclosure-note">WSL2 514.7 MiB 日志实测（热缓存，183 命中）。SHA-256 缓存复用 · 20% / 64 MiB cgroup 内存保护。</p>
        </div>
        <a class="link-arrow" href="{href('/zh/ssh-log-viewer/')}">了解 SSH 架构与内存护栏 →</a>
      </div>

      <div class="bento-card">
        <div>
          <span class="eyebrow">Notepad++ 宿主隔离</span>
          <h3>在 Notepad++ 里秒开 3 GB 日志</h3>
          <p>已收录至官方 <strong>Plugins Admin</strong>。自动在加载阶段分流 <code>.log</code> / <code>.LOG</code> 到独立后台进程，不拖垮宿主；按 <code>Ctrl+Alt+L</code> 随时切回普通编辑区。</p>
          <div class="mini-bars" style="margin-top:18px">
            <div class="mini-bar-row">
              <div class="mini-bar-head"><span>Notepad++ 宿主进程 <span class="pill-win">缓冲仅 105 B</span></span><strong class="mono">77.5 MiB</strong></div>
              <div class="bar-track"><div class="bar-fill bar-fill-emerald" style="width:2.5%"></div></div>
            </div>
            <div class="mini-bar-row">
              <div class="mini-bar-head"><span>LogRAM 后台进程（3.06 GB · 2,121 万行）</span><strong class="mono">3,514.8 MiB</strong></div>
              <div class="bar-track"><div class="bar-fill bar-fill-brand" style="width:100%"></div></div>
            </div>
          </div>
          <div class="pill-row">
            <span class="meta-pill">3.67 秒加载</span>
            <span class="meta-pill">45–72 ms 搜索</span>
            <span class="meta-pill">支持 x64 &amp; x86</span>
          </div>
        </div>
        <a class="link-arrow" href="{href('/zh/notepad-plus-plus/')}">安装 Notepad++ 插件 →</a>
      </div>
    </div>
  </div>
</section>

<section class="band">
  <div class="container">
    <div class="section-head">
      <div>
        <span class="eyebrow">Four Entry Points · 四种入口</span>
        <h2 class="section-title">一套极速引擎，覆盖所有排查场景。</h2>
      </div>
    </div>

    <div class="modes-shell" data-tabs>
      <div class="modes-tabs" role="tablist" aria-label="LogRAM 四种使用入口">
        <button class="mode-tab active" type="button" role="tab" aria-selected="true" data-tab-target="m-gui">独立 GUI</button>
        <button class="mode-tab" type="button" role="tab" aria-selected="false" data-tab-target="m-npp">Notepad++ 插件</button>
        <button class="mode-tab" type="button" role="tab" aria-selected="false" data-tab-target="m-cli">CLI 命令行</button>
        <button class="mode-tab" type="button" role="tab" aria-selected="false" data-tab-target="m-mcp">MCP 服务</button>
      </div>

      <div class="mode-panel active" data-tab-panel="m-gui">
        <div>
          <h3>免安装 Windows 桌面版</h3>
          <p>单文件绿色便携 EXE，打开即用。多标签页、固定时间线、SSH 远程 Linux、深浅主题与实时追踪一步到位。</p>
          <div class="mode-actions">
            <a class="btn btn-primary btn-sm" href="https://github.com/HBZHSN/LogRAM/releases/download/{v}/LogRAM-win-x64.exe">{dl_icon} LogRAM-win-x64.exe</a>
            <a class="link-arrow" href="{href('/zh/download/')}">全部版本下载 →</a>
          </div>
        </div>
        {code_box('# 拖入大日志或直接从终端打开：\nLogRAM-win-x64.exe C:\\logs\\production.log', '复制')}
      </div>

      <div class="mode-panel" data-tab-panel="m-npp">
        <div>
          <h3>Notepad++ 官方列表插件</h3>
          <p>保留 NPP 标签、编码菜单与快捷键习惯，把数 GB <code>.log</code> 索引和检索彻底交给 LogRAM 独立进程。</p>
          <div class="mode-actions">
            <a class="btn btn-primary btn-sm" href="{href('/zh/notepad-plus-plus/')}">安装指南</a>
            <a class="link-arrow" href="https://github.com/HBZHSN/LogRAM/releases/tag/{v}">手动 x64 / x86 包 →</a>
          </div>
        </div>
        {code_box('Notepad++ → 插件 → 插件管理（Plugins Admin...）\n搜索 "LogRAM" → 勾选 → 安装\n# 随时按 Ctrl+Alt+L 切回普通编辑区', '复制')}
      </div>

      <div class="mode-panel" data-tab-panel="m-cli">
        <div>
          <h3>脚本化终端与 JSON 输出</h3>
          <p>完整复用 OR / AND / NOT、正则、行范围、上下文与内置基准测试，适合自动化流水线。</p>
          <div class="mode-actions">
            <a class="btn btn-primary btn-sm" href="https://github.com/HBZHSN/LogRAM/releases/download/{v}/LogRAM-cli.exe">{dl_icon} LogRAM-cli.exe</a>
            <a class="link-arrow" href="{href('/zh/docs/')}">CLI 参数速查 →</a>
          </div>
        </div>
        {code_box('LogRAM-cli.exe app.log --any error --any warning --all orderId=42 --exclude retry --context 3 --json', '复制')}
      </div>

      <div class="mode-panel" data-tab-panel="m-mcp">
        <div>
          <h3>面向 AI Agent 的缓存 MCP</h3>
          <p>只读 stdio 服务，无缝接入 Claude、Cursor、Codex、VS Code 与 OpenCode；支持本地文件与 <code>ssh://host/path</code>。</p>
          <div class="mode-actions">
            <a class="btn btn-primary btn-sm" href="https://github.com/HBZHSN/LogRAM/releases/download/{v}/LogRAM-mcp.exe">{dl_icon} LogRAM-mcp.exe</a>
            <a class="link-arrow" href="{href('/zh/mcp/')}">MCP 配置指南 →</a>
          </div>
        </div>
        {code_box('{\n  "mcpServers": {\n    "logram": {\n      "command": "C:\\\\path\\\\to\\\\LogRAM-mcp.exe"\n    }\n  }\n}', '复制')}
      </div>
    </div>
  </div>
</section>

<section class="band">
  <div class="container">
    <div class="section-head">
      <div>
        <span class="eyebrow">FAQ · 坦诚边界</span>
        <h2 class="section-title">常见问题与工程取舍。</h2>
      </div>
      <a class="link-arrow" href="{href('/zh/compare/klogg/')}">对比 klogg 与 LogExpert →</a>
    </div>
    <div class="faq-list">
      {''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in home_faq)}
    </div>
  </div>
</section>

<section class="closing-cta">
  <div class="container">
    <h2>FAST IS EVERYTHING</h2>
    <p>免费、开源、单文件即开即用。用内存速度直面数 GB 线上日志。</p>
    <div class="hero-actions">
      <a class="btn btn-primary" href="{href('/zh/download/')}">{dl_icon} 下载 LogRAM v{v}</a>
      <a class="btn btn-ghost" href="{href('/zh/benchmarks/')}">查看完整实测</a>
    </div>
    <div class="closing-links">
      <a href="{href('/zh/compare/klogg/')}">对比 klogg</a>
      <span>·</span>
      <a href="{href('/zh/compare/logexpert/')}">对比 LogExpert</a>
      <span>·</span>
      <a href="{href('/zh/compare/notepad-plus-plus/')}">对比原生 Notepad++</a>
      <span>·</span>
      <a href="{href('/zh/docs/')}">使用文档</a>
    </div>
  </div>
</section>
""",
        },
        # 2. Large Log Viewer
        {
            "lang": "zh",
            "route": "/zh/large-log-viewer/",
            "title": "Windows 超大日志文件查看器（数 GB）— LogRAM",
            "description": "在 Windows 上无卡顿打开与搜索数 GB 日志文件：全内存 SIMD 多核搜索、中文快搜、三栏同步行号固定、结果内 Ctrl+F 二次查找与实时跟随。",
            "jsonld": [software_jsonld(ctx)],
            "body": f"""
<section class="page-hero">
  <span class="eyebrow">Windows 数 GB 日志查看器</span>
  <h1>在 Windows 上无卡顿打开与反复搜索数 GB 日志</h1>
  <p class="lead">普通文本编辑器会将大文件整份解码进富文本编辑缓冲而假死。<strong>LogRAM</strong> 按分块字节常驻内存并建立每行 8 字节偏移索引，界面只渲染当前可见行。</p>
  <div class="cta-row">
    <a class="btn btn-primary" href="{href('/zh/download/')}">下载 LogRAM-win-x64.exe</a>
    <a class="btn btn-ghost" href="{href('/zh/benchmarks/')}">查看 100 MB / 1 GB / 5 GB 实测</a>
  </div>
</section>

<section class="sub-section">
  <h2>面向真实线上故障排查的交互能力</h2>
  <div class="card-grid">
    <div class="card"><h3>36.4 GB/s SIMD + 多核并行</h3><p>1 GB 文件仅 0.65 秒载入（5 GB 约 2.97 秒），加载后反复检索中位数 36.5 ms（1 GB）至 197.7 ms（5 GB）。</p></div>
    <div class="card"><h3>中文与 Unicode 字节级快搜</h3><p>汉字、Emoji、数字及中英文混合关键词直走字节加速路径（220 万行中文日志忽略大小写检索仅约 24 ms）。</p></div>
    <div class="card"><h3>三栏同步行号固定</h3><p>点击搜索结果或原文行号（也可右键）将关键日志固定至右侧时间线，按原始行号升序排列并跨搜索持久保留。</p></div>
    <div class="card"><h3>全字符组合过滤与实时跟随</h3><p>支持任意字符 <code>in(...);notin(...)</code> 转义语法、结果内 <code>Ctrl+F</code> 浮动二次查找、跨页拖选复制与 Live Tail。</p></div>
  </div>
  <div class="shot-grid">
    <figure>{theme_img(asset, 'images/gui-dark.png', 'images/gui-light.png', 'LogRAM 独立 GUI 真实界面')}<figcaption>独立 Windows GUI — 自动跟随深浅主题。</figcaption></figure>
  </div>
</section>

<section class="sub-section">
  <h2>内存需求说明</h2>
  <div class="callout">独立 GUI 打开本地文件前会自动检查物理可用内存。本地模式占用约 <strong>文件体积的 1.15–1.3 倍</strong>（原文 + 每行 8 字节索引；5 GB / 4,310 万行实测工作集 5.56 GiB）。数 GB 日志请使用 64 位版本，并可在设置中配置窗口失焦自动释放内存。</div>
</section>
""",
        },
        # 3. Notepad++ Plugin
        {
            "lang": "zh",
            "route": "/zh/notepad-plus-plus/",
            "title": "Notepad++ 大文件日志插件（官方收录）— LogRAM",
            "description": f"在 Notepad++ 中无卡顿打开数 GB .log 文件。已收录至官方 Plugins Admin（v{v}），支持 SIMD 检索、SSH Native/Python 远程日志与实时跟随。",
            "jsonld": [
                software_jsonld(ctx),
                faq_jsonld([
                    ("如何在 Notepad++ 中安装 LogRAM 插件？", "在 Notepad++ 8.9.8.1 及以上版本中，打开 插件 -> 插件管理（Plugins Admin），搜索 LogRAM 勾选安装即可；也可从统一 GitHub Release 下载含 .NET 8 运行时的 x64/x86 手动包。"),
                    ("插件会修改我的原始 .log 文件吗？", "不会。LogRAM 全程只读，NPP 宿主仅持有 105 字节只读占位，源日志受写保护不会被误覆盖。"),
                ]),
            ],
            "body": f"""
<section class="page-hero">
  <span class="eyebrow">Notepad++ 官方 Plugins Admin 收录 · 独立进程隔离</span>
  <h1>在 Notepad++ 中无卡顿打开数 GB 日志文件</h1>
  <p class="lead"><strong>LogRAM Notepad++ 插件</strong>在宿主加载阶段自动分流 <code>.log</code> / <code>.LOG</code> 正文：沿用 NPP 标签、最近文件、编码菜单与深浅主题，将数 GB 索引与检索交给独立后台进程。</p>
  <div class="cta-row">
    <a class="btn btn-primary" href="https://github.com/HBZHSN/LogRAM/releases/tag/{v}">下载插件 v{v}（x64 / x86）</a>
    <a class="btn btn-ghost" href="{href('/zh/compare/notepad-plus-plus/')}">对比原生 Notepad++</a>
  </div>
  <div class="stats-grid">
    <div class="stat-card"><div class="stat-value">77.5 MiB</div><div class="stat-label">打开 3.06 GB 日志时 NPP 宿主工作集</div></div>
    <div class="stat-card"><div class="stat-value">45–72 ms</div><div class="stat-label">2,121 万行真实日志全量检索</div></div>
    <div class="stat-card"><div class="stat-value">105 B</div><div class="stat-label">NPP 编辑区仅保留极短只读占位</div></div>
    <div class="stat-card"><div class="stat-value">Ctrl+Alt+L</div><div class="stat-label">随时切回普通 Notepad++ 编辑器</div></div>
  </div>
</section>

<section class="sub-section">
  <h2>推荐安装方式：官方 Plugins Admin</h2>
  <ol>
    <li>确认使用 <strong>Notepad++ 8.9.8.1 或更高版本</strong>（数 GB 日志推荐使用 x64）。</li>
    <li>点击顶部菜单 <strong>插件（Plugins）→ 插件管理（Plugins Admin...）</strong>。</li>
    <li>搜索 <strong><code>LogRAM</code></strong>，勾选并点击 <strong>安装（Install）</strong>。</li>
    <li>像往常一样打开任意 <code>.log</code> / <code>.LOG</code> 文件，自动切换为 LogRAM 上下双栏工作区。</li>
  </ol>
  <p>官方插件列表已合并 <a href="https://github.com/notepad-plus-plus/nppPluginList/pull/1220">PR #1220</a> 与 <a href="https://github.com/notepad-plus-plus/nppPluginList/pull/1301">PR #1301</a>（v{v} 更新已提交 <a href="https://github.com/notepad-plus-plus/nppPluginList/pull/1329">PR #1329</a>）。若本机 NPP 列表尚未同步到 v{v}，可从 <a href="https://github.com/HBZHSN/LogRAM/releases/tag/{v}">Releases</a> 下载含 .NET 8 运行时的手动包解压到 <code>Notepad++/plugins/</code>。</p>
  <div class="shot-grid">
    <figure><img src="{asset('images/npp-light.png')}" alt="LogRAM Notepad++ 插件浅色中文界面" loading="lazy" /><figcaption>Notepad++ 插件（浅色中文界面）：上下双栏与五组工具栏。</figcaption></figure>
    <figure><img src="{asset('images/npp-dark.png')}" alt="LogRAM Notepad++ 插件深色界面" loading="lazy" /><figcaption>Notepad++ 插件（深色界面）：自动跟随 NPP 主题与语言。</figcaption></figure>
  </div>
</section>

<section class="sub-section">
  <h2>v{v} 全能力同步</h2>
  <ul>
    <li><strong>统一搜索引擎</strong>：纯文本、中文/Unicode 字节快搜、正则与全字符 <code>in(...);notin(...)</code> 高级弹窗。</li>
    <li><strong>完整排查体验</strong>：原文与结果三栏联动行号固定、结果区 <code>Ctrl+F</code> 二次查找、UTF-8 / GB2312 菜单同步、实时追加与导出。</li>
    <li><strong>SSH 远程 Linux 日志</strong>：工具栏 <strong>SSH</strong> 或 <code>Plugins → LogRAM → Open SSH log...</code>，默认 Native AOT 并支持 Python 自动回退。</li>
  </ul>
</section>
""",
        },
        # 4. SSH Remote Log Viewer
        {
            "lang": "zh",
            "route": "/zh/ssh-log-viewer/",
            "title": "SSH 远程 Linux 日志查看器（免下载）— LogRAM",
            "description": "在 Windows GUI、Notepad++ 与 MCP 中通过 SSH 直接浏览与搜索 Linux 远程大日志：内置 Native AOT 工作进程 + Python 自动回退，免下载与 cgroup 内存保护。",
            "jsonld": [software_jsonld(ctx)],
            "body": f"""
<section class="page-hero">
  <span class="eyebrow">Native AOT（默认）+ Python 自动回退 · GUI、Notepad++ 与 MCP</span>
  <h1>通过 SSH 直接搜索 Linux 远程大日志——无需下载</h1>
  <p class="lead">排查线上 Linux 服务器数 GB 日志时，无需再用 SCP/SFTP 拉回本地。<strong>LogRAM</strong> 沿用本机 OpenSSH 配置，在远端直接执行索引、SIMD 检索与实时追加。</p>
  <div class="cta-row">
    <a class="btn btn-primary" href="{href('/zh/download/')}">下载 LogRAM v{v}</a>
    <a class="btn btn-ghost" href="https://github.com/HBZHSN/LogRAM/blob/master/docs/ADR/001-ssh-remote-worker.md">阅读 SSH 架构决策 ADR</a>
  </div>
</section>

<section class="sub-section">
  <h2>Native AOT vs Python 远端工作进程（514.7 MiB Linux 日志实测）</h2>
  <p>默认部署内置的 <strong>Linux Native AOT 工作进程</strong>（支持 x64 / arm64），完整复用本地 C# SIMD 多核搜索引擎；若目标主机架构或 glibc 不兼容，该次连接自动回退至 <strong>Python 3.7+ 工作进程</strong>，底部状态栏实时显示实际方案与远端版本。</p>
  <div class="bento-card" style="max-width:720px;margin:18px 0">
    <div class="mini-bars">
      {ssh_bars}
    </div>
    <p class="disclosure-note">WSL2 Linux（Core Ultra 7 270K Plus）· 514.7 MiB 合成 ASCII 日志 · 热缓存 · 精确命中 183 行 · 6 次暖态查询中位数（含 stdio 往返）。打开耗时：Native AOT 401.6 ms · 优化后 Python 635.3 ms · 优化前 Python 1,418.7 ms。</p>
  </div>
</section>

<section class="sub-section">
  <h2>工作流程</h2>
  <ol>
    <li>自动读取 <code>%USERPROFILE%\\.ssh\\config</code>（含 <code>Include</code> 中的明确别名），调用系统 <code>ssh.exe</code> 沿用端口、用户、<code>IdentityFile</code>、<code>ProxyJump</code> 与 <code>ProxyCommand</code>。</li>
    <li>选定工作进程缓存在远端 <code>~/.cache/logram-ssh/</code>，每次连接校验 SHA-256 与版本，仅缺失或升级时原子上传（配合 <code>flock</code> 防并发冲突）。</li>
    <li>支持路径框实时前缀筛选（输入 <code>/var/log/a</code> 停顿 250 ms 自动列出匹配项），或在 MCP 中直接传入 <code>ssh://主机别名/var/log/app.log</code>。</li>
    <li>正文、行索引与查询全程留在远端，网络仅传输当前视口与受限匹配批次。</li>
  </ol>
</section>

<section class="sub-section">
  <h2>生产环境内存与流量保护</h2>
  <div class="table-wrap"><table>
    <thead><tr><th>保护项</th><th>具体机制</th></tr></thead>
    <tbody>
      <tr><td>远端内存预算</td><td>同时受 Linux 可用内存与 cgroup v1/v2 剩余额度约束，强制预留 <strong>20% 或 64 MiB（取较大值）</strong>。</td></tr>
      <tr><td>全量滚动条与自动续页</td><td>展示完整命中数并按总数规划滚动条；向下滚动或直接拖到底部会自动逐批续传（每批最多约 <strong>10 MiB</strong>）。</td></tr>
      <tr><td>二次查找「全部」</td><td>结果区 <code>Ctrl+F</code> 二次查找点击「全部」时自动续传剩余远程匹配（支持取消）后再完整筛选。</td></tr>
      <tr><td>单行上限与状态遥测</td><td>单行超过 <strong>16 KiB</strong> 标记截断，目录最多 1,000 项；状态栏空闲每 2 秒刷新远端可用内存与工作进程 RSS。</td></tr>
      <tr><td>标签生命周期</td><td>关闭远程标签（或 MCP <code>close_log</code>）立即结束 SSH 工作进程并释放全部远端内存。</td></tr>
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
            "description": "只读全内存 SIMD 日志 MCP 服务，支持 Claude、Codex、Cursor 与 VS Code：AI 工具调用快 12.7 倍、省 23% Tokens，支持本地与 ssh:// 远程日志。",
            "jsonld": [
                software_jsonld(ctx),
                faq_jsonld([
                    ("为什么 AI Agent 需要 LogRAM-mcp 而不是反复 shell grep？", "数 GB 日志反复 grep 会重复扫盘且容易撑爆上下文。LogRAM-mcp 一次加载常驻内存，1 GB 缓存检索 27 ms、5 GB 仅 85.7 ms、读 50 行仅 0.15 ms，10 轮配对实测工具耗时快 12.7 倍、tokens 省 23%。"),
                    ("LogRAM-mcp 支持直接分析远端 Linux SSH 日志吗？", "支持。直接将 ssh://主机别名/var/log/app.log 作为 path 参数传入即可，沿用本机 OpenSSH 配置，默认 Native AOT 并在不可用时自动回退 Python。"),
                ]),
            ],
            "body": f"""
<section class="page-hero">
  <span class="eyebrow">Model Context Protocol · 支持本地与 SSH 远程日志</span>
  <h1>面向 AI Coding Agent 的数 GB 日志 MCP 服务</h1>
  <p class="lead"><strong>LogRAM-mcp</strong> 为 Claude、Codex、Cursor、Windsurf、VS Code 与 OpenCode 提供毫秒级大日志检索与按行精读——同时支持本地文件与 <code>ssh://</code> 远程 Linux 日志。</p>
  <div class="stats-grid">
    <div class="stat-card"><div class="stat-value">{ag['paired_median_ratio']:.1f}×</div><div class="stat-label">AI 工具调用提速（10/10 轮胜出）</div></div>
    <div class="stat-card"><div class="stat-value">−23.3%</div><div class="stat-label">新鲜 Tokens 节省（4.33M vs 5.65M）</div></div>
    <div class="stat-card"><div class="stat-value">27.0 ms</div><div class="stat-label">1 GB 缓存态 <code>search_log</code>（5 GB 85.7 ms）</div></div>
    <div class="stat-card"><div class="stat-value">0.15 ms</div><div class="stat-label">5 GB 缓存态 <code>read_log</code>（50 行）</div></div>
  </div>
</section>

<section class="sub-section">
  <h2>AI Agent 配对实测（Darwin 180B，10 轮）</h2>
  <div class="chart-panel" style="margin:18px 0">
    {theme_img(asset, 'images/charts/bench-agent-zh-dark.svg', 'images/charts/bench-agent-zh-light.svg', 'AI Agent 10 轮配对实测对比图')}
  </div>
  <p>在 1.43 GB（978 万行）真实日志上的 10 轮配对测试中，LogRAM MCP 将每轮工具耗时中位数从 <strong>58.01 秒降至 5.02 秒</strong>，总 tokens 降低 <strong>23.3%</strong>，模型化费用降低 <strong>24.5%</strong>（¥3.76 对 ¥4.98）。<a href="{href('/zh/benchmarks/')}">查看完整逐轮明细 →</a></p>
</section>

<section class="sub-section">
  <h2>四个只读工具（本地 + <code>ssh://</code>）</h2>
  <div class="table-wrap"><table>
    <thead><tr><th>工具名</th><th>功能说明</th></tr></thead>
    <tbody>
      <tr><td><code>search_log</code></td><td>支持本地路径或 <code>ssh://主机/路径</code>，支持纯文本、正则、<code>include_any</code>（OR）、<code>include_all</code>（AND）、<code>exclude</code>（NOT）、行号范围、上下文、<code>max_results</code> 与增量 <code>refresh</code>。</td></tr>
      <tr><td><code>read_log</code></td><td>直接从内存缓存或活跃 SSH 会话按行号精读 1–2,000 行上下文。</td></tr>
      <tr><td><code>list_open_logs</code></td><td>查看已缓存路径、总行数、实际 <code>sshBackend</code> / <code>sshWorkerVersion</code> 与内存占用。</td></tr>
      <tr><td><code>close_log</code></td><td>释放指定或全部缓存日志并关闭对应 SSH 会话，绝不修改源文件。</td></tr>
    </tbody>
  </table></div>
</section>

<section class="sub-section">
  <h2>快速接入配置</h2>
  <h3>方式一：Windows 免依赖单文件（推荐）</h3>
  <p>下载 <a href="https://github.com/HBZHSN/LogRAM/releases/download/{v}/LogRAM-mcp.exe">LogRAM-mcp.exe</a> 并加入 MCP 客户端配置：</p>
  {code_box('{\n  "mcpServers": {\n    "logram": {\n      "command": "C:\\\\path\\\\to\\\\LogRAM-mcp.exe"\n    }\n  }\n}', '复制')}
  <h3>直接分析远端 Linux 日志（SSH）</h3>
  <p>在 <code>path</code> 中传入 <code>ssh://主机别名/绝对路径</code> 即可复用本机 OpenSSH 配置，默认 Native 不可用时自动回退 Python；设置环境变量 <code>LOGRAM_SSH_BACKEND=python</code> 可强制使用 Python。单次 SSH 回传上限约 1 MiB（单行 16 KiB）。</p>
  {code_box('{\n  "path": "ssh://prod/var/log/app.log",\n  "query": "ERROR",\n  "max_results": 20,\n  "before": 1,\n  "after": 1\n}', '复制')}
  <h3>方式二：跨平台 .NET Tool 源码打包</h3>
  <p><code>LogRAM.Core</code> 与 <code>LogRAM-mcp</code> 面向跨平台 <code>net8.0</code>（Windows / macOS / Linux），NuGet 与官方 MCP Registry 清单见 <a href="https://github.com/HBZHSN/LogRAM/blob/master/LogRAM-mcp/README.md"><code>LogRAM-mcp/README.md</code></a>。</p>
</section>
""",
        },
        # 6. Benchmarks
        {
            "lang": "zh",
            "route": "/zh/benchmarks/",
            "title": "LogRAM 性能基准测试（1 GB / 5 GB 对比）",
            "description": "公开可复现的 LogRAM 性能测试报告：100 MB/1 GB/5 GB 36.4 GB/s SIMD 检索、13.3× 对比 ripgrep、AI Agent 10 轮配对与 SSH Native AOT 实测。",
            "jsonld": [software_jsonld(ctx)],
            "body": f"""
<section class="page-hero">
  <span class="eyebrow">公开可复现 · 明确区分实测、外推与模型化推算</span>
  <h1>LogRAM 性能基准测试</h1>
  <p class="lead">透明展示 <strong>LogRAM</strong> 全内存 SIMD 引擎、<strong>LogRAM-mcp</strong> AI Agent 配对实测、<strong>Linux SSH 工作进程</strong>与 <strong>Notepad++ 3.06 GB</strong> 实机验证，并如实披露内存占用。</p>
</section>

<section class="sub-section">
  <h2>1. 自动化搜索引擎测试套件（100 MB / 1 GB / 5 GB）</h2>
  <div class="chart-panel" style="margin:18px 0">
    {theme_img(asset, 'images/charts/bench-search-zh-dark.svg', 'images/charts/bench-search-zh-light.svg', 'LogRAM 对比 ripgrep 100 次检索总耗时图表')}
  </div>
  {bench_html}
</section>

<section class="sub-section">
  <h2>2. AI Agent 配对实测：LogRAM MCP vs Shell 搜索（10 轮）</h2>
  <p>2026-12-11 在同一份 1.43 GB（9,779,455 行）真实日志上，由同一模型（<code>local/darwin-180b#xhigh</code>）每轮并发运行两组子代理回答相同 4 题多搜索考卷：一组仅用 LogRAM MCP，另一组禁用 MCP、仅用 shell（<code>rg</code>）+ 小范围读行。所有数字由 OpenCode 会话记录直接复算（不取总墙钟——本地推理速度不稳定）。</p>
  <div class="chart-panel" style="margin:18px 0">
    {theme_img(asset, 'images/charts/bench-agent-zh-dark.svg', 'images/charts/bench-agent-zh-light.svg', 'AI Agent 10 轮配对实测对比图表')}
  </div>
  <div class="table-wrap"><table>
    <thead><tr><th>指标（10 轮配对）</th><th>LogRAM MCP</th><th>Shell 基线</th><th>差异</th></tr></thead>
    <tbody>
      <tr><td>工具耗时（每轮中位数；MCP 10/10 轮胜出）</td><td class="num"><strong>{ag['mcp_median_s']:.2f} 秒</strong></td><td class="num">{ag['base_median_s']:.2f} 秒</td><td class="num"><span class="badge-win">配对中位比 {ag['paired_median_ratio']:.1f}×</span></td></tr>
      <tr><td>工具耗时总量（执行区间并集）</td><td class="num"><strong>{ag['mcp_total_s']:.1f} 秒</strong></td><td class="num">{ag['base_total_s']:.1f} 秒</td><td class="num">−93.5%</td></tr>
      <tr><td>新鲜 Tokens（输入 + 输出 + 推理）</td><td class="num"><strong>{ag['mcp_tokens']:,}</strong></td><td class="num">{ag['base_tokens']:,}</td><td class="num"><span class="badge-win">{ag['tokens_delta_pct']:.1f}%</span></td></tr>
      <tr><td>模型化费用（输入 ¥0.80/M · 输出及推理 ¥2.70/M，推算）</td><td class="num"><strong>¥{ag['mcp_cost']:.2f}</strong></td><td class="num">¥{ag['base_cost']:.2f}</td><td class="num"><span class="badge-win">{ag['cost_delta_pct']:.1f}%</span></td></tr>
      <tr><td>总步数</td><td class="num">{ag['mcp_steps']}</td><td class="num">{ag['base_steps']}</td><td class="num">{ag['steps_delta_pct']:.1f}%</td></tr>
    </tbody>
  </table></div>
  <h3>逐轮明细（源自 <code>agent-benchmark-2026-12-11.json</code>）</h3>
  {agent_rounds}
  <p class="disclosure-note">* 第 6 轮基线 347.4 秒为一条误用 <code>rg</code> 输出约 251 MB 被截断的离群值，剔除后基线中位数仍约 58 秒、10/10 方向不变。每轮 MCP 结束均调用 <code>close_log</code>，故每轮均计入约 1.5 GB 重载时间。详见 <a href="https://github.com/HBZHSN/LogRAM/blob/master/benchmarks/RESULTS.md">benchmarks/RESULTS.md</a>。</p>
</section>

<section class="sub-section">
  <h2>3. Linux SSH 工作进程与中文快搜实测</h2>
  <div class="card-grid">
    <div class="card">
      <h3>SSH Native AOT vs Python（514.7 MiB Linux 日志）</h3>
      <div class="mini-bars" style="margin-top:12px">{ssh_bars}</div>
      <p class="disclosure-note">WSL2 Ubuntu · 精确命中 183 行 · 热缓存。打开耗时：Native AOT 401.6 ms · 优化后 Python 635.3 ms · 优化前 Python 1,418.7 ms。</p>
    </div>
    <div class="card">
      <h3>真实 3.06 GB Notepad++ 宿主验证与中文检索</h3>
      <ul>
        <li><strong>Notepad++ 8.9.8.1 x64 打开 3.06 GB（2,121 万行）</strong>：加载 <code>3.674 秒</code>，检索 <code>45–72 ms</code>，NPP 编辑缓冲仅 <code>105 字节</code>（工作集 <code>77.5 MiB</code>），LogRAM 后台 <code>3,514.8 MiB</code>（<a href="https://github.com/HBZHSN/LogRAM/blob/master/LogRAM.Npp/VALIDATION.md">VALIDATION.md</a>）。</li>
        <li><strong>中文忽略大小写快搜（199 MB / 220 万行）</strong>：本地搜索 <code>委托失败</code> 约 <code>24 ms</code>，Native SSH 约 <code>20 ms</code>（v1.6.2 升级前约 <code>470 ms</code>）。</li>
      </ul>
    </div>
  </div>
</section>

<section class="sub-section">
  <h2>在本机一键复现</h2>
  {code_box("git clone https://github.com/HBZHSN/LogRAM.git\ncd LogRAM\n.\\benchmarks\\run-benchmark.ps1 -Sizes '100MB','1GB','5GB'\n\n# 直接对本机任意大日志执行只读基准测试：\nLogRAM-cli.exe --benchmark 'C:\\path\\large.log' --repeat 100", '复制')}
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
<section class="page-hero">
  <span class="eyebrow">工具选型对比</span>
  <h1>LogRAM vs klogg / glogg</h1>
  <p class="lead"><strong>LogRAM</strong> 与 <strong>klogg</strong>（glogg 的高速 SIMD 继承者）都是开源数 GB 日志查看器。核心分水岭在于<strong>全内存极速缓存 vs 低内存磁盘索引</strong>与生态集成能力。</p>
</section>

<section class="sub-section">
  <h2>架构与能力对照</h2>
  <div class="table-wrap"><table>
    <thead><tr><th>对比维度</th><th>LogRAM</th><th>klogg / glogg</th></tr></thead>
    <tbody>
      <tr><td>支持平台</td><td>Windows（GUI 与 NPP 插件）；CLI/MCP 源码跨平台</td><td>Windows、macOS、Linux（GUI）</td></tr>
      <tr><td>存储模型</td><td>本地全文 + 行索引驻留内存（约 1.15–1.3× 体积）</td><td>基于磁盘索引（内存占用极低）</td></tr>
      <tr><td>1–5 GB 反复检索</td><td>中位数 <strong>36.5–197.7 ms</strong>（35+ GB/s 内存吞吐）</td><td>较快，受磁盘与 OS 页缓存限制</td></tr>
      <tr><td>Notepad++ 深度集成</td><td>支持（官方 Plugins Admin 自动接管 <code>.log</code>）</td><td>不支持</td></tr>
      <tr><td>SSH 远程 Linux 日志</td><td>内置 Native AOT（默认）+ Python 自动回退</td><td>不支持（需外部挂载或下载）</td></tr>
      <tr><td>跨搜索时间线固定</td><td>三栏同步固定时间线 + 结果区 <code>Ctrl+F</code> 二次查找</td><td>书签 / 过滤视图</td></tr>
      <tr><td>AI Agent MCP 服务</td><td>内置 <code>LogRAM-mcp</code>（本地 + <code>ssh://</code>）</td><td>不支持</td></tr>
      <tr><td>开源协议</td><td>MIT</td><td>GPL-3.0</td></tr>
    </tbody>
  </table></div>
  <div class="card-grid">
    <div class="card"><h3>何时优先选 klogg</h3><p>日常使用 macOS / Linux 桌面，或在内存受限机器上查看 20 GB+ 文件且不希望文件常驻内存时，选 <strong>klogg</strong>。</p></div>
    <div class="card"><h3>何时优先选 LogRAM</h3><p>在 Windows 上内存充裕，追求 1–5 GB 日志数十至两百毫秒级反复检索，或需要 Notepad++ 自动接管、SSH 免下载与 AI Agent MCP 时，选 <strong>LogRAM</strong>。</p></div>
  </div>
</section>
""",
        },
        # 8. Compare LogExpert
        {
            "lang": "zh",
            "route": "/zh/compare/logexpert/",
            "title": "LogRAM vs LogExpert 日志查看器对比",
            "description": "客观对比 LogRAM 与 LogExpert：SIMD 多核大文件检索速度、SSH Native 远程查看、Notepad++ 插件、CLI 命令行与 AI Agent MCP 服务。",
            "jsonld": [software_jsonld(ctx)],
            "body": f"""
<section class="page-hero">
  <span class="eyebrow">工具选型对比</span>
  <h1>LogRAM vs LogExpert</h1>
  <p class="lead"><strong>LogExpert</strong> 以列解析器（Columnizer）插件生态闻名；<strong>LogRAM</strong> 聚焦现代 .NET 8 下的数 GB 极速检索、Notepad++ 集成、SSH 远程 Linux 日志与 AI/CLI 自动化。</p>
</section>

<section class="sub-section">
  <h2>核心差异一览</h2>
  <div class="table-wrap"><table>
    <thead><tr><th>对比维度</th><th>LogRAM</th><th>LogExpert</th></tr></thead>
    <tbody>
      <tr><td>搜索引擎</td><td>.NET 8 字节级 SIMD + 内存多核并行</td><td>磁盘缓冲 .NET 搜索</td></tr>
      <tr><td>数 GB 反复查询</td><td>1 GB <strong>36.5 ms</strong> / 5 GB <strong>197.7 ms</strong> 中位数</td><td>数 GB 文件响应较慢</td></tr>
      <tr><td>结构化列解析插件</td><td>聚焦纯文本 / 中文 / 正则 / 组合过滤</td><td>内置成熟 Columnizer 生态</td></tr>
      <tr><td>Notepad++ 插件</td><td>官方 Plugins Admin 支持</td><td>不支持</td></tr>
      <tr><td>SSH 远程 Linux 日志</td><td>内置 Native AOT + Python 免下载工作进程</td><td>依赖 SFTP / 第三方插件</td></tr>
      <tr><td>CLI 与 MCP</td><td>共用同一引擎（支持 <code>ssh://</code> MCP）</td><td>仅 GUI</td></tr>
      <tr><td>分发形态</td><td>单文件便携 EXE（免安装）</td><td>安装包 / ZIP</td></tr>
    </tbody>
  </table></div>
  <div class="card-grid">
    <div class="card"><h3>何时优先选 LogExpert</h3><p>团队高度依赖现成 LogExpert Columnizer 列解析插件时，继续沿用 LogExpert 更省心。</p></div>
    <div class="card"><h3>何时优先选 LogRAM</h3><p>更看重数 GB 反复查询速度、Notepad++ 无感接管、SSH 远程 Linux 日志或 AI/CLI 流水线时，选 <strong>LogRAM</strong>。</p></div>
  </div>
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
<section class="page-hero">
  <span class="eyebrow">Notepad++ 大文件方案</span>
  <h1>LogRAM 插件 vs 原生 Notepad++</h1>
  <p class="lead">无需放弃习惯的 Notepad++。<strong>LogRAM 插件</strong>接管只读大 <code>.log</code> 文件查看，普通代码与小文本继续由 Notepad++ 原生编辑。</p>
</section>

<section class="sub-section">
  <h2>安装插件前后的直观变化</h2>
  <div class="table-wrap"><table>
    <thead><tr><th>使用场景</th><th>原生 Notepad++</th><th>Notepad++ + LogRAM 插件</th></tr></thead>
    <tbody>
      <tr><td>打开 3.06 GB <code>.log</code></td><td>常提示文件过大或界面长时间无响应</td><td><strong>3.67 秒</strong>完成索引，NPP 自身仅 <strong>77.5 MiB</strong>（缓冲 105 B）</td></tr>
      <tr><td>反复搜索关键词</td><td>数分钟或卡顿</td><td>2,121 万行 <strong>45–72 ms</strong> 完成检索</td></tr>
      <tr><td>文件编辑</td><td>完整 Scintilla 编辑器</td><td>只读保护（按 <code>Ctrl+Alt+L</code> 随时切回原生编辑器）</td></tr>
      <tr><td>SSH 远程日志</td><td>NppFTP 需先下载整份文件</td><td>内置 Native AOT + Python 远端工作进程，免下载</td></tr>
      <tr><td>结果分析</td><td>基础查找结果栏</td><td>三栏同步固定时间线 + 结果内 <code>Ctrl+F</code> 二次查找 + UTF-8 导出</td></tr>
    </tbody>
  </table></div>
  <div class="cta-row" style="margin-top:20px">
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
            "description": f"LogRAM {v} 速查文档：GUI 与 Notepad++ 快捷键、in/notin 全字符转义语法、CLI 参数示例、SSH 配置与源码架构链接。",
            "jsonld": [software_jsonld(ctx)],
            "body": f"""
<section class="page-hero">
  <span class="eyebrow">使用文档 · v{v}</span>
  <h1>LogRAM 使用文档与速查手册</h1>
  <p class="lead">汇总独立 GUI、Notepad++ 插件、CLI 命令行、SSH 远程与 MCP 服务的常用语法、快捷键和深度文档入口。</p>
</section>

<section class="sub-section">
  <h2>高级包含 / 排除语法</h2>
  <p>在独立 GUI、Notepad++ 插件与 CLI 中完全通用。关键词支持中文、Emoji 与任意字符；手写包含 <code>, ; ( ) \\</code> 的关键词时可用 <code>\\, \\; \\( \\) \\\\</code> 转义：</p>
  {code_box('in(error,warning);notin(retry,ignored)', '复制')}
</section>

<section class="sub-section">
  <h2>常用快捷键（GUI 与 Notepad++ 插件）</h2>
  <div class="table-wrap"><table>
    <thead><tr><th>快捷键</th><th>功能</th></tr></thead>
    <tbody>
      <tr><td><code>Ctrl+F</code></td><td>聚焦搜索框（焦点在搜索结果区时弹出浮动二次查找条）</td></tr>
      <tr><td><code>Ctrl+G</code></td><td>跳转到指定行号</td></tr>
      <tr><td><code>F3</code> / <code>Shift+F3</code></td><td>下一个 / 上一个搜索结果</td></tr>
      <tr><td><code>Ctrl+Alt+L</code></td><td>在 LogRAM 与普通 Notepad++ 编辑区之间切换（插件版，可自定义）</td></tr>
      <tr><td><code>Esc</code></td><td>取消当前加载/搜索，或关闭浮动查找条</td></tr>
    </tbody>
  </table></div>
  <p>点击搜索结果或原文区行号（也可右键选择「固定此行」）即可将关键行按原始行号升序固定至右侧时间线。</p>
</section>

<section class="sub-section">
  <h2>命令行速查（<code>LogRAM-cli</code>）</h2>
  {code_box("# 组合 OR / AND / NOT、上下文与 JSON 输出\nLogRAM-cli.exe app.log --any error --any warning --all orderId=42 --exclude retry --context 3 --max-count 100 --json\n\n# 仅统计指定行号区间内的命中数量\nLogRAM-cli.exe app.log timeout --start-line 100000 --end-line 200000 --count-only\n\n# 对本机任意日志运行内置只读基准测试\nLogRAM-cli.exe --benchmark app.log --repeat 100 --json", '复制')}
</section>

<section class="sub-section">
  <h2>仓库深度文档</h2>
  <ul>
    <li><a href="https://github.com/HBZHSN/LogRAM/blob/master/docs/GUIDE.zh-CN.md">完整使用指南（中文）</a> · <a href="https://github.com/HBZHSN/LogRAM/blob/master/docs/GUIDE.md">Complete Guide (English)</a></li>
    <li><a href="https://github.com/HBZHSN/LogRAM/blob/master/LogRAM.Npp/README.md">Notepad++ 插件详细说明</a> · <a href="https://github.com/HBZHSN/LogRAM/blob/master/LogRAM-mcp/README.md">MCP 服务说明</a></li>
    <li><a href="https://github.com/HBZHSN/LogRAM/blob/master/docs/ARCHITECTURE.md">架构说明</a> · <a href="https://github.com/HBZHSN/LogRAM/blob/master/docs/ADR/001-ssh-remote-worker.md">ADR-001 SSH 工作进程</a> · <a href="https://github.com/HBZHSN/LogRAM/blob/master/docs/ADR/002-notepad-host-worker.md">ADR-002 Notepad++ 宿主集成</a></li>
    <li><a href="https://github.com/HBZHSN/LogRAM/blob/master/LogRAM.Npp/VALIDATION.md">Notepad++ 3.06 GB 验证记录</a> · <a href="https://github.com/HBZHSN/LogRAM/blob/master/benchmarks/RESULTS.md">完整性能基准报告</a></li>
  </ul>
</section>
""",
        },
        # 11. Download
        {
            "lang": "zh",
            "route": "/zh/download/",
            "title": f"下载 LogRAM {v} — 便携版、插件与 MCP",
            "description": f"下载 LogRAM {v}：Windows 单文件 GUI、框架依赖版、Notepad++ Plugins Admin 插件（x64/x86）、CLI 与 MCP（附 SHA256）。",
            "jsonld": [software_jsonld(ctx)],
            "body": f"""
<section class="page-hero">
  <span class="eyebrow">最新版本 v{v} · Windows 10 1809+ · MIT 开源</span>
  <h1>下载 LogRAM v{v}</h1>
  <p class="lead">独立程序均为单文件绿色便携版，下载即用；主程序与 Notepad++ 插件已合并至同一个 GitHub Release。</p>
</section>

<section class="sub-section">
  <div class="download-hero-grid">
    <div class="dl-card featured">
      <div>
        <span class="eyebrow">推荐 · 开箱即用</span>
        <h3>独立 Windows GUI</h3>
        <p>自包含 x64 单文件（已内置 .NET 8 运行时及 Linux x64/arm64 SSH 工作进程）。</p>
        <div class="dl-meta">LogRAM-win-x64.exe · SHA-256: 841f58e4…d87fc0</div>
      </div>
      <a class="btn btn-primary" href="https://github.com/HBZHSN/LogRAM/releases/download/{v}/LogRAM-win-x64.exe">{dl_icon} 下载 x64 单文件</a>
    </div>
    <div class="dl-card">
      <div>
        <span class="eyebrow">官方 Plugins Admin</span>
        <h3>Notepad++ 插件</h3>
        <p>在 Notepad++ 8.9.8.1+ 中打开 <strong>插件 → 插件管理 → LogRAM</strong> 一键安装，或下载手动 x64 包。</p>
        <div class="dl-meta">LogRAM.Npp-{v}-x64.zip · 内置 .NET 8 运行时</div>
      </div>
      <a class="btn btn-ghost" href="https://github.com/HBZHSN/LogRAM/releases/download/{v}/LogRAM.Npp-{v}-x64.zip">{dl_icon} 下载插件 x64 ZIP</a>
    </div>
  </div>
</section>

<section class="sub-section">
  <h2>全部独立程序（v{v}）</h2>
  <div class="table-wrap"><table>
    <thead><tr><th>文件</th><th>下载链接</th><th>运行环境</th><th>SHA-256（前/后 6 位）</th></tr></thead>
    <tbody>
      <tr><td><strong>独立 GUI（推荐）</strong></td><td><a href="https://github.com/HBZHSN/LogRAM/releases/download/{v}/LogRAM-win-x64.exe">LogRAM-win-x64.exe</a></td><td>自包含（内置 .NET 8）</td><td><code>841f58e4…d87fc0</code></td></tr>
      <tr><td>独立 GUI（框架依赖版，约 14 MB）</td><td><a href="https://github.com/HBZHSN/LogRAM/releases/download/{v}/LogRAM-win-x64-fd.exe">LogRAM-win-x64-fd.exe</a></td><td>需预装 .NET 8 Desktop Runtime</td><td><code>77b4bd9a…2d98ec</code></td></tr>
      <tr><td>命令行工具（CLI）</td><td><a href="https://github.com/HBZHSN/LogRAM/releases/download/{v}/LogRAM-cli.exe">LogRAM-cli.exe</a></td><td>自包含单文件</td><td><code>7ae2f8f1…99bd25</code></td></tr>
      <tr><td>AI Agent MCP 服务</td><td><a href="https://github.com/HBZHSN/LogRAM/releases/download/{v}/LogRAM-mcp.exe">LogRAM-mcp.exe</a></td><td>自包含单文件</td><td><code>439bc9a7…755624</code></td></tr>
    </tbody>
  </table></div>
</section>

<section class="sub-section">
  <h2>Notepad++ 插件压缩包（v{v}）</h2>
  <div class="table-wrap"><table>
    <thead><tr><th>压缩包</th><th>下载链接</th><th>说明</th></tr></thead>
    <tbody>
      <tr><td>手动包 x64（推荐）</td><td><a href="https://github.com/HBZHSN/LogRAM/releases/download/{v}/LogRAM.Npp-{v}-x64.zip">LogRAM.Npp-{v}-x64.zip</a></td><td>含 .NET 8 运行时，解压 <code>LogRAM.Npp</code> 至 <code>plugins/</code></td></tr>
      <tr><td>手动包 x86（32 位 NPP）</td><td><a href="https://github.com/HBZHSN/LogRAM/releases/download/{v}/LogRAM.Npp-{v}-x86.zip">LogRAM.Npp-{v}-x86.zip</a></td><td>含 .NET 8 运行时</td></tr>
      <tr><td>全部 8 个资产与更新日志</td><td><a href="https://github.com/HBZHSN/LogRAM/releases/tag/{v}">GitHub Release v{v}</a></td><td>包含 <code>*-plugin-admin.zip</code></td></tr>
    </tbody>
  </table></div>
</section>

<section class="sub-section">
  <h2>系统要求与包管理器清单</h2>
  <ul>
    <li>Windows 10 1809（build 17763）或更高版本；数 GB 日志建议使用 x64。</li>
    <li>Notepad++ 插件要求 Notepad++ 8.9.8.1+，且架构（x64 / x86）须与宿主一致。</li>
    <li>本机需有约文件体积 1.15–1.3 倍的空闲物理内存（多标签页会累加）。</li>
    <li>已校验的 WinGet / Scoop 清单见 <a href="https://github.com/HBZHSN/LogRAM/tree/master/packaging"><code>packaging/</code></a>；跨平台 MCP .NET Tool 打包见 <a href="https://github.com/HBZHSN/LogRAM/tree/master/LogRAM-mcp"><code>LogRAM-mcp/</code></a>。</li>
  </ul>
</section>
""",
        },
    ]
