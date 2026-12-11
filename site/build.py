#!/usr/bin/env python3
"""Zero-dependency bilingual static site generator for LogRAM (GitHub Pages)."""

from __future__ import annotations

import html
import json
import os
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

from pages_en import build_en_pages
from pages_zh import build_zh_pages

ROOT = Path(__file__).resolve().parent.parent
SITE_DIR = Path(__file__).resolve().parent
OUT_DIR = SITE_DIR / "_site"

SITE_URL = os.environ.get("SITE_URL", "https://hbzhsn.github.io/LogRAM").rstrip("/")
BASE_PATH = urlparse(SITE_URL).path.rstrip("/")
GSC_VERIFICATION = os.environ.get("GSC_VERIFICATION", "").strip()
BING_VERIFICATION = os.environ.get("BING_VERIFICATION", "").strip()


def _props_version() -> str:
    """产品版本号唯一来源：仓库根 Directory.Build.props 的 <Version>。"""
    text = (ROOT / "Directory.Build.props").read_text(encoding="utf-8-sig")
    match = re.search(r"<Version>([\d.]+)</Version>", text)
    if not match:
        raise SystemExit("未在 Directory.Build.props 中找到 <Version>。")
    return match.group(1)


# 官网版本号默认跟随唯一版本源；GitHub Pages 工作流将其设为最新已发布 Release，
# 使下载链接始终指向已存在的发行资产。本地构建可用 LOGRAM_RELEASE_VERSION 覆盖。
VERSION = os.environ.get("LOGRAM_RELEASE_VERSION", "").strip() or _props_version()


def href(route: str) -> str:
    """Convert canonical route like '/mcp/' into base-path-aware URL."""
    if route == "/":
        return f"{BASE_PATH}/" if BASE_PATH else "/"
    return f"{BASE_PATH}{route}"


def asset(rel: str) -> str:
    rel = rel.lstrip("/")
    return f"{BASE_PATH}/{rel}" if BASE_PATH else f"/{rel}"


def full_url(route: str) -> str:
    if route == "/":
        return f"{SITE_URL}/"
    return f"{SITE_URL}{route}"


def load_benchmarks() -> dict:
    p = ROOT / "benchmarks" / "results.json"
    if not p.exists():
        return {"environment": {}, "benchmarks": []}
    return json.loads(p.read_text(encoding="utf-8-sig"))


