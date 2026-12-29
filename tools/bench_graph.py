#!/usr/bin/env python3
"""Render the README benchmark graph and docs/bench.md from docs/bench-data.json.

Vertical grouped bars, one accent colour for Bloodsheet, grey for the others, the
number written on every bar. Four panels: time to ready, memory in use, a small
workbook conversion, installed size. The JSON holds measured numbers:
  cases / labels:      open scenarios, in chart order
  time_s:               {app: {case: seconds-to-ready}}   (None = rival not run)
  mem_mb:               {app: {case: PSS megabytes}}
  convert_s:            {app: seconds, 1,000-row xlsx -> csv}
  install_mb:           {app: megabytes on disk after install}
  headline_case:        case the suptitle multipliers come from
  note / foot / method: short strings for docs/bench.md and the figure footer

The headline multipliers are computed from the numbers above, never typed in.

Usage: python3 tools/bench_graph.py
"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "docs", "bench-data.json")
PNG = os.path.join(ROOT, "docs", "bench.png")
MD = os.path.join(ROOT, "docs", "bench.md")

APPS = ["bloodsheet", "gnumeric", "libreoffice"]
NAMES = {"bloodsheet": "Bloodsheet", "gnumeric": "Gnumeric", "libreoffice": "LibreOffice Calc"}
COLORS = {"bloodsheet": "#1a7f37", "gnumeric": "#0969da", "libreoffice": "#8250df"}
GREEN = "#1a7f37"


def fmt_time(v):
    return f"{v:g}"


def fmt_mb(v):
    s = f"{v:.1f}"
    return s[:-2] if s.endswith(".0") else s


def grouped(ax, series, cases, labels, fmt, title, short=None):
    """Vertical grouped bars: one cluster per group, one bar per app."""
    d_labels = short or labels
    n, width = len(cases), 0.26
    for gi, case in enumerate(cases):
        for i, app in enumerate(APPS):
            v = series[app].get(case)
            if v is None:
                continue
            x = gi + (i - 1) * width
            ax.bar(x, v, width=width * 0.92, color=COLORS[app], edgecolor="none")
            ax.annotate(fmt(v), (x, v), textcoords="offset points", xytext=(0, 3),
                        ha="center", fontsize=8,
                        fontweight="bold" if app == "bloodsheet" else "normal",
                        color=GREEN if app == "bloodsheet" else "#444")
    ax.set_xticks(range(len(cases)), d_labels, fontsize=9)
    ax.set_yscale("log")
    vals = [v for a in series.values() for v in a.values() if v]
    ax.set_ylim(top=max(vals) * 10)
    for gi, case in enumerate(cases):
        for i, app in enumerate(APPS):
            if series[app].get(case) is None:
                ax.text(gi + (i - 1) * width, ax.get_ylim()[0] * 1.05, "n/a", ha="center",
                        va="bottom", fontsize=7.5, color="#999")
    ax.set_title(title, fontsize=10.5, loc="left", color="#333")
    ax.grid(axis="y", alpha=.25, linewidth=.6)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.tick_params(axis="x", length=0)


def single(ax, series, fmt, title):
    """Vertical bars, one per app, app names on the x axis."""
    for i, app in enumerate(APPS):
        v = series.get(app)
        if v is None:
            continue
        ax.bar(i, v, width=.6, color=COLORS[app], edgecolor="none")
        ax.annotate(fmt(v), (i, v), textcoords="offset points", xytext=(0, 3),
                    ha="center", fontsize=8.5,
                    fontweight="bold" if app == "bloodsheet" else "normal",
                    color=GREEN if app == "bloodsheet" else "#444")
    ax.set_xticks(range(len(APPS)), [NAMES[a] for a in APPS], fontsize=9)
    ax.set_yscale("log")
    ax.set_ylim(top=max(v for v in series.values() if v) * 30)
    ax.set_title(title, fontsize=10.5, loc="left", color="#333")
    ax.grid(axis="y", alpha=.25, linewidth=.6)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.tick_params(axis="x", length=0)


def headline(d):
    """Multipliers for the suptitle, computed from the measured numbers."""
    case = d.get("headline_case", d["cases"][0])
    bs = d["time_s"]["bloodsheet"][case]
    rivals = [v for a in ("gnumeric", "libreoffice") if (v := d["time_s"][a].get(case))]
    faster = max(rivals) / bs if rivals else None
    bs_m = d["mem_mb"]["bloodsheet"][case]
    rivals_m = [v for a in ("gnumeric", "libreoffice") if (v := d["mem_mb"][a].get(case))]
    lighter = max(rivals_m) / bs_m if rivals_m else None
    label = d["labels"][d["cases"].index(case)]
    bits = []
    if faster:
        bits.append(f"opens it ~{faster:,.0f}\u00d7 faster".replace(",", ""))
    if lighter:
        bits.append(f"stays ~{lighter:.0f}\u00d7 lighter")
    return f"A {label}: " + " and ".join(bits) if bits else "Bloodsheet vs Gnumeric and LibreOffice"


def main():
    d = json.load(open(DATA))
    cases, labels = d["cases"], d["labels"]
    fig, axes = plt.subplots(2, 2, figsize=(10.5, 8.6))
    grouped(axes[0][0], d["time_s"], cases, labels, fmt_time, "Time to ready (seconds, log)", d.get("short_labels"))
    grouped(axes[0][1], d["mem_mb"], cases, labels, fmt_mb, "Memory in use, PSS (MB, log)", d.get("short_labels"))
    single(axes[1][0], d["convert_s"], fmt_time, "Convert a 1,000-row xlsx to csv (seconds, log)")
    single(axes[1][1], d["install_mb"], fmt_mb, "Installed size (MB, log)")
    handles = [plt.Rectangle((0, 0), 1, 1, color=COLORS[a]) for a in APPS]
    fig.legend(handles, [NAMES[a] for a in APPS], loc="lower center", bbox_to_anchor=(.5, .015),
               ncol=3, frameon=False, fontsize=9)
    fig.suptitle(headline(d), fontsize=13, fontweight="bold", y=.985)
    fig.text(.5, .062, d.get("foot", ""), ha="center", fontsize=7.5, color="#777")
    fig.tight_layout(rect=(0, .105, 1, .935))
    fig.savefig(PNG, dpi=150, bbox_inches="tight")

    with open(MD, "w") as f:
        f.write("# Benchmarks\n\n")
        f.write("![Bloodsheet benchmark graph](bench.png)\n\n")
        f.write(d.get("note", "") + "\n\n")
        f.write("| App | " + " | ".join(labels) + " (s) | " + " | ".join(labels) + " PSS (MB) |\n")
        f.write("|---|" + "---|" * (2 * len(labels)) + "\n")
        for app in APPS:
            cells = [f"{d['time_s'][app].get(c):g}" if d["time_s"][app].get(c) is not None else "—"
                     for c in cases] + \
                    [f"{d['mem_mb'][app].get(c):.0f}" if d["mem_mb"][app].get(c) is not None else "—"
                     for c in cases]
            f.write(f"| {NAMES[app]} | " + " | ".join(cells) + " |\n")
        f.write("\n| Also measured | Bloodsheet | Gnumeric | LibreOffice Calc |\n")
        f.write("|---|---|---|---|\n")
        f.write(f"| Convert 1,000-row xlsx to csv (s) | {d['convert_s']['bloodsheet']:g} | "
                f"{d['convert_s']['gnumeric']:g} | {d['convert_s']['libreoffice']:g} |\n")
        f.write(f"| Installed size (MB) | {fmt_mb(d['install_mb']['bloodsheet'])} | "
                f"{fmt_mb(d['install_mb']['gnumeric'])} | {fmt_mb(d['install_mb']['libreoffice'])} |\n")
        f.write("\nMethod: " + d.get("method", "") + "\n")
    print("wrote", PNG, "and", MD)
    print("headline:", headline(d))


if __name__ == "__main__":
    main()