#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
generate_figures.py
==================
Reproducible figure builder for the Experiment 4 submission report.

Reads the REAL experiment artefacts in ``Outputs/`` (logs, JSON, JSONL) and
writes publication-style PNG figures into ``Report/assets/``:

  * terminal-style renderings of the captured console logs (Pillow)
  * data charts derived from the scraped JSON / JSONL (matplotlib)
  * architecture / flow diagrams (matplotlib patches)

Run:    python Code/generate_figures.py

Author : UDDIN MEJBAH  |  Student ID: 20243120031  |  Software Engineering
"""

import json
import re
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "Outputs"
ASSETS = BASE / "Report" / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.sans-serif": ["Microsoft YaHei", "SimHei", "DejaVu Sans"],
    "axes.unicode_minus": False,
    "figure.dpi": 150,
    "savefig.dpi": 150,
})

NAVY = "#16324f"
BLUE = "#2458a6"
BLUE_L = "#e8f0fb"
TEAL = "#19745b"
TEAL_L = "#e7f4ef"
GOLD = "#946200"
GOLD_L = "#fff3d8"
GREY = "#52627a"


# ===========================================================================
# 1. Terminal log renderer (Pillow, mixed Consolas / YaHei fonts)
# ===========================================================================
CONS = r"C:\Windows\Fonts\consola.ttf"
CONS_B = r"C:\Windows\Fonts\consolab.ttf"
YAHEI = r"C:\Windows\Fonts\msyh.ttc"
YAHEI_B = r"C:\Windows\Fonts\msyhbd.ttc"


def _fonts(size):
    return (ImageFont.truetype(CONS, size), ImageFont.truetype(CONS_B, size),
            ImageFont.truetype(YAHEI, size), ImageFont.truetype(YAHEI_B, size))


def _is_cjk(ch):
    return ord(ch) > 0x2E7F


def _mixed_width(draw, text, fa, fc):
    return sum(draw.textlength(ch, font=fc if _is_cjk(ch) else fa) for ch in text)


def _wrap_mixed(text, max_w, fa, fc, draw):
    out = []
    for raw in text.split("\n"):
        line = ""
        for ch in raw:
            if _mixed_width(draw, line + ch, fa, fc) <= max_w:
                line += ch
            else:
                out.append(line)
                line = ch
        out.append(line)
    return out


def _line_color(line):
    s = line.strip()
    if s.startswith("==="):
        return "#56d4dd", True
    if s.startswith("###"):
        return "#d2a8ff", True
    if any(k in line for k in ("item_scraped_count", "finish_reason': 'finished'",
                               "response_status_count/200", "Spider closed",
                               "Saved JSON", "Saved binary", "records found",
                               "verified image", "status           : 200",
                               "status      : 200", "status       : 200")):
        return "#7ee787", False
    if any(k in line for k in ("WARNING", "ERROR", "Traceback", "Error")):
        return "#ff7b72", False
    if "Scrapy 2.20.0 started" in line:
        return "#79c0ff", True
    return "#c9d6e8", False


def render_terminal(log_name, out_name, title, keep=None, max_width=1200, scale=2):
    log_path = OUT / "logs" / log_name
    raw = log_path.read_text(encoding="utf-8", errors="replace").splitlines()
    if keep:
        raw = [ln for ln in raw if any(k in ln for k in keep)]
    if not raw:
        raw = ["(no matching log lines)"]

    base = 15 * scale
    fa, fab, fc, fcb = _fonts(base)
    tmp = Image.new("RGB", (10, 10))
    d = ImageDraw.Draw(tmp)
    pad = 20 * scale
    bar_h = 42 * scale
    max_text_w = max_width * scale - 2 * pad

    wrapped = []
    for ln in raw:
        wrapped.extend(_wrap_mixed(ln, max_text_w, fa, fc, d))

    line_h = int(base * 1.6)
    img_w = max_width * scale
    img_h = bar_h + pad + len(wrapped) * line_h + pad
    img = Image.new("RGB", (img_w, img_h), "#0b1322")
    draw = ImageDraw.Draw(img)

    draw.rectangle([0, 0, img_w, bar_h], fill="#1b2740")
    for i, col in enumerate(("#ff5f57", "#febc2e", "#28c840")):
        cx = pad + i * 22 * scale
        draw.ellipse([cx, bar_h / 2 - 7 * scale, cx + 14 * scale,
                      bar_h / 2 + 7 * scale], fill=col)
    draw.text((pad + 84 * scale, bar_h / 2 - base / 2), title, font=fab, fill="#aebdd4")

    y = bar_h + pad
    for ln in wrapped:
        color, bold = _line_color(ln)
        f_a = fab if bold else fa
        f_c = fcb if bold else fc
        x = pad
        for ch in ln:
            f = f_c if _is_cjk(ch) else f_a
            draw.text((x, y), ch, font=f, fill=color)
            x += draw.textlength(ch, font=f)
        y += line_h

    out = ASSETS / out_name
    img.save(out)
    print("terminal ->", out.name, img.size)


# ===========================================================================
# 2. Data charts
# ===========================================================================
def load_jsonl(path):
    records = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            records.append(json.loads(line))
    return records


def chart_temperatures():
    weather = load_jsonl(OUT / "weather.jsonl")

    def num(s):
        return int(re.search(r"-?\d+", str(s)).group())

    def label(d):
        n = re.match(r"(\d+)日", d).group(1)
        if "今天" in d:
            tag = "Today"
        elif "明天" in d:
            tag = "Tomorrow"
        elif "后天" in d:
            tag = "Day +2"
        else:
            wk = {"周一": "Mon", "周二": "Tue", "周三": "Wed", "周四": "Thu",
                  "周五": "Fri", "周六": "Sat", "周日": "Sun"}
            tag = next((v for k, v in wk.items() if k in d), "")
        return f"{n}\n{tag}"

    labels = [label(w["date"]) for w in weather]
    highs = [num(w["high"]) for w in weather]
    lows = [num(w["low"]) for w in weather]
    x = range(len(labels))

    fig, ax = plt.subplots(figsize=(10.5, 5.4))
    fig.subplots_adjust(top=0.86, bottom=0.13, left=0.08, right=0.97)
    w = 0.38
    b1 = ax.bar([i - w / 2 for i in x], highs, w, label="High (°C)",
                color=BLUE, edgecolor="white", zorder=3)
    b2 = ax.bar([i + w / 2 for i in x], lows, w, label="Low (°C)",
                color=TEAL, edgecolor="white", zorder=3)
    ax.plot(list(x), highs, "-o", color="#f0a202", lw=2.2, ms=6, zorder=4)
    ax.plot(list(x), lows, "-o", color="#7fd1b9", lw=2.2, ms=6, zorder=4)
    for bars in (b1, b2):
        for r in bars:
            ax.annotate(f"{r.get_height()}", (r.get_x() + r.get_width() / 2,
                        r.get_height()), xytext=(0, 3), textcoords="offset points",
                        ha="center", fontsize=9, color=NAVY, fontweight="bold")
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels, fontsize=9.5)
    ax.set_ylabel("Temperature (°C)")
    ax.set_title("Kunming 7-Day Forecast — High vs Low Temperature",
                 fontsize=14, fontweight="bold", color=NAVY, pad=14)
    ax.set_ylim(0, max(highs) + 5)
    ax.grid(axis="y", ls="--", alpha=0.35, zorder=0)
    ax.legend(frameon=False, ncol=2, loc="upper left")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.text(0.5, 0.015, "Source: weather.com.cn/weather/101290101.shtml — live Scrapy scrape",
             ha="center", fontsize=8.5, color=GREY)
    fig.savefig(ASSETS / "chart_temperatures.png")
    plt.close(fig)
    print("chart -> chart_temperatures.png")


def chart_weather_donut():
    weather = load_jsonl(OUT / "weather.jsonl")
    cmap = {"晴": "Sunny", "晴转多云": "Sunny → Cloudy", "多云": "Cloudy",
            "阴": "Overcast", "小雨": "Light rain"}
    counts = Counter(cmap.get(w["weather"], w["weather"]) for w in weather)
    labels = list(counts.keys())
    vals = list(counts.values())
    colors = ["#f0a202", BLUE, TEAL, "#8a97a8", "#5b8def"][:len(labels)]

    fig, ax = plt.subplots(figsize=(8.2, 5.8))
    fig.subplots_adjust(top=0.88, bottom=0.2, left=0.05, right=0.95)
    wedges, _, autotexts = ax.pie(
        vals, autopct=lambda p: f"{p:.0f}%", startangle=90,
        colors=colors, wedgeprops=dict(width=0.42, edgecolor="white", linewidth=2),
        pctdistance=0.78, textprops=dict(color="white", fontweight="bold", fontsize=11))
    ax.legend(wedges, [f"{l}  ({v} day{'s' if v > 1 else ''})" for l, v in zip(labels, vals)],
              loc="upper center", bbox_to_anchor=(0.5, -0.02), ncol=3, frameon=False, fontsize=10)
    ax.set_title("Weather Conditions Across the 7-Day Forecast",
                 fontsize=14, fontweight="bold", color=NAVY, pad=14)
    ax.text(0, 0, f"{sum(vals)}\ndays", ha="center", va="center",
            fontsize=15, fontweight="bold", color=NAVY)
    fig.savefig(ASSETS / "chart_weather_donut.png")
    plt.close(fig)
    print("chart -> chart_weather_donut.png")


def chart_douban_top10():
    movies = json.loads((OUT / "top250.json").read_text(encoding="utf-8"))
    top = sorted(movies, key=lambda m: m.get("votes") or 0, reverse=True)[:10]
    titles = [m["title"] for m in top][::-1]
    votes = [(m.get("votes") or 0) / 1e6 for m in top][::-1]

    fig, ax = plt.subplots(figsize=(10.5, 5.8))
    fig.subplots_adjust(top=0.86, bottom=0.1, left=0.2, right=0.95)
    bars = ax.barh(titles, votes, color=BLUE, edgecolor="white", zorder=3)
    bars[-1].set_color(TEAL)
    for r, v in zip(bars, votes):
        ax.text(v + 0.03, r.get_y() + r.get_height() / 2, f"{v:.2f}M",
                va="center", fontsize=9, color=NAVY, fontweight="bold")
    ax.set_xlabel("Number of raters (millions)")
    ax.set_title("Douban Top 250 — Most-Rated Films on Page 1 (Top 10 by votes)",
                 fontsize=13.5, fontweight="bold", color=NAVY, pad=12)
    ax.set_xlim(0, max(votes) * 1.18)
    ax.grid(axis="x", ls="--", alpha=0.35, zorder=0)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.tick_params(axis="y", labelsize=10.5)
    fig.text(0.2, 0.02, "Source: movie.douban.com/top250?start=0 — Requests + BeautifulSoup",
             fontsize=8.5, color=GREY)
    fig.savefig(ASSETS / "chart_douban_top10.png")
    plt.close(fig)
    print("chart -> chart_douban_top10.png")


def chart_events():
    events = json.loads((OUT / "python_events.json").read_text(encoding="utf-8"))

    def country(loc):
        parts = [p.strip() for p in loc.split(",")]
        if len(parts) >= 2:
            return parts[1] if parts[1] != "and Online" else parts[0]
        return parts[0]

    counts = Counter(country(e["location"]) for e in events)
    names = list(counts.keys())[::-1]
    vals = [counts[n] for n in names]

    fig, ax = plt.subplots(figsize=(9.8, 4.8))
    fig.subplots_adjust(top=0.84, bottom=0.12, left=0.18, right=0.95)
    bars = ax.barh(names, vals, color=TEAL, edgecolor="white", zorder=3)
    for r, v in zip(bars, vals):
        ax.text(v + 0.03, r.get_y() + r.get_height() / 2, str(v),
                va="center", fontsize=10, color=NAVY, fontweight="bold")
    ax.set_xlabel("Upcoming events (count)")
    ax.set_title("Python.org Events Calendar — Upcoming Events by Country",
                 fontsize=13.5, fontweight="bold", color=NAVY, pad=12)
    ax.set_xlim(0, max(vals) + 1)
    ax.grid(axis="x", ls="--", alpha=0.35, zorder=0)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.text(0.18, 0.02, "Source: python.org/events/python-events/ — live parse",
             fontsize=8.5, color=GREY)
    fig.savefig(ASSETS / "chart_events.png")
    plt.close(fig)
    print("chart -> chart_events.png")


# ===========================================================================
# 3. Architecture / flow diagrams
# ===========================================================================
def _box(ax, x, y, w, h, text, fc, ec, tc="#10233f", fs=10.5, bold=True, rad=0.02):
    p = FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0.008,rounding_size={rad}",
                       linewidth=1.6, edgecolor=ec, facecolor=fc, zorder=2)
    ax.add_patch(p)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=fs, color=tc, fontweight="bold" if bold else "normal", zorder=3)


def _arrow(ax, p1, p2, color=BLUE, lw=2.2, style="-|>", ls="-"):
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle=style, mutation_scale=16,
                                 linewidth=lw, color=color, linestyle=ls, zorder=1))


def diag_pipeline():
    fig, ax = plt.subplots(figsize=(12, 4.4))
    ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis("off")
    fig.subplots_adjust(left=0.02, right=0.98, top=0.88, bottom=0.06)
    ax.text(50, 94, "The Crawler Data Pipeline — From HTTP Request to Structured Data",
            ha="center", fontsize=15, fontweight="bold", color=NAVY)
    stages = [
        ("1 · REQUEST", "urllib / Requests\nURL · headers · timeout", BLUE_L, BLUE),
        ("2 · RESPONSE", "status · headers · body\nbytes / text", "#eef4fb", BLUE),
        ("3 · PARSE", "BeautifulSoup / Selector\nCSS · XPath · DOM tree", TEAL_L, TEAL),
        ("4 · STORE", "JSON · TXT · JSONL\nstructured records", GOLD_L, GOLD),
    ]
    w, h, y, gap = 20.5, 46, 28, 4.6
    x = 3
    centers = []
    for title, sub, fc, ec in stages:
        _box(ax, x, y, w, h, f"{title}\n\n{sub}", fc, ec, fs=10)
        centers.append((x + w, y + h / 2))
        x += w + gap
    for i in range(len(centers) - 1):
        _arrow(ax, centers[i], (centers[i + 1][0] - gap, centers[i + 1][1]), color=GREY)
    ax.text(50, 14, "Each stage is independently testable: request → transport → parse → persist.",
            ha="center", fontsize=10, color=GREY, style="italic")
    fig.savefig(ASSETS / "diag_pipeline.png")
    plt.close(fig)
    print("diagram -> diag_pipeline.png")


def diag_http_flow():
    fig, ax = plt.subplots(figsize=(12, 6.8))
    ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis("off")
    fig.subplots_adjust(left=0.02, right=0.98, top=0.9, bottom=0.05)
    ax.text(50, 95, "HTTP Request / Response and Data Extraction",
            ha="center", fontsize=15, fontweight="bold", color=NAVY)
    _box(ax, 6, 58, 24, 16, "Python Client\nurllib.request / requests", BLUE_L, BLUE, fs=11)
    _box(ax, 70, 58, 24, 16, "Target Website\nweather.com.cn · python.org", "#ffffff", "#9fb6cf", fs=10.5)
    _arrow(ax, (30, 70), (70, 70), color=BLUE)
    ax.text(50, 73.2, "HTTP Request  (URL + User-Agent)", ha="center", fontsize=9.5,
            color=BLUE, fontweight="bold")
    _arrow(ax, (70, 63), (30, 63), color=TEAL)
    ax.text(50, 59.8, "HTTP Response  (status · headers · body)", ha="center", fontsize=9.5,
            color=TEAL, fontweight="bold")
    _box(ax, 12, 18, 28, 15, "HTML Parser\nBeautifulSoup / Scrapy Selector", TEAL_L, TEAL, fs=10.5)
    _box(ax, 60, 18, 28, 15, "Structured Output\nJSON · TXT · JSONL", GOLD_L, GOLD, fs=10.5)
    _arrow(ax, (18, 58), (24, 33), color=GREY)
    _arrow(ax, (40, 25.5), (60, 25.5), color=GOLD)
    ax.text(50, 28.6, "locate nodes → extract fields", ha="center", fontsize=9, color=GOLD)
    ax.text(50, 7, "Binary resources (images) are saved directly from response.content;",
            ha="center", fontsize=9.5, color=GREY, style="italic")
    ax.text(50, 3.5, "text resources are decoded with the response charset before parsing.",
            ha="center", fontsize=9.5, color=GREY, style="italic")
    fig.savefig(ASSETS / "diag_http_flow.png")
    plt.close(fig)
    print("diagram -> diag_http_flow.png")


def diag_scrapy_arch():
    fig, ax = plt.subplots(figsize=(12, 7.8))
    ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis("off")
    fig.subplots_adjust(left=0.02, right=0.98, top=0.92, bottom=0.04)
    ax.text(50, 96, "Scrapy Component Architecture and the Request Loop",
            ha="center", fontsize=15, fontweight="bold", color=NAVY)

    _box(ax, 39, 43, 22, 15, "Scrapy Engine\ncoordinates data flow", NAVY, NAVY, tc="white", fs=11.5)
    _box(ax, 4, 45, 20, 12, "Spider\nparse() callback", TEAL_L, TEAL, fs=10.5)
    _box(ax, 40, 80, 20, 9, "Scheduler\nqueue + de-duplication", "#ffffff", BLUE, fs=10)
    _box(ax, 76, 45, 20, 12, "Downloader\nexecutes HTTP", BLUE_L, BLUE, fs=10.5)
    _box(ax, 39, 8, 22, 12, "Item Pipeline\nweather.txt / .jsonl", GOLD_L, GOLD, fs=10)
    _box(ax, 79, 80, 15, 8, "Website", "#ffffff", "#9fb6cf", fs=10)

    _arrow(ax, (24, 53), (39, 53), color=BLUE)
    ax.text(31.5, 55.6, "1 Request", fontsize=8.8, color=BLUE, fontweight="bold", ha="center")
    _arrow(ax, (39, 48), (24, 48), color=TEAL)
    ax.text(31.5, 45.4, "4 callback", fontsize=8.8, color=TEAL, fontweight="bold", ha="center")

    _arrow(ax, (46, 58), (46, 80), color=BLUE)
    ax.text(44.4, 69, "2 enqueue", fontsize=8.8, color=BLUE, fontweight="bold", ha="right", va="center")
    _arrow(ax, (54, 80), (54, 58), color=TEAL)
    ax.text(55.6, 69, "dequeue", fontsize=8.8, color=TEAL, ha="left", va="center")

    _arrow(ax, (61, 53), (76, 53), color=BLUE)
    ax.text(68.5, 55.6, "3 Request", fontsize=8.8, color=BLUE, fontweight="bold", ha="center")
    _arrow(ax, (76, 48), (61, 48), color=TEAL)
    ax.text(68.5, 45.4, "Response", fontsize=8.8, color=TEAL, ha="center")

    _arrow(ax, (85, 57), (85, 80), color=BLUE)
    _arrow(ax, (88, 80), (88, 57), color=TEAL)
    ax.text(90.2, 68.5, "HTTP", fontsize=8.8, color=GREY, ha="left", va="center")

    _arrow(ax, (50, 43), (50, 20), color=GOLD)
    ax.text(51.6, 31.5, "Item", fontsize=9.5, color=GOLD, fontweight="bold", va="center")

    ax.text(50, 3, "Spider Middleware and Downloader Middleware sit between the Engine and their components.",
            ha="center", fontsize=9.5, color=GREY, style="italic")
    fig.savefig(ASSETS / "diag_scrapy_arch.png")
    plt.close(fig)
    print("diagram -> diag_scrapy_arch.png")


def diag_dom_mapping():
    fig, ax = plt.subplots(figsize=(12, 6.8))
    ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis("off")
    fig.subplots_adjust(left=0.02, right=0.98, top=0.9, bottom=0.05)
    ax.text(50, 95, "Kunming Forecast DOM Tree and Field Mapping",
            ha="center", fontsize=15, fontweight="bold", color=NAVY)

    _box(ax, 3, 46, 22, 13, "ul.t.clearfix\n7-day forecast list", BLUE_L, BLUE, fs=10.5)
    _box(ax, 31, 46, 15, 13, "li × 7\none forecast day", "#ffffff", BLUE, fs=10.5)
    _arrow(ax, (25, 52.5), (31, 52.5), color=BLUE)

    rows = [
        ("h1", "date label  →  29日（今天）", TEAL_L, TEAL),
        ("p.wea", "weather  →  title attribute / visible text", TEAL_L, TEAL),
        ("p.tem span / i", "high / low temperature  →  16 / 0℃", GOLD_L, GOLD),
        ("p.win em span / i", "wind direction + force  →  西南风 / <3级", GOLD_L, GOLD),
    ]
    y = 80
    for sel, desc, fc, ec in rows:
        _box(ax, 52, y - 5.5, 45, 10.5, f"{sel}   —   {desc}", fc, ec, fs=9.3, bold=False)
        _arrow(ax, (46, 52.5), (52, y), color=GREY, lw=1.5)
        y -= 16.5

    ax.text(24, 30, "Strategy: locate the repeating list,\niterate over every <li>, then extract\n"
                    "fields relative to the current day node.",
            ha="center", va="center", fontsize=9.5, color=GREY, style="italic")
    fig.savefig(ASSETS / "diag_dom_mapping.png")
    plt.close(fig)
    print("diagram -> diag_dom_mapping.png")


def diag_control_flow():
    fig, ax = plt.subplots(figsize=(12, 7.2))
    ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis("off")
    fig.subplots_adjust(left=0.02, right=0.98, top=0.92, bottom=0.04)
    ax.text(50, 96, "Control Flow: Requests + BeautifulSoup vs Scrapy",
            ha="center", fontsize=15, fontweight="bold", color=NAVY)

    # Lane A
    ax.add_patch(FancyBboxPatch((2, 62), 96, 26, boxstyle="round,pad=0.01,rounding_size=0.02",
                                facecolor=BLUE_L, edgecolor=BLUE, lw=1.6, zorder=0))
    ax.text(4, 85.2, "A · Requests + BeautifulSoup — linear script", fontsize=11.5,
            fontweight="bold", color=BLUE)
    a_steps = ["GET page", "raise_for_status", "BeautifulSoup parse", "loop .item", "write JSON"]
    x = 4
    for i, s in enumerate(a_steps):
        _box(ax, x, 69, 16.5, 9, s, "#ffffff", BLUE, fs=8.8)
        if i < len(a_steps) - 1:
            _arrow(ax, (x + 16.5, 73.5), (x + 18.7, 73.5), color=BLUE, lw=1.8)
        x += 18.7
    ax.text(50, 64.2, "The programmer explicitly orders every step; one request per run.",
            ha="center", fontsize=9.5, color=GREY, style="italic")

    # Lane B
    ax.add_patch(FancyBboxPatch((2, 12), 96, 42, boxstyle="round,pad=0.01,rounding_size=0.02",
                                facecolor=TEAL_L, edgecolor=TEAL, lw=1.6, zorder=0))
    ax.text(4, 51.2, "B · Scrapy — event-driven framework", fontsize=11.5,
            fontweight="bold", color=TEAL)
    b_steps = ["start_urls", "Engine + Scheduler", "Downloader", "parse() callback", "Item → Pipeline"]
    x = 4
    for i, s in enumerate(b_steps):
        _box(ax, x, 37, 16.5, 9, s, "#ffffff", TEAL, fs=8.6)
        if i < len(b_steps) - 1:
            _arrow(ax, (x + 16.5, 41.5), (x + 18.7, 41.5), color=TEAL, lw=1.8)
        x += 18.7
    ax.text(50, 29, "Scrapy schedules requests and handles retries, robots.txt, middleware and pipelines;",
            ha="center", fontsize=9.5, color=GREY, style="italic")
    ax.text(50, 24.5, "the Spider only defines what to fetch and how to parse.",
            ha="center", fontsize=9.5, color=GREY, style="italic")
    ax.text(50, 17.5, "New requests yielded from parse() re-enter the Scheduler — pagination is declarative.",
            ha="center", fontsize=9.5, color=TEAL, fontweight="bold")
    fig.savefig(ASSETS / "diag_control_flow.png")
    plt.close(fig)
    print("diagram -> diag_control_flow.png")


# ===========================================================================
# Main
# ===========================================================================
def main():
    render_terminal("01_urllib_log.txt", "term_01_urllib.png",
                    "Windows PowerShell — 01_urllib_yunnan_weather.py")
    render_terminal("02_image_download_log.txt", "term_02_image.png",
                    "Windows PowerShell — 02_requests_download_python_logo.py")
    render_terminal("03_douban_log.txt", "term_03_douban.png",
                    "Windows PowerShell — 03_bs4_douban_top250.py")
    render_terminal("03b_python_events_log.txt", "term_03b_events.png",
                    "Windows PowerShell — 03b_bs4_python_events.py")
    render_terminal("04_scrapy_crawl_log.txt", "term_04_scrapy.png",
                    "Windows PowerShell — scrapy crawl everyCity",
                    max_width=1150,
                    keep=["###", "Scrapy 2.20.0 started", "'Python':",
                          "Enabled item pipelines", "WeatherSpiderPipeline",
                          "Spider opened", "Crawled 0 pages", "Closing spider",
                          "Dumping Scrapy stats", "item_scraped_count",
                          "response_status_count/200", "robotstxt/response_status_count/200",
                          "finish_reason", "Spider closed", "CRAWL_EXIT"])
    render_terminal("04_scrapy_setup_log.txt", "term_04_setup.png",
                    "Windows PowerShell — scrapy startproject / genspider")

    chart_temperatures()
    chart_weather_donut()
    chart_douban_top10()
    chart_events()

    diag_pipeline()
    diag_http_flow()
    diag_scrapy_arch()
    diag_dom_mapping()
    diag_control_flow()

    print("All figures written to", ASSETS)


if __name__ == "__main__":
    main()
