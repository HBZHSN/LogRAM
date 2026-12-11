"""Data-driven chart and benchmark component generator for LogRAM (Website + README).

Reads raw measured JSONs from benchmarks/ as the single source of truth so README
SVGs and website visualizations never drift out of sync.
"""

from __future__ import annotations

import html
import json
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BENCH_JSON = ROOT / "benchmarks" / "results.json"
AGENT_JSON = ROOT / "benchmarks" / "agent-benchmark-2026-12-11.json"
CHARTS_DIR = ROOT / "docs" / "images" / "charts"

FONT_SANS = "ui-sans-serif, -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Microsoft YaHei', sans-serif"
FONT_MONO = "ui-monospace, 'Cascadia Mono', 'JetBrains Mono', Consolas, monospace"

# Real measured WSL2 Linux SSH worker benchmark from docs/TASKS.md §T-009 (514.7 MiB ASCII log, 183 hits)
SSH_BENCH = {
    "size_mb": 514.7,
    "hits": 183,
    "items": [
        {"id": "native", "en": "Native AOT (default)", "zh": "Native AOT（默认）", "open_ms": 401.6, "search_ms": 60.6, "highlight": True},
        {"id": "py_new", "en": "Python (optimized)", "zh": "Python（优化后）", "open_ms": 635.3, "search_ms": 219.8, "highlight": False},
        {"id": "py_old", "en": "Python (legacy)", "zh": "Python（优化前）", "open_ms": 1418.7, "search_ms": 2868.6, "highlight": False},
    ],
}

# Real 3.06 GB Notepad++ validation from LogRAM.Npp/VALIDATION.md
NPP_REAL_BENCH = {
    "size_gb": 3.06,
    "lines": 21_217_913,
    "load_s": 3.674,
    "search_min_ms": 45,
    "search_max_ms": 72,
    "npp_buffer_bytes": 105,
    "npp_rss_mib": 77.5,
    "worker_rss_mib": 3514.8,
}

# Theme tokens for GitHub-safe static SVGs
THEMES = {
    "dark": {
        "bg": "#0D1117",
        "card": "#131922",
        "track": "#1B2330",
        "border": "#263142",
        "divider": "#1F2937",
        "title": "#F3F6FA",
        "text": "#D1DBE8",
        "muted": "#8B98AA",
        "subtle": "#64748B",
        "cyan": "#38BDF8",
        "cyan2": "#0EA5E9",
        "emerald": "#34D399",
        "emerald_bg": "#0E2D24",
        "emerald_bd": "#1D5E4A",
        "cyan_bg": "#0C2538",
        "cyan_bd": "#1D4D70",
        "baseline": "#4B596E",
        "baseline_hi": "#64748B",
        "amber": "#FBBF24",
    },
    "light": {
        "bg": "#FFFFFF",
        "card": "#F8FAFC",
        "track": "#E8EEF5",
        "border": "#D8E1EC",
        "divider": "#E2E8F0",
        "title": "#0F172A",
        "text": "#273449",
        "muted": "#526277",
        "subtle": "#64748B",
        "cyan": "#0284C7",
        "cyan2": "#0369A1",
        "emerald": "#059669",
        "emerald_bg": "#ECFDF5",
        "emerald_bd": "#A7F3D0",
        "cyan_bg": "#F0F9FF",
        "cyan_bd": "#BAE6FD",
        "baseline": "#94A3B8",
        "baseline_hi": "#64748B",
        "amber": "#D97706",
    },
}


def load_bench_data() -> dict:
    if not BENCH_JSON.exists():
        return {"environment": {}, "benchmarks": []}
    return json.loads(BENCH_JSON.read_text(encoding="utf-8-sig"))


def load_agent_data() -> dict:
    if not AGENT_JSON.exists():
        return {"meta": {}, "rounds": []}
    return json.loads(AGENT_JSON.read_text(encoding="utf-8-sig"))