def render_bench_tables(data: dict, lang: str) -> str:
    rows = data.get("benchmarks", [])
    env = data.get("environment", {})
    if not rows:
        return ""

    if lang == "zh":
        t1 = [
            '<div class="table-wrap"><table><thead><tr>'
            "<th>文件大小</th><th>行数</th><th>首次加载</th><th>单次搜索</th>"
            "<th>100 次连续总耗时</th><th>100 次中位数</th><th>有效吞吐量</th><th>正则搜索</th><th>内存 RSS / 峰值</th>"
            "</tr></thead><tbody>"
        ]
        t2 = [
            '<div class="table-wrap"><table><thead><tr>'
            "<th>文件大小</th><th>工具</th><th>单次纯文本</th><th>单次忽略大小写</th>"
            "<th>正则</th><th>重复查询中位数</th><th>100 次查询总耗时（含 LogRAM 首次加载）</th>"
            "</tr></thead><tbody>"
        ]
        t3 = [
            '<div class="table-wrap"><table><thead><tr>'
            "<th>文件大小</th><th>首次 search_log（冷加载）</th><th>缓存态 search_log 中位数</th><th>缓存态 read_log（50 行）</th><th>命中数</th>"
            "</tr></thead><tbody>"
        ]
    else:
        t1 = [
            '<div class="table-wrap"><table><thead><tr>'
            "<th>File Size</th><th>Lines</th><th>Initial Load</th><th>Single Search</th>"
            "<th>100x Repeated Total</th><th>100x Median</th><th>Throughput</th><th>Regex</th><th>Working Set / Peak</th>"
            "</tr></thead><tbody>"
        ]
        t2 = [
            '<div class="table-wrap"><table><thead><tr>'
            "<th>File Size</th><th>Tool</th><th>Single Plain</th><th>Single CI</th>"
            "<th>Regex</th><th>Repeated Median</th><th>100-Query Total (Incl. 1x Load)</th>"
            "</tr></thead><tbody>"
        ]
        t3 = [
            '<div class="table-wrap"><table><thead><tr>'
            "<th>File Size</th><th>First search_log (Cold Load)</th><th>Cached search_log Median</th><th>Cached read_log (50 lines)</th><th>Matches</th>"
            "</tr></thead><tbody>"
        ]

    rg_label = html.escape(str(env.get("ripgrep") or "ripgrep"))
    for r in rows:
        lbl = html.escape(str(r["label"]))
        l = r["logram"]
        m = r["mcp"]
        g = r.get("ripgrep")
        t1.append(
            f"<tr><td><strong>{lbl}</strong></td><td>{l['lineCount']:,}</td><td>{l['loadMs']} ms</td>"
            f"<td>{l['singlePlainMs']} ms</td><td><strong>{l['repeatTotalMs']} ms</strong></td>"
            f"<td><strong>{l['repeatMedianMs']} ms</strong></td><td><strong>{l['repeatThroughputGBps']} GB/s</strong></td>"
            f"<td>{l['regexMs']} ms</td><td>{l['workingSetMiB']} / {l['peakWorkingSetMiB']} MiB</td></tr>"
        )
        if g:
            total_with_load = round(l["loadMs"] + l["repeatTotalMs"], 1)
            speedup = round(g["Projected100Ms"] / total_with_load, 1) if total_with_load > 0 else 0
            faster_lbl = f"约快 {speedup}x" if lang == "zh" else f"~{speedup}x faster"
            extrap_lbl = "按实测外推" if lang == "zh" else "extrapolated"
            t2.append(
                f"<tr><td><strong>{lbl}</strong></td><td><strong>LogRAM</strong></td>"
                f"<td>{l['singlePlainMs']} ms</td><td>{l['singleCiMs']} ms</td><td>{l['regexMs']} ms</td>"
                f"<td><strong>{l['repeatMedianMs']} ms</strong></td>"
                f"<td><strong>{total_with_load} ms</strong> ({faster_lbl})</td></tr>"
            )
            t2.append(
                f"<tr><td>{lbl}</td><td>{rg_label}</td>"
                f"<td>{g['SinglePlainMs']} ms</td><td>{g['SingleCiMs']} ms</td><td>{g['RegexMs']} ms</td>"
                f"<td>{g['MedianMs']} ms</td><td>~{g['Projected100Ms']} ms ({extrap_lbl})</td></tr>"
            )
        t3.append(
            f"<tr><td><strong>{lbl}</strong></td><td>{m['ColdSearchMs']} ms</td>"
            f"<td><strong>{m['WarmSearchMedianMs']} ms</strong></td>"
            f"<td><strong>{m['ReadLinesMedianMs']} ms</strong></td><td>{m['MatchCount']:,}</td></tr>"
        )

    t1.append("</tbody></table></div>")
    t2.append("</tbody></table></div>")
    t3.append("</tbody></table></div>")

    env_note = (
        f"实测环境：{html.escape(str(env.get('cpu','')))} · {env.get('totalRamGiB','')} GiB RAM · "
        f"{html.escape(str(env.get('os','')))} · .NET SDK {html.escape(str(env.get('dotnetSdk','')))}（热页缓存合成结构化 UTF-8 日志）。"
        if lang == "zh"
        else f"Measured on {html.escape(str(env.get('cpu','')))} · {env.get('totalRamGiB','')} GiB RAM · "
             f"{html.escape(str(env.get('os','')))} · .NET SDK {html.escape(str(env.get('dotnetSdk','')))} (warm OS page cache, deterministic UTF-8 logs)."
    )

    if lang == "zh":
        return (
            f'<div class="callout">{env_note}</div>'
            f"<h3>1. LogRAM 内存引擎：加载、100 次连续查询与内存占用</h3>{''.join(t1)}"
            f"<h3>2. 反复交互检索对照：LogRAM vs {rg_label}</h3>"
            f"<p>所有测试的纯文本、忽略大小写与正则命中数均与 {rg_label} 校验 100% 一致。单次扫描由流式工具占优，而一旦进入数十次交互排查，全内存 SIMD 架构的优势显著放大（同时也诚实展示单次正则耗时与内存开销）。</p>"
            f"{''.join(t2)}"
            f"<h3>3. MCP 服务端到端延迟（stdio JSON-RPC）</h3>{''.join(t3)}"
        )
    return (
        f'<div class="callout">{env_note}</div>'
        f"<h3>1. LogRAM In-Memory Engine: Load, 100x Repeated Search &amp; RAM</h3>{''.join(t1)}"
        f"<h3>2. Repeated Query Workload: LogRAM vs {rg_label}</h3>"
        f"<p>Match counts were verified 100% identical against {rg_label} across plain, case-insensitive, and regex queries. Streaming tools excel at one-shot scans, whereas LogRAM compounds its speed advantage across repeated interactive searches while openly reporting RAM footprint and single-pass regex trade-offs.</p>"
        f"{''.join(t2)}"
        f"<h3>3. MCP Server Latency (End-to-End stdio JSON-RPC)</h3>{''.join(t3)}"
    )


