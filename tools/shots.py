#!/usr/bin/env python3
"""Regenerates the README showcase pictures on a private X server.

Usage: shots.py BINARY OUTDIR   (needs Xvfb, xdotool, ImageMagick)

Writes look-sheet.png (grid, ribbon, bold header, live formulas),
look-formula.png (editing a formula in the cell and the formula bar) and
look-suggest.png (the formula-suggest popup). docs/filter.png is the filter list.
"""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "tests"))
from drive import App  # noqa: E402


def main():
    binary, out = sys.argv[1], sys.argv[2]

    def row(r, *vals):
        for i, v in enumerate(vals):
            a.goto(f"{chr(65 + i)}{r}")
            a.type(v)
            a.key("Return")

    a = App(binary, display=":78", size="1366x700")
    row(1, "Name", "Qty", "Price", "Total")
    a.goto("A1")
    a.key("shift+Right", "shift+Right", "shift+Right", "ctrl+b")
    row(2, "Pear", "3", "1.5", "=B2*C2")
    row(3, "Apple", "7", "0.8", "=B3*C3")
    row(4, "Fig", "12", "2.25", "=B4*C4")
    a.goto("A5"); a.type("Total"); a.key("Return")
    a.goto("D5"); a.type("=SUM(D2:D4)"); a.key("Return")
    a.goto("D5"); time.sleep(.3)
    a.shot(f"{out}/look-sheet.png")
    a.goto("D2"); a.key("F2"); time.sleep(.2)
    a.shot(f"{out}/look-formula.png"); a.key("Escape")
    a.goto("F6"); a.type("=su"); time.sleep(.4)
    a.shot(f"{out}/look-suggest.png"); a.key("Escape")
    a.close()
    print("wrote look-sheet.png, look-formula.png, look-suggest.png to", out)


if __name__ == "__main__":
    main()