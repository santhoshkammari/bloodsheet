#!/usr/bin/env python3
"""Render the README benchmark graph and docs/bench.md from docs/bench-data.json.

The JSON holds measured numbers (bench/compare.py, bench/start.py, bench/big.py):
  time_s: {app: {case: seconds-to-ready}}
  mem_mb: {app: {case: PSS megabytes}}
  note:   free-text line about cases the others cannot do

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

COLORS = {"bloodsheet": "#107c41", "gnumeric": "#7a8894", "libreoffice": "#e07b39"}
NAMES = {"bloodsheet": "Bloodsheet", "gnumeric": "Gnumeric", "libreoffice": "LibreOffice Calc"}


def main():
    d = json.load(open(DATA))
    cases = d["cases"]  # ordered list of case keys
    labels = d["labels"]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6))
    for ax, key, unit, title in (
        (axes[0], "time_s", "s", "Time to ready (seconds, log scale)"),
        (axes[1], "mem_mb", "MB", "Memory in use, PSS (MB, log scale)"),
    ):
        n = len(d[key])
        width = 0.8 / n
        for i, app in enumerate(d[key]):
            vals = [d[key][app].get(c) for c in cases]
            xs = [k + (i - (n - 1) / 2) * width for k in range(len(cases))]
            bars = ax.bar(xs, vals, width * 0.92, color=COLORS[app],
                         label=NAMES[app], edgecolor="none")
            for x, v in zip(xs, vals):
                if v is not None:
                    ax.annotate(f"{v:g}", (x, v), textcoords="offset points",
                                xytext=(0, 3), ha="center", fontsize=8.5,
                                fontweight="bold" if app == "bloodsheet" else "normal")
        ax.set_yscale("log")
        ax.set_xticks(range(len(cases)), labels, fontsize=9)
        ax.set_title(title, fontsize=10.5)
        vals = [v for a in d[key].values() for v in a.values() if v]
        ax.set_ylim(bottom=min(vals) * 0.5, top=max(vals) * 6)
        ax.grid(axis="y", alpha=.25, linewidth=.6)
        ax.spines[["top", "right"]].set_visible(False)
    handles, labs = axes[0].get_legend_handles_labels()
    fig.legend(handles, labs, loc="lower center", bbox_to_anchor=(.5, .075), ncol=3, frameon=False, fontsize=9)
    fig.suptitle("Bloodsheet vs Gnumeric and LibreOffice on the same laptop", fontsize=12, y=1.0)
    fig.text(.5, .012, d.get("foot", ""), ha="center", va="bottom", fontsize=7.5, color="#555")
    fig.tight_layout(rect=(0, .13, 1, .97))
    fig.savefig(PNG, dpi=150)

    with open(MD, "w") as f:
        f.write("# Benchmarks\n\n")
        f.write(f"![Bloodsheet benchmark graph](bench.png)\n\n")
        f.write(d.get("note", "") + "\n\n")
        f.write("| App | " + " | ".join(labels) + " (s) | " + " | ".join(labels) + " PSS (MB) |\n")
        f.write("|---|" + "---|" * (2 * len(labels)) + "\n")
        for app in d["time_s"]:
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