#!/usr/bin/env python3
"""Bake the window icon into src/wmicon.blood for the _NET_WM_ICON property.

The icon is the 5-calc-card design from tools/make_icons.py, rendered at 1024px
and downscaled to the sizes taskbars ask for. The payload is exactly the X11
_NET_WM_ICON property body: per image, u32 width, u32 height, then width*height
0xAARRGGBB pixels in native (little-endian) order.

Usage: python3 tools/embed_wmicon.py   (run after changing the icon design)
"""
import os
import struct
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import make_icons as mk  # noqa: E402  (same folder)

SIZES = [48, 32, 24, 16]
OUT = os.path.join(ROOT, "src", "wmicon.blood")


def payload(img):
    out = bytearray()
    for s in SIZES:
        im = img.resize((s, s), Image.LANCZOS)
        px = im.load()
        out += struct.pack("<II", s, s)
        for y in range(s):
            for x in range(s):
                r, g, b, a = px[x, y]
                out += struct.pack("<I", (a << 24) | (r << 16) | (g << 8) | b)
    return bytes(out)


def main():
    master = mk.c5_calc_card()  # 1024px RGBA master of the chosen design
    data = payload(master)
    lit = "".join("\\x%02x" % b for b in data)
    text = (
        "/// The window icon for _NET_WM_ICON, made by tools/embed_wmicon.py.\n"
        "/// Generated: do not edit. Images: %s px, 0xAARRGGBB pixels.\n"
        "namespace wmicon\n\n"
        "pub const DATA: [u8; %d] = b\"%s\"\n"
    ) % (", ".join(str(s) for s in SIZES), len(data), lit)
    with open(OUT, "w") as f:
        f.write(text)
    print(f"wrote {OUT} ({len(data)} bytes of pixels for {SIZES})")


if __name__ == "__main__":
    main()