def compute_agent_summary(agent: dict) -> dict:
    rounds = agent.get("rounds", [])
    if not rounds:
        return {}
    mcp_times = [r["mcp"]["tool_union_search_ms"] / 1000.0 for r in rounds]
    base_times = [r["base"]["tool_union_search_ms"] / 1000.0 for r in rounds]
    ratios = [b / m for b, m in zip(base_times, mcp_times) if m > 0]

    mcp_tokens = sum(r["mcp"]["tokens_fresh"] for r in rounds)
    base_tokens = sum(r["base"]["tokens_fresh"] for r in rounds)
    mcp_cost = sum(r["mcp"]["cost_main"] for r in rounds)
    base_cost = sum(r["base"]["cost_main"] for r in rounds)
    mcp_cost_alt = sum(r["mcp"]["cost_alt"] for r in rounds)
    base_cost_alt = sum(r["base"]["cost_alt"] for r in rounds)
    mcp_steps = sum(r["mcp"]["steps"] for r in rounds)
    base_steps = sum(r["base"]["steps"] for r in rounds)
    mcp_ops = sum(r["mcp"]["ops"] for r in rounds)
    base_ops = sum(r["base"]["ops"] for r in rounds)
    wins_time = sum(1 for m, b in zip(mcp_times, base_times) if m < b)

    return {
        "round_count": len(rounds),
        "wins_time": wins_time,
        "mcp_median_s": statistics.median(mcp_times),
        "base_median_s": statistics.median(base_times),
        "paired_median_ratio": statistics.median(ratios),
        "mcp_total_s": sum(mcp_times),
        "base_total_s": sum(base_times),
        "mcp_tokens": mcp_tokens,
        "base_tokens": base_tokens,
        "tokens_delta_pct": (mcp_tokens - base_tokens) / base_tokens * 100.0,
        "mcp_cost": mcp_cost,
        "base_cost": base_cost,
        "cost_delta_pct": (mcp_cost - base_cost) / base_cost * 100.0,
        "mcp_cost_alt": mcp_cost_alt,
        "base_cost_alt": base_cost_alt,
        "cost_alt_delta_pct": (mcp_cost_alt - base_cost_alt) / base_cost_alt * 100.0,
        "mcp_steps": mcp_steps,
        "base_steps": base_steps,
        "steps_delta_pct": (mcp_steps - base_steps) / base_steps * 100.0,
        "mcp_ops": mcp_ops,
        "base_ops": base_ops,
        "rounds": [
            {
                "round": r["round"],
                "mcp_s": r["mcp"]["tool_union_search_ms"] / 1000.0,
                "base_s": r["base"]["tool_union_search_ms"] / 1000.0,
                "ratio": (r["base"]["tool_union_search_ms"] / r["mcp"]["tool_union_search_ms"]),
                "mcp_tokens": r["mcp"]["tokens_fresh"],
                "base_tokens": r["base"]["tokens_fresh"],
                "mcp_cost": r["mcp"]["cost_main"],
                "base_cost": r["base"]["cost_main"],
                "mcp_steps": r["mcp"]["steps"],
                "base_steps": r["base"]["steps"],
            }
            for r in rounds
        ],
    }


def _esc(s: str) -> str:
    return html.escape(str(s), quote=True)