def render_page(page: dict, en_route: str, zh_route: str) -> str:
    lang = page["lang"]
    is_zh = lang == "zh"
    route = page["route"]
    other_route = en_route if is_zh else zh_route
    other_label = "English" if is_zh else "简体中文"

    nav_items = (
        [
            ("/zh/large-log-viewer/", "大文件查看"),
            ("/zh/notepad-plus-plus/", "Notepad++ 插件"),
            ("/zh/ssh-log-viewer/", "SSH 远程日志"),
            ("/zh/mcp/", "MCP 服务"),
            ("/zh/benchmarks/", "性能基准"),
            ("/zh/docs/", "文档"),
            ("/zh/download/", "下载"),
        ]
        if is_zh
        else [
            ("/large-log-viewer/", "Large Logs"),
            ("/notepad-plus-plus/", "Notepad++"),
            ("/ssh-log-viewer/", "SSH Remote"),
            ("/mcp/", "MCP Server"),
            ("/benchmarks/", "Benchmarks"),
            ("/docs/", "Docs"),
            ("/download/", "Download"),
        ]
    )

    nav_html = "".join(
        f'<a href="{href(r)}" class="{"active" if r == route else ""}">{html.escape(lbl)}</a>'
        for r, lbl in nav_items
    )

    verify_meta = []
    if GSC_VERIFICATION:
        verify_meta.append(f'<meta name="google-site-verification" content="{html.escape(GSC_VERIFICATION)}" />')
    if BING_VERIFICATION:
        verify_meta.append(f'<meta name="msvalidate.01" content="{html.escape(BING_VERIFICATION)}" />')

    ld_scripts = []
    for schema in page.get("jsonld", []):
        ld_scripts.append(f'<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>')

    og_image = f"{SITE_URL}/images/social-preview.png"
    home_r = "/zh/" if is_zh else "/"

    footer = (
        f"""<footer class="site-footer"><div class="container">
  <div class="footer-grid">
    <div><h4>产品场景</h4><ul>
      <li><a href="{href('/zh/large-log-viewer/')}">Windows 超大日志查看器</a></li>
      <li><a href="{href('/zh/notepad-plus-plus/')}">Notepad++ 大文件插件</a></li>
      <li><a href="{href('/zh/ssh-log-viewer/')}">SSH 远程 Linux 日志</a></li>
      <li><a href="{href('/zh/mcp/')}">AI Agent MCP 服务</a></li>
    </ul></div>
    <div><h4>选型与性能</h4><ul>
      <li><a href="{href('/zh/benchmarks/')}">可复现性能测试</a></li>
      <li><a href="{href('/zh/compare/klogg/')}">LogRAM vs klogg / glogg</a></li>
      <li><a href="{href('/zh/compare/logexpert/')}">LogRAM vs LogExpert</a></li>
      <li><a href="{href('/zh/compare/notepad-plus-plus/')}">LogRAM vs 原生 Notepad++</a></li>
    </ul></div>
    <div><h4>资源与源码</h4><ul>
      <li><a href="{href('/zh/download/')}">下载 {VERSION}</a></li>
      <li><a href="{href('/zh/docs/')}">使用文档与 CLI</a></li>
      <li><a href="https://github.com/HBZHSN/LogRAM">GitHub 仓库</a></li>
      <li><a href="https://github.com/HBZHSN/LogRAM/releases">GitHub Releases</a></li>
    </ul></div>
  </div>
  <p>LogRAM ({VERSION}) · MIT 开源许可证 · 维护者 <a href="https://github.com/HBZHSN">HBZHSN</a> · <a href="{href(other_route)}">English Version</a></p>
</div></footer>"""
        if is_zh
        else f"""<footer class="site-footer"><div class="container">
  <div class="footer-grid">
    <div><h4>Capabilities</h4><ul>
      <li><a href="{href('/large-log-viewer/')}">Multi-GB Log Viewer</a></li>
      <li><a href="{href('/notepad-plus-plus/')}">Notepad++ Large File Plugin</a></li>
      <li><a href="{href('/ssh-log-viewer/')}">SSH Remote Linux Logs</a></li>
      <li><a href="{href('/mcp/')}">MCP Server for AI Agents</a></li>
    </ul></div>
    <div><h4>Compare &amp; Benchmarks</h4><ul>
      <li><a href="{href('/benchmarks/')}">Reproducible Benchmarks</a></li>
      <li><a href="{href('/compare/klogg/')}">LogRAM vs klogg / glogg</a></li>
      <li><a href="{href('/compare/logexpert/')}">LogRAM vs LogExpert</a></li>
      <li><a href="{href('/compare/notepad-plus-plus/')}">LogRAM vs Notepad++</a></li>
    </ul></div>
    <div><h4>Resources</h4><ul>
      <li><a href="{href('/download/')}">Download v{VERSION}</a></li>
      <li><a href="{href('/docs/')}">Documentation &amp; CLI</a></li>
      <li><a href="https://github.com/HBZHSN/LogRAM">GitHub Repository</a></li>
      <li><a href="https://github.com/HBZHSN/LogRAM/releases">GitHub Releases</a></li>
    </ul></div>
  </div>
  <p>LogRAM v{VERSION} · Open-source under MIT License · Built by <a href="https://github.com/HBZHSN">HBZHSN</a> · <a href="{href(other_route)}">简体中文</a></p>
</div></footer>"""
    )

    return f"""<!DOCTYPE html>
<html lang="{'zh-CN' if is_zh else 'en'}">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{html.escape(page['title'])}</title>
  <meta name="description" content="{html.escape(page['description'])}" />
  <link rel="canonical" href="{full_url(route)}" />
  <link rel="alternate" hreflang="en" href="{full_url(en_route)}" />
  <link rel="alternate" hreflang="zh-CN" href="{full_url(zh_route)}" />
  <link rel="alternate" hreflang="x-default" href="{full_url(en_route)}" />
  <meta property="og:type" content="website" />
  <meta property="og:site_name" content="LogRAM" />
  <meta property="og:title" content="{html.escape(page['title'])}" />
  <meta property="og:description" content="{html.escape(page['description'])}" />
  <meta property="og:url" content="{full_url(route)}" />
  <meta property="og:image" content="{og_image}" />
  <meta property="og:image:width" content="1280" />
  <meta property="og:image:height" content="640" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{html.escape(page['title'])}" />
  <meta name="twitter:description" content="{html.escape(page['description'])}" />
  <meta name="twitter:image" content="{og_image}" />
  {''.join(verify_meta)}
  <link rel="icon" type="image/png" href="{asset('images/LogRAM.png')}" />
  <link rel="stylesheet" href="{asset('assets/style.css')}" />
  {''.join(ld_scripts)}
</head>
<body>
  <header class="site-header">
    <div class="container nav-row">
      <a class="brand" href="{href(home_r)}"><img src="{asset('images/LogRAM.png')}" alt="LogRAM" /><span>LogRAM</span></a>
      <nav class="nav-links" aria-label="Main navigation">
        {nav_html}
        <a href="https://github.com/HBZHSN/LogRAM">GitHub</a>
        <a class="lang-switch" href="{href(other_route)}">{other_label}</a>
      </nav>
    </div>
  </header>
  <main class="container">
    {page['body']}
  </main>
  {footer}
</body>
</html>
"""


