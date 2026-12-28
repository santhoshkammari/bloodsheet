#!/usr/bin/env python3
"""Render the README benchmark graph and docs/bench.md from docs/bench-data.json.

Horizontal bars, one colour for Bloodsheet, grey for the others, the multiplier
written next to the bars. The JSON holds measured numbers:
  time_s: {app: {case: seconds-to-ready}}
  mem_mb: {app: {case: PSS megabytes}}
  note / foot / method: short strings for docs/bench.md and the figure footer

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
COLORS = {"bloodsheet": "#107c41", "gnumeric": "#8f9aa5", "libreoffice": "#c3ccd4"}


def fmt_time(v):
    return f"{v:g}"


def fmt_mem(v):
    return f"{v:.0f}"


def main():
    d = json.load(open(DATA))
    cases = d["cases"]
    labels = d["labels"]
    headline = d.get("headline") or "Bloodsheet vs Gnumeric and LibreOffice"
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.4))
    for ax, key, fmt, title in (
        (axes[0], "time_s", fmt_time, "Time to ready (seconds, log)"),
        (axes[1], "mem_mb", fmt_mem, "Memory in use, PSS (MB, log)"),
    ):
        y = 0
        groups = []
        for gi, case in enumerate(cases):
            top = y
            for app in reversed(APPS):  # bloodsheet ends up on top after the flip
                v = d[key][app].get(case)
                ax.barh(y, v, height=0.72, color=COLORS[app], edgecolor="none")
                ax.annotate(fmt(v), (v, y), textcoords="offset points", xytext=(5, -3),
                            fontsize=9, fontweight="bold" if app == "bloodsheet" else "normal",
                            color="#107c41" if app == "bloodsheet" else "#444")
                y -= 1
            groups.append((labels[gi], (top + y + 1) / 2))
            y -= 0.9
        ax.set_yticks([g[1] for g in groups], [g[0] for g in groups], fontsize=10)
        ax.invert_yaxis()
        vals = [v for a in d[key].values() for v in a.values() if v]
        ax.set_xscale("log")
        ax.set_xlim(left=min(vals) * 0.5, right=max(vals) * 25)
        ax.set_title(title, fontsize=10.5, loc="left", color="#333")
        ax.grid(axis="x", alpha=.25, linewidth=.6)
        for s in ("top", "right", "left"):
            ax.spines[s].set_visible(False)
        ax.tick_params(axis="y", length=0)
    handles = [plt.Rectangle((0, 0), 1, 1, color=COLORS[a]) for a in APPS]
    fig.legend(handles, [NAMES[a] for a in APPS], loc="lower center", bbox_to_anchor=(.5, -.02),
               ncol=3, frameon=False, fontsize=9)
    fig.suptitle(headline, fontsize=13, fontweight="bold", y=.98)
    fig.text(.5, .045, d.get("foot", ""), ha="center", fontsize=7.5, color="#777")
    fig.tight_layout(rect=(0, .09, 1, .93))
    fig.savefig(PNG, dpi=150, bbox_inches="tight")

    with open(MD, "w") as f:
        f.write("# Benchmarks\n\n")
        f.write(f"![Bloodsheet benchmark graph](bench.png)\n\n")
        f.write(d.get("note", "") + "\n\n")
        f.write("| App | " + " | ".join(labels) + " (s) | " + " | ".join(labels) + " PSS (MB) |\n")
        f.write("|---|" + "---|" * (2 * len(labels)) + "\n")
        for app in APPS:
            row = f"| {NAMES[app]} | " + " | ".join(
                f"{d['time_s'][app].get(c):g}" if d["time_s"][app].get(c) is not None else "—"
                for c in cases) + " | " + " | ".join(
                f"{d['mem_mb'][app].get(c):.0f}" if d["mem_mb"][app].get(c) is not None else "—"
                for c in cases) + " |\n"
            f.write(row)
        f.write("\nMethod: " + d.get("method", "") + "\n")
    print("wrote", PNG, "and", MD)


if __name__ == "__main__":
    main()