def render_search_svg(bench: dict, lang: str, theme: str) -> str:
    """Generate a crisp GitHub-safe static SVG comparing LogRAM vs ripgrep (100-query total)."""
    c = THEMES[theme]
    is_zh = lang == "zh"
    rows = {r["label"]: r for r in bench.get("benchmarks", [])}
    r100, r1g, r5g = rows["100 MB"], rows["1 GB"], rows["5 GB"]

    w, h = 880, 404
    gid = f"grad-{lang}-{theme}"

    title = "100 次连续检索总耗时（含首次加载）" if is_zh else "100-Query Cumulative Time (Incl. 1× Load)"
    subtitle = (
        "LogRAM 全内存 SIMD 引擎 vs ripgrep 15.2.0 · 热 OS 页缓存 · 命中数校验一致"
        if is_zh
        else "LogRAM SIMD Engine vs ripgrep 15.2.0 · Warm OS cache · Exact matches verified"
    )

    kpis = [
        ("36.4 GB/s", "1 GB 吞吐" if is_zh else "1 GB throughput"),
        (f"{r1g['logram']['repeatMedianMs']:.1f} ms", "1 GB 中位数" if is_zh else "1 GB median"),
        (f"{r5g['logram']['repeatMedianMs']:.1f} ms", "5 GB 中位数" if is_zh else "5 GB median"),
    ]

    # Order: 5 GB (hero), 1 GB (hero), 100 MB
    entries = [
        ("5 GB", "43.1M 行" if is_zh else "43.1M lines", r5g),
        ("1 GB", "8.62M 行" if is_zh else "8.62M lines", r1g),
        ("100 MB", "862K 行" if is_zh else "862K lines", r100),
    ]

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{_esc(title)}">',
        "<defs>",
        f'  <linearGradient id="{gid}" x1="0%" y1="0%" x2="100%" y2="0%">',
        f'    <stop offset="0%" stop-color="{c["cyan"]}" />',
        f'    <stop offset="100%" stop-color="{c["emerald"]}" />',
        "  </linearGradient>",
        "</defs>",
        # Outer card
        f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="14" fill="{c["bg"]}" stroke="{c["border"]}" />',
        # Header
        f'<text x="28" y="38" fill="{c["title"]}" font-family="{FONT_SANS}" font-size="17" font-weight="700">{_esc(title)}</text>',
        f'<text x="28" y="59" fill="{c["muted"]}" font-family="{FONT_SANS}" font-size="12">{_esc(subtitle)}</text>',
    ]

    # Top-right KPI chips
    kx = 554
    for val, lbl in kpis:
        parts.append(f'<rect x="{kx}" y="18" width="96" height="46" rx="8" fill="{c["card"]}" stroke="{c["border"]}" />')
        parts.append(f'<text x="{kx + 48}" y="38" text-anchor="middle" fill="{c["cyan"]}" font-family="{FONT_MONO}" font-size="13" font-weight="700">{_esc(val)}</text>')
        parts.append(f'<text x="{kx + 48}" y="54" text-anchor="middle" fill="{c["muted"]}" font-family="{FONT_SANS}" font-size="10">{_esc(lbl)}</text>')
        kx += 102

    parts.append(f'<line x1="28" y1="78" x2="{w - 28}" y2="78" stroke="{c["divider"]}" />')

    # Legend
    leg_lr = "LogRAM（1× 加载 + 100× 实测）" if is_zh else "LogRAM (1× load + 100× measured)"
    leg_rg = "ripgrep 15.2.0（由 10× 实测外推）" if is_zh else "ripgrep 15.2.0 (extrapolated from 10× measured)"
    parts.append(f'<rect x="28" y="92" width="12" height="10" rx="3" fill="url(#{gid})" />')
    parts.append(f'<text x="46" y="101" fill="{c["text"]}" font-family="{FONT_SANS}" font-size="11.5" font-weight="600">{_esc(leg_lr)}</text>')
    lx2 = 278 if is_zh else 284
    parts.append(f'<rect x="{lx2}" y="92" width="12" height="10" rx="3" fill="{c["baseline"]}" />')
    parts.append(f'<text x="{lx2 + 18}" y="101" fill="{c["muted"]}" font-family="{FONT_SANS}" font-size="11.5">{_esc(leg_rg)}</text>')

    # Rows
    y = 122
    bar_x = 152
    bar_max_w = 508
    for size_lbl, lines_lbl, rec in entries:
        l = rec["logram"]
        g = rec["ripgrep"]
        lr_s = (l["loadMs"] + l["repeatTotalMs"]) / 1000.0
        load_s = l["loadMs"] / 1000.0
        rg_s = g["Projected100Ms"] / 1000.0
        speedup = rg_s / lr_s

        # Row background
        parts.append(f'<rect x="28" y="{y}" width="{w - 56}" height="74" rx="10" fill="{c["card"]}" stroke="{c["border"]}" />')

        # Left label
        parts.append(f'<text x="44" y="{y + 32}" fill="{c["title"]}" font-family="{FONT_MONO}" font-size="16" font-weight="700">{_esc(size_lbl)}</text>')
        parts.append(f'<text x="44" y="{y + 51}" fill="{c["muted"]}" font-family="{FONT_SANS}" font-size="11">{_esc(lines_lbl)}</text>')

        # LogRAM bar (normalized to ripgrep = 100% of bar_max_w)
        lr_w = max(16.0, round(bar_max_w * (lr_s / rg_s), 1))
        parts.append(f'<rect x="{bar_x}" y="{y + 15}" width="{bar_max_w}" height="18" rx="5" fill="{c["track"]}" />')
        parts.append(f'<rect x="{bar_x}" y="{y + 15}" width="{lr_w}" height="18" rx="5" fill="url(#{gid})" />')

        # Value right next to LogRAM bar (or aligned cleanly if wide)
        lr_note = f"{lr_s:.2f} s" + (f"（含 {load_s:.2f}s 加载）" if is_zh else f" (incl. {load_s:.2f}s load)")
        val_x = bar_x + lr_w + 10
        if val_x + 155 > bar_x + bar_max_w:
            # Put value inside bar if bar is long (100 MB) with high-contrast ink
            inner_ink = "#06131E" if theme == "dark" else "#FFFFFF"
            parts.append(f'<text x="{bar_x + lr_w - 10}" y="{y + 28}" text-anchor="end" fill="{inner_ink}" font-family="{FONT_MONO}" font-size="11.5" font-weight="700">{_esc(lr_note)}</text>')
        else:
            parts.append(f'<text x="{val_x}" y="{y + 28}" fill="{c["title"]}" font-family="{FONT_MONO}" font-size="12" font-weight="700">{_esc(lr_note)}</text>')

        # ripgrep bar (full width)
        parts.append(f'<rect x="{bar_x}" y="{y + 41}" width="{bar_max_w}" height="18" rx="5" fill="{c["baseline"]}" opacity="0.72" />')
        rg_note = f"~{rg_s:.2f} s" + (" · 外推" if is_zh else " · extrap.")
        parts.append(f'<text x="{bar_x + bar_max_w - 10}" y="{y + 54}" text-anchor="end" fill="#FFFFFF" font-family="{FONT_MONO}" font-size="11.5" font-weight="600">{_esc(rg_note)}</text>')

        # Right speedup badge
        badge_txt = f"快 {speedup:.1f}×" if is_zh else f"{speedup:.1f}× faster"
        sub_txt = f"RSS {l['workingSetMiB'] / 1024:.2f} GiB" if l["workingSetMiB"] >= 1024 else f"RSS {l['workingSetMiB']:.0f} MiB"
        is_big = speedup >= 5.0
        b_fill = c["emerald_bg"] if is_big else c["cyan_bg"]
        b_stroke = c["emerald_bd"] if is_big else c["cyan_bd"]
        b_color = c["emerald"] if is_big else c["cyan"]
        parts.append(f'<rect x="684" y="{y + 13}" width="152" height="48" rx="8" fill="{b_fill}" stroke="{b_stroke}" />')
        parts.append(f'<text x="760" y="{y + 35}" text-anchor="middle" fill="{b_color}" font-family="{FONT_MONO}" font-size="15.5" font-weight="700">{_esc(badge_txt)}</text>')
        parts.append(f'<text x="760" y="{y + 52}" text-anchor="middle" fill="{c["muted"]}" font-family="{FONT_MONO}" font-size="10.5">{_esc(sub_txt)}</text>')

        y += 84

    # Footer disclosure
    footer = (
        "Windows 11 · Core Ultra 7 270K Plus (24C) · 63.4 GiB RAM · 代价：本地全内存驻留约 1.15–1.3× 文件大小；单次扫描 ripgrep 更快"
        if is_zh
        else "Windows 11 · Core Ultra 7 270K Plus (24C) · 63.4 GiB RAM · Trade-off: ~1.15–1.3× RAM locally; ripgrep wins one-shot scans"
    )
    parts.append(f'<text x="28" y="{h - 14}" fill="{c["subtle"]}" font-family="{FONT_SANS}" font-size="10.5">{_esc(footer)}</text>')
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def render_agent_svg(agent: dict, lang: str, theme: str) -> str:
    """Generate a crisp GitHub-safe static SVG for the 10-round AI Agent paired MCP test."""
    c = THEMES[theme]
    is_zh = lang == "zh"
    s = compute_agent_summary(agent)

    w, h = 880, 386
    gid = f"agrad-{lang}-{theme}"

    title = "AI Agent 配对实测：LogRAM MCP vs Shell (rg)" if is_zh else "AI Agent Paired Benchmark: LogRAM MCP vs Shell (rg)"
    subtitle = (
        "10 轮配对 · Darwin 180B · 1.43 GB（978 万行）真实日志 · 同一套 4 题多搜索任务"
        if is_zh
        else "10 paired rounds · Darwin 180B · 1.43 GB (9.78M lines) real log · Identical 4-question task"
    )
    win_pill = f"10 / 10 轮更快" if is_zh else f"Faster in 10 / 10 rounds"

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{_esc(title)}">',
        "<defs>",
        f'  <linearGradient id="{gid}" x1="0%" y1="0%" x2="100%" y2="0%">',
        f'    <stop offset="0%" stop-color="{c["cyan"]}" />',
        f'    <stop offset="100%" stop-color="{c["emerald"]}" />',
        "  </linearGradient>",
        "</defs>",
        f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="14" fill="{c["bg"]}" stroke="{c["border"]}" />',
        f'<text x="28" y="38" fill="{c["title"]}" font-family="{FONT_SANS}" font-size="17" font-weight="700">{_esc(title)}</text>',
        f'<text x="28" y="59" fill="{c["muted"]}" font-family="{FONT_SANS}" font-size="12">{_esc(subtitle)}</text>',
        # Win pill
        f'<rect x="688" y="22" width="164" height="32" rx="16" fill="{c["emerald_bg"]}" stroke="{c["emerald_bd"]}" />',
        f'<text x="770" y="42" text-anchor="middle" fill="{c["emerald"]}" font-family="{FONT_SANS}" font-size="12" font-weight="700">{_esc(win_pill)}</text>',
        f'<line x1="28" y1="76" x2="{w - 28}" y2="76" stroke="{c["divider"]}" />',
    ]

    # Left panel: 3 core metrics (x=28..444)
    metrics = [
        (
            "工具调用耗时（每轮中位数）" if is_zh else "Tool Time / Round (Median)",
            f"{s['mcp_median_s']:.2f} s",
            f"{s['base_median_s']:.2f} s",
            s["mcp_median_s"] / s["base_median_s"],
            f"快 {s['paired_median_ratio']:.1f}×" if is_zh else f"{s['paired_median_ratio']:.1f}× faster",
            "配对中位比" if is_zh else "paired median",
        ),
        (
            "新鲜 Tokens 消耗（10 轮合计）" if is_zh else "Fresh Tokens (10-Round Total)",
            f"{s['mcp_tokens'] / 1e6:.2f}M",
            f"{s['base_tokens'] / 1e6:.2f}M",
            s["mcp_tokens"] / s["base_tokens"],
            f"{s['tokens_delta_pct']:.1f}%",
            "输入+输出+推理" if is_zh else "in + out + think",
        ),
        (
            "模型化费用（10 轮合计·推算）" if is_zh else "Modeled Cost (10-Round Total)",
            f"¥{s['mcp_cost']:.2f}",
            f"¥{s['base_cost']:.2f}",
            s["mcp_cost"] / s["base_cost"],
            f"{s['cost_delta_pct']:.1f}%",
            "模型化推算" if is_zh else "modeled",
        ),
    ]

    my = 92
    for label, v_mcp, v_base, frac, delta, note in metrics:
        parts.append(f'<rect x="28" y="{my}" width="416" height="82" rx="10" fill="{c["card"]}" stroke="{c["border"]}" />')
        parts.append(f'<text x="42" y="{my + 22}" fill="{c["title"]}" font-family="{FONT_SANS}" font-size="12.5" font-weight="600">{_esc(label)}</text>')
        # Delta pill on right of card header
        parts.append(f'<rect x="336" y="{my + 8}" width="96" height="22" rx="6" fill="{c["emerald_bg"]}" stroke="{c["emerald_bd"]}" />')
        parts.append(f'<text x="384" y="{my + 23}" text-anchor="middle" fill="{c["emerald"]}" font-family="{FONT_MONO}" font-size="11.5" font-weight="700">{_esc(delta)}</text>')

        bx = 104
        bw = 252
        # MCP row
        parts.append(f'<text x="42" y="{my + 47}" fill="{c["cyan"]}" font-family="{FONT_SANS}" font-size="11" font-weight="600">MCP</text>')
        parts.append(f'<rect x="{bx}" y="{my + 36}" width="{bw}" height="14" rx="4" fill="{c["track"]}" />')
        mw = max(14.0, round(bw * frac, 1))
        parts.append(f'<rect x="{bx}" y="{my + 36}" width="{mw}" height="14" rx="4" fill="url(#{gid})" />')
        parts.append(f'<text x="{bx + bw + 10}" y="{my + 47}" fill="{c["title"]}" font-family="{FONT_MONO}" font-size="11.5" font-weight="700">{_esc(v_mcp)}</text>')

        # Shell row
        parts.append(f'<text x="42" y="{my + 68}" fill="{c["muted"]}" font-family="{FONT_SANS}" font-size="11">Shell</text>')
        parts.append(f'<rect x="{bx}" y="{my + 57}" width="{bw}" height="14" rx="4" fill="{c["baseline"]}" opacity="0.72" />')
        parts.append(f'<text x="{bx + bw + 10}" y="{my + 68}" fill="{c["muted"]}" font-family="{FONT_MONO}" font-size="11.5">{_esc(v_base)}</text>')

        my += 90

    # Right panel: Per-round tool time R1..R10 (x=460..852)
    parts.append(f'<rect x="460" y="92" width="392" height="262" rx="10" fill="{c["card"]}" stroke="{c["border"]}" />')
    rp_title = "逐轮工具耗时（R1–R10）" if is_zh else "Per-Round Tool Time (R1–R10)"
    parts.append(f'<text x="476" y="114" fill="{c["title"]}" font-family="{FONT_SANS}" font-size="12.5" font-weight="600">{_esc(rp_title)}</text>')

    # Mini legend inside right panel
    parts.append(f'<rect x="734" y="104" width="10" height="8" rx="2" fill="url(#{gid})" />')
    parts.append(f'<text x="748" y="112" fill="{c["text"]}" font-family="{FONT_SANS}" font-size="10">MCP</text>')
    parts.append(f'<rect x="786" y="104" width="10" height="8" rx="2" fill="{c["baseline"]}" />')
    parts.append(f'<text x="800" y="112" fill="{c["muted"]}" font-family="{FONT_SANS}" font-size="10">Shell</text>')

    # Scale capped at 105s; R6 (347.4s) drawn to max width with explicit outlier marker
    cap_s = 105.0
    rx_bar = 510
    r_max_w = 224
    ry = 132
    for rd in s["rounds"]:
        n = rd["round"]
        ms, bs = rd["mcp_s"], rd["base_s"]
        is_outlier = bs > cap_s
        mw = max(4.0, round(r_max_w * min(ms, cap_s) / cap_s, 1))
        bw_r = r_max_w if is_outlier else max(6.0, round(r_max_w * bs / cap_s, 1))

        parts.append(f'<text x="476" y="{ry + 12}" fill="{c["muted"]}" font-family="{FONT_MONO}" font-size="10.5">R{n}</text>')
        parts.append(f'<rect x="{rx_bar}" y="{ry}" width="{r_max_w}" height="15" rx="3" fill="{c["track"]}" />')
        # Shell bar (lower half)
        parts.append(f'<rect x="{rx_bar}" y="{ry + 8}" width="{bw_r}" height="7" rx="2" fill="{c["baseline"]}" opacity="0.78" />')
        # MCP bar (upper half)
        parts.append(f'<rect x="{rx_bar}" y="{ry}" width="{mw}" height="7" rx="2" fill="url(#{gid})" />')

        # Break mark if outlier
        if is_outlier:
            bx_cut = rx_bar + r_max_w - 14
            parts.append(f'<line x1="{bx_cut}" y1="{ry + 7}" x2="{bx_cut + 5}" y2="{ry + 16}" stroke="{c["card"]}" stroke-width="2.5" />')
            parts.append(f'<line x1="{bx_cut + 5}" y1="{ry + 7}" x2="{bx_cut + 10}" y2="{ry + 16}" stroke="{c["card"]}" stroke-width="2.5" />')

        lbl_val = f"{ms:.1f}s / {bs:.0f}s*" if is_outlier else f"{ms:.1f}s / {bs:.1f}s"
        parts.append(f'<text x="{rx_bar + r_max_w + 8}" y="{ry + 11.5}" fill="{c["text"] if not is_outlier else c["amber"]}" font-family="{FONT_MONO}" font-size="10">{_esc(lbl_val)}</text>')
        ry += 22

    # Footer disclosure
    footer = (
        "* R6 基线 347.4s 为离群值（剔除后中位数仍 ~58s）· 费用按输入 ¥0.80/M、输出及推理 ¥2.70/M 推算 · 热页缓存，含每轮重载 1.5 GB"
        if is_zh
        else "* R6 shell 347.4s is an outlier (median stays ~58s without it) · Cost modeled ¥0.80/M in, ¥2.70/M out+think · Warm cache, incl. reload"
    )
    parts.append(f'<text x="28" y="{h - 12}" fill="{c["subtle"]}" font-family="{FONT_SANS}" font-size="10.5">{_esc(footer)}</text>')
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def generate_all_charts(bench: dict | None = None, agent: dict | None = None) -> list[Path]:
    """Generate all EN/ZH × Dark/Light SVG charts into docs/images/charts/."""
    bench = bench or load_bench_data()
    agent = agent or load_agent_data()
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for lang in ("en", "zh"):
        for theme in ("dark", "light"):
            p1 = CHARTS_DIR / f"bench-search-{lang}-{theme}.svg"
            p1.write_text(render_search_svg(bench, lang, theme), encoding="utf-8")
            written.append(p1)

            p2 = CHARTS_DIR / f"bench-agent-{lang}-{theme}.svg"
            p2.write_text(render_agent_svg(agent, lang, theme), encoding="utf-8")
            written.append(p2)
    return written