def write_route(route: str, content: str) -> None:
    rel = route.strip("/")
    target = OUT_DIR / "index.html" if not rel else OUT_DIR / rel / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")


def main() -> None:
    if OUT_DIR.exists():
        shutil.rmtree(OUT_DIR)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # Copy static assets and real screenshots
    shutil.copytree(SITE_DIR / "assets", OUT_DIR / "assets")
    img_out = OUT_DIR / "images"
    img_out.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / "LogRAM.png", img_out / "LogRAM.png")
    for img in (ROOT / "docs" / "images").glob("*.png"):
        shutil.copy2(img, img_out / img.name)

    bench = load_benchmarks()
    ctx = {
        "href": href,
        "asset": asset,
        "full_url": full_url,
        "site_url": SITE_URL,
        "version": VERSION,
        "bench": bench,
        "bench_html_en": render_bench_tables(bench, "en"),
        "bench_html_zh": render_bench_tables(bench, "zh"),
    }

    en_pages = build_en_pages(ctx)
    zh_pages = build_zh_pages(ctx)
    assert len(en_pages) == len(zh_pages), "English and Chinese page counts must match"

    # Built-in SEO guardrails matching Bing Webmaster Tools & Google limits
    seen_titles: set[str] = set()
    seen_descs: set[str] = set()
    for p in en_pages + zh_pages:
        t, d, r, lang = p["title"], p["description"], p["route"], p["lang"]
        max_t = 38 if lang == "zh" else 60
        min_d, max_d = (55, 120) if lang == "zh" else (110, 155)
        assert 15 <= len(t) <= max_t, f"SEO title length out of bounds ({len(t)} not in 15..{max_t}) on {r}: {t}"
        assert min_d <= len(d) <= max_d, f"SEO description length out of bounds ({len(d)} not in {min_d}..{max_d}) on {r}: {d}"
        assert t not in seen_titles, f"Duplicate title on {r}: {t}"
        assert d not in seen_descs, f"Duplicate description on {r}: {d}"
        seen_titles.add(t)
        seen_descs.add(d)

    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    sitemap_entries = []

    for en_p, zh_p in zip(en_pages, zh_pages):
        en_r, zh_r = en_p["route"], zh_p["route"]
        write_route(en_r, render_page(en_p, en_r, zh_r))
        write_route(zh_r, render_page(zh_p, en_r, zh_r))
        for r in (en_r, zh_r):
            prio = "1.0" if r in ("/", "/zh/") else ("0.9" if any(k in r for k in ("notepad", "mcp", "benchmarks", "download", "large-log", "ssh")) else "0.8")
            sitemap_entries.append(
                f"  <url>\n"
                f"    <loc>{full_url(r)}</loc>\n"
                f"    <lastmod>{now_iso}</lastmod>\n"
                f"    <priority>{prio}</priority>\n"
                f'    <xhtml:link rel="alternate" hreflang="en" href="{full_url(en_r)}" />\n'
                f'    <xhtml:link rel="alternate" hreflang="zh-CN" href="{full_url(zh_r)}" />\n'
                f'    <xhtml:link rel="alternate" hreflang="x-default" href="{full_url(en_r)}" />\n'
                f"  </url>"
            )

    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"\n'
        '        xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        + "\n".join(sitemap_entries)
        + "\n</urlset>\n"
    )
    (OUT_DIR / "sitemap.xml").write_text(sitemap, encoding="utf-8")

    robots = (
        "User-agent: *\nAllow: /\n\n"
        "User-agent: Googlebot\nAllow: /\n\n"
        "User-agent: Bingbot\nAllow: /\n\n"
        "User-agent: OAI-SearchBot\nAllow: /\n\n"
        "User-agent: ClaudeBot\nAllow: /\n\n"
        "User-agent: PerplexityBot\nAllow: /\n\n"
        f"Sitemap: {SITE_URL}/sitemap.xml\n"
    )
    (OUT_DIR / "robots.txt").write_text(robots, encoding="utf-8")

    llms_lines = [
        "# LogRAM",
        "",
        "> Free, open-source large log file viewer and in-memory SIMD search engine for Windows (GUI, Notepad++ plugin, CLI, SSH remote Linux logs, and stdio MCP server for AI agents).",
        "",
        "## Key Pages",
    ]
    for p in en_pages:
        llms_lines.append(f"- [{p['title']}]({full_url(p['route'])}): {p['description']}")
    llms_lines += [
        "",
        "## Source & Releases",
        "- GitHub: https://github.com/HBZHSN/LogRAM",
        f"- Latest Release: https://github.com/HBZHSN/LogRAM/releases/tag/{VERSION}",
        f"- Notepad++ Plugin Release: https://github.com/HBZHSN/LogRAM/releases/tag/npp-{VERSION}",
    ]
    (OUT_DIR / "llms.txt").write_text("\n".join(llms_lines) + "\n", encoding="utf-8")
    (OUT_DIR / ".nojekyll").write_text("", encoding="utf-8")

    print(f"Built {len(en_pages) * 2} HTML pages + sitemap.xml + robots.txt + llms.txt into {OUT_DIR}")


if __name__ == "__main__":
    main()