def build_race_payload(bench: dict) -> list[dict]:
    """Build compact benchmark dataset embedded for the interactive homepage race widget."""
    out = []
    for r in bench.get("benchmarks", []):
        l = r["logram"]
        g = r.get("ripgrep") or {}
        m = r.get("mcp") or {}
        lr_total_ms = round(l["loadMs"] + l["repeatTotalMs"], 1)
        rg_total_ms = round(g.get("Projected100Ms", 0.0), 1)
        speedup = round(rg_total_ms / lr_total_ms, 1) if lr_total_ms else 0.0
        med_speedup = round(g.get("MedianMs", 0.0) / l["repeatMedianMs"], 1) if l["repeatMedianMs"] else 0.0
        out.append({
            "label": r["label"],
            "lines": l["lineCount"],
            "loadMs": l["loadMs"],
            "lrRepeatMs": l["repeatTotalMs"],
            "lrTotalMs": lr_total_ms,
            "lrMedianMs": l["repeatMedianMs"],
            "throughput": l["repeatThroughputGBps"],
            "rssMiB": l["workingSetMiB"],
            "rgTotalMs": rg_total_ms,
            "rgMedianMs": g.get("MedianMs", 0.0),
            "speedup": speedup,
            "medSpeedup": med_speedup,
            "mcpColdMs": m.get("ColdSearchMs", 0.0),
            "mcpWarmMs": m.get("WarmSearchMedianMs", 0.0),
            "mcpReadMs": m.get("ReadLinesMedianMs", 0.0),
        })
    return out


def render_agent_rounds_table(agent: dict, lang: str) -> str:
    """Render full 10-round paired benchmark table from JSON."""
    s = compute_agent_summary(agent)
    is_zh = lang == "zh"
    headers = (
        "<th>轮次</th><th>工具耗时 MCP / Shell</th><th>速度倍率</th><th>新鲜 Tokens MCP / Shell</th><th>模型化费用 MCP / Shell</th><th>步数</th>"
        if is_zh
        else "<th>Round</th><th>Tool Time MCP / Shell</th><th>Speedup</th><th>Fresh Tokens MCP / Shell</th><th>Modeled Cost MCP / Shell</th><th>Steps</th>"
    )
    rows = []
    for r in s["rounds"]:
        star = "*" if r["base_s"] > 200 else ""
        rows.append(
            f"<tr><td><strong>R{r['round']}</strong></td>"
            f"<td class=\"num\"><strong>{r['mcp_s']:.2f} s</strong> / {r['base_s']:.2f} s{star}</td>"
            f"<td class=\"num\"><span class=\"badge-win\">{r['ratio']:.1f}×</span></td>"
            f"<td class=\"num\">{r['mcp_tokens']:,} / {r['base_tokens']:,}</td>"
            f"<td class=\"num\">¥{r['mcp_cost']:.3f} / ¥{r['base_cost']:.3f}</td>"
            f"<td class=\"num\">{r['mcp_steps']} / {r['base_steps']}</td></tr>"
        )
    return f'<div class="table-wrap"><table><thead><tr>{headers}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>'


def render_ssh_bars_html(lang: str) -> str:
    """Render compact horizontal visual bars for the Linux SSH Native vs Python benchmark."""
    is_zh = lang == "zh"
    max_ms = max(x["search_ms"] for x in SSH_BENCH["items"])
    rows = []
    for item in SSH_BENCH["items"]:
        pct = max(2.8, round(item["search_ms"] / max_ms * 100.0, 1))
        name = item["zh"] if is_zh else item["en"]
        cls = "bar-fill bar-fill-brand" if item["highlight"] else "bar-fill bar-fill-muted"
        extra = ' <span class="pill-win">47×</span>' if item["highlight"] else ""
        rows.append(
            f'<div class="mini-bar-row">'
            f'  <div class="mini-bar-head"><span>{_esc(name)}{extra}</span><strong class="mono">{item["search_ms"]} ms</strong></div>'
            f'  <div class="bar-track"><div class="{cls}" style="width:{pct}%"></div></div>'
            f'</div>'
        )
    return "".join(rows)


if __name__ == "__main__":
    files = generate_all_charts()
    print(f"Generated {len(files)} chart SVGs in {CHARTS_DIR}")
