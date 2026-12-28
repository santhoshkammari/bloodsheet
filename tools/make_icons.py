#!/usr/bin/env python3
"""Render Bloodsheet window-icon candidates.

Style reference: anomalyco/bloodshot assets/hex-app-icon.png — dark gradient
tile, embossed/beveled metal, specular highlights, soft outer glow.
Palette from src/pen.blood: GREEN 0x107c41, INK 0x242424, BACK 0xf3f2f1.
Blood brand red (docs/assets/blood.svg): 0xdc1f3a.

Usage: python3 tools/make_icons.py [--sheet]
Writes docs/icons/candidates/*.png (256 + small sizes) and candidates.html.
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "docs", "icons", "candidates")
FONT = os.path.join(ROOT, "fonts", "Carlito-Bold.ttf")

GREEN = (0x10, 0x7C, 0x41)
GREEN_HI = (0x1E, 0xA8, 0x5E)
GREEN_LO = (0x0A, 0x5A, 0x2E)
INK_HI = (0x2E, 0x2E, 0x2E)
INK_LO = (0x0B, 0x0B, 0x0B)
PAPER_HI = (0xFF, 0xFF, 0xFF)
PAPER_LO = (0xE4, 0xE1, 0xDD)
RED_HI = (0xFF, 0x5A, 0x6E)
RED = (0xDC, 0x1F, 0x3A)
RED_LO = (0x7E, 0x0C, 0x1E)
WHITE = (0xFF, 0xFF, 0xFF)

SS = 4
SIZE = 256
S = SIZE * SS


def arr(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


def vgrad(top, bottom):
    """Vertical gradient as float RGBA array (h, w, 4)."""
    t = np.linspace(0, 1, S)[:, None, None]
    a = np.array(top, np.float64) * (1 - t) + np.array(bottom, np.float64) * t
    a = np.repeat(a, S, axis=1)
    return np.concatenate([a, np.full((S, S, 1), 255.0)], axis=2)


def radial_alpha(cx, cy, r, strength):
    """Soft radial falloff (0..strength), float array."""
    y, x = np.mgrid[0:S, 0:S].astype(np.float64)
    d = np.sqrt((x - cx) ** 2 + (y - cy) ** 2) / r
    return np.clip(1 - d, 0, 1) ** 2 * strength


def shift(m, dx, dy):
    """Translate a 0/1 float mask, edges filled with 0."""
    dx, dy = int(round(dx)), int(round(dy))
    out = np.zeros_like(m)
    h, w = m.shape
    y0, y1 = max(0, dy), h + min(0, dy)
    x0, x1 = max(0, dx), w + min(0, dx)
    out[y0:y1, x0:x1] = m[max(0, -dy):h - max(0, dy), max(0, -dx):w - max(0, dx)]
    return out


def blur_mask(m, radius):
    im = arr(np.dstack([m * 255] * 3 + [m * 255]))
    im = im.filter(ImageFilter.GaussianBlur(radius))
    return np.asarray(im, np.float64)[..., 3] / 255.0


def over(base, mask, color, alpha=1.0):
    """Paint `color` onto float RGBA `base` through 0..1 `mask` (in place)."""
    a = (np.asarray(mask, np.float64) * alpha)[..., None]
    col = np.array(color, np.float64)
    base[..., :3] = base[..., :3] * (1 - a) + col * a
    base[..., 3:4] = np.maximum(base[..., 3:4], a[..., 0:1] * 255)


def bevel(base, mask, depth, light=200.0, dark=120.0, blur=None):
    """Raised bevel on `mask`: light rim top-left, dark rim bottom-right.

    Paints edges only; the caller fills the body first.
    """
    bl = blur if blur is not None else max(1.0, depth * 0.7)
    lm = blur_mask(np.clip(mask - shift(mask, depth, depth), 0, 1), bl)
    dm = blur_mask(np.clip(mask - shift(mask, -depth, -depth), 0, 1), bl)
    over(base, lm, WHITE, light / 255.0)
    over(base, dm, (0, 0, 0), dark / 255.0)


def chrome_fill(base, mask, top, mid, bot):
    """Metallic vertical gradient inside `mask` with banding like brushed chrome."""
    t = np.linspace(0, 1, S)[:, None, None]
    t = t * t * (3 - 2 * t)  # smoothstep for crisper metal bands
    stops = np.array([top, mid, bot], np.float64)
    tt = np.where(t < 0.5, t * 2, (t - 0.5) * 2)
    idx = (t >= 0.5).astype(np.float64)
    col = stops[0] * (1 - tt) + stops[1] * tt
    col2 = stops[1] * (1 - tt) + stops[2] * tt
    col = col * (1 - idx) + col2 * idx
    a = np.repeat(col, S, axis=1)
    base[..., :3] = base[..., :3] * (1 - mask[..., None]) + a[..., :3] * mask[..., None]
    base[..., 3:4] = np.maximum(base[..., 3:4], mask[..., None] * 255)


def rounded_mask(radius_frac=0.22, inset_frac=0.0):
    im = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(im)
    i = S * inset_frac
    d.rounded_rectangle([i, i, S - 1 - i, S - 1 - i], radius=S * radius_frac, fill=255)
    return np.asarray(im, np.float64) / 255.0


def drop_mask(cx, cy, h, r_ratio=0.36):
    im = Image.new("L", (S, S), 0)
    ImageDraw.Draw(im).polygon(drop_poly(cx, cy, h, h * r_ratio), fill=255)
    return np.asarray(im, np.float64) / 255.0


def drop_poly(cx, cy, h, r):
    """Blood-drop outline: tip up, cubic sides, round bottom."""
    top = cy - h
    ccx, ccy = cx, cy - r

    def cubic(p0, p1, p2, p3, n=48):
        pts = []
        for i in range(n + 1):
            t = i / n
            mt = 1 - t
            x = mt**3 * p0[0] + 3 * mt**2 * t * p1[0] + 3 * mt * t**2 * p2[0] + t**3 * p3[0]
            y = mt**3 * p0[1] + 3 * mt**2 * t * p1[1] + 3 * mt * t**2 * p2[1] + t**3 * p3[1]
            pts.append((x, y))
        return pts

    left = cubic((cx, top), (cx - 0.10 * r, top + 0.38 * h),
                 (cx - r, ccy - 1.15 * r), (cx - r, ccy))
    right = cubic((cx + r, ccy), (cx + r, ccy - 1.15 * r),
                  (cx + 0.10 * r, top + 0.38 * h), (cx, top))
    arc = []
    for i in range(1, 64):
        th = math.pi - math.pi * i / 64
        arc.append((ccx + r * math.cos(th), ccy + r * math.sin(th)))
    return left + arc + right


def glossy_drop(base, cx, cy, h, shadow=True):
    """Candy-red 3D drop: radial body, specular hit, bounce light, contact shadow."""
    r = h * 0.36
    m = drop_mask(cx, cy, h)
    if shadow:
        sm = blur_mask(shift(m, 0, h * 0.05), h * 0.06)
        over(base, sm, (0, 0, 0), 0.45)
    # body: radial gradient from upper-left of the drop
    y, x = np.mgrid[0:S, 0:S].astype(np.float64)
    d = np.sqrt((x - (cx - r * 0.45)) ** 2 + (y - (cy - h * 0.62)) ** 2) / (h * 1.15)
    t = np.clip(d, 0, 1)[..., None] ** 1.35
    body = np.array(RED_HI, np.float64) * (1 - t) + np.array(RED, np.float64) * t
    body = body * (1 - t * 0.55) + np.array(RED_LO, np.float64) * (t * 0.55)
    base[..., :3] = base[..., :3] * (1 - m[..., None]) + body * m[..., None]
    base[..., 3:4] = np.maximum(base[..., 3:4], m[..., None] * 255)
    # bounce light along the bottom rim
    lm = blur_mask(np.clip(m - shift(m, 0, -h * 0.05), 0, 1), h * 0.04)
    over(base, lm, RED_HI, 0.55)
    # specular highlight, upper left
    hx, hy, hr = cx - r * 0.40, cy - h * 0.55, r * 0.30
    spec = blur_mask(((np.abs(x - hx) < hr) & (np.abs(y - hy) < hr * 0.60)).astype(np.float64),
                     hr * 0.30)
    over(base, spec, WHITE, 0.9)
    # tiny secondary glint
    g = blur_mask(((np.abs(x - (cx + r * 0.32)) < hr * 0.20) &
                   (np.abs(y - (cy - h * 0.28)) < hr * 0.15)).astype(np.float64), hr * 0.2)
    over(base, g, WHITE, 0.45)


def grooved_grid(base, mask_area, color_dark, color_light, n=4, inset=0.16, w=2.2):
    """Engraved grid: dark line with a light line one pixel below (cut-in look)."""
    im = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(im)
    a, b = S * inset, S * (1 - inset)
    step = (b - a) / n
    lw = int(w * SS)
    for i in range(1, n):
        x = a + step * i
        d.line([(x, a), (x, b)], fill=255, width=lw)
        y = a + step * i
        d.line([(a, y), (b, y)], fill=255, width=lw)
    d.rectangle([a, a, b, b], outline=255, width=lw)
    m = np.asarray(im, np.float64) / 255.0 * mask_area
    off = blur_mask(shift(m, 0, lw + 1), 1.0)
    over(base, blur_mask(m, 0.6), color_dark, 0.75)
    over(base, np.clip(off - m, 0, 1), color_light, 0.5)


def tile(base, top, bottom, radius=0.22, inset=0.035, glow=True):
    """Rounded gradient tile with inner bevel, top sheen and soft outer glow."""
    m = rounded_mask(radius, inset)
    if glow:
        gm = blur_mask(shift(m, 0, S * 0.012), S * 0.03)
        over(base, gm, (0, 0, 0), 0.55)
    g = vgrad(top, bottom)
    base[..., :3] = base[..., :3] * (1 - m[..., None]) + g[..., :3] * m[..., None]
    base[..., 3:4] = np.maximum(base[..., 3:4], m[..., None] * 255)
    # top sheen: tight highlight near the top edge only
    sheen = blur_mask(m * radial_alpha(S * 0.5, S * 0.04, S * 0.50, 12), S * 0.03)
    over(base, sheen * m, WHITE, 0.30)
    # inner bevel: light top edge, dark bottom edge
    over(base, blur_mask(np.clip(m - shift(m, 0, 2 * SS), 0, 1), 1.2), WHITE, 0.35)
    over(base, blur_mask(np.clip(m - shift(m, 0, -2 * SS), 0, 1), 1.2), (0, 0, 0), 0.4)
    return m


def b_mask(size_frac=0.62, cx=0.5, cy=0.53):
    f = ImageFont.truetype(FONT, 100)
    l, t, r, b = ImageDraw.Draw(Image.new("RGB", (8, 8))).textbbox((0, 0), "B", font=f)
    size = int(round(S * size_frac * 100 / (b - t)))
    f = ImageFont.truetype(FONT, size)
    im = Image.new("L", (S, S), 0)
    ImageDraw.Draw(im).text((S * cx, S * cy), "B", font=f, fill=255, anchor="mm")
    return np.asarray(im, np.float64) / 255.0


def chrome_b(base, cx=0.5, cy=0.53, size=0.62):
    m = b_mask(size, cx, cy)
    gm = blur_mask(m, S * 0.02)
    over(base, gm, (255, 255, 255), 0.06)  # halo
    chrome_fill(base, m, (0xFF, 0xFF, 0xFF), (0xB6, 0xBC, 0xC2), (0x3E, 0x44, 0x4A))
    bevel(base, m, depth=3 * SS, light=230, dark=210, blur=1.5)
    return m


def save(img, name):
    os.makedirs(OUT, exist_ok=True)
    img = img.resize((SIZE, SIZE), Image.LANCZOS)
    img.save(os.path.join(OUT, name))
    for s in (64, 48, 32, 24, 16):
        img.resize((s, s), Image.LANCZOS).save(
            os.path.join(OUT, name.replace(".png", f"-{s}.png")))


def new_canvas():
    return np.zeros((S, S, 4), np.float64)


def extruded(base, mask, glow, side_top, side_bot, face_top, face_mid, face_bot,
             dx=0.0, dy=0.04, depth=10, spec=0.55, spec_band=0.16, rim=2.0):
    """Glossy 3D shape: glow, extruded side wall, gradient face, specular band, rim."""
    dx, dy = dx * S, dy * S
    # glow behind
    over(base, blur_mask(mask, S * 0.055), glow, 0.40)
    # side wall: union of shifted masks below the face
    sm = mask.copy()
    for k in range(1, depth + 1):
        sm = np.clip(sm + shift(mask, dx * k / depth, dy * k / depth), 0, 1)
    t = np.linspace(0, 1, S)[:, None, None]
    side = np.array(side_top, np.float64) * (1 - t) + np.array(side_bot, np.float64) * t
    side = np.repeat(side, S, axis=1)
    base[..., :3] = base[..., :3] * (1 - sm[..., None]) + side[..., :3] * sm[..., None]
    base[..., 3:4] = np.maximum(base[..., 3:4], sm[..., None] * 255)
    # face gradient
    chrome_fill(base, mask, face_top, face_mid, face_bot)
    # specular sweep across the upper part
    y, x = np.mgrid[0:S, 0:S].astype(np.float64)
    u = (x * 0.55 + y * 0.83) / (S * 1.2)
    band = np.exp(-((u - 0.24) ** 2) / (2 * spec_band ** 2)) * spec
    over(base, band * mask, WHITE, 1.0)
    # rim light
    bevel(base, mask, depth=rim * SS, light=200, dark=170, blur=1.2)
    return mask


def glossy_drop3(base, cx, cy, h, glow=True, shadow=True):
    """Extruded candy drop with glow and contact shadow."""
    m = drop_mask(cx, cy, h)
    if shadow:
        over(base, blur_mask(shift(m, 0, h * 0.06), h * 0.05), (0, 0, 0), 0.40)
    if not glow:
        over(base, np.zeros_like(m), (0, 0, 0), 0.0)
    return extruded(base, m, (0xFF, 0x24, 0x38) if glow else (0, 0, 0),
                    (0x8A, 0x0D, 0x1C), (0x5C, 0x08, 0x12),
                    (0xFF, 0x5A, 0x66), (0xDC, 0x1F, 0x3A), (0x8A, 0x0D, 0x1C),
                    dy=0.05, depth=12, spec=0.55, spec_band=0.11)


def paper_sheet(base):
    """3D paper page with folded corner and engraved green grid."""
    inset = 0.20
    fold = 0.16
    poly = [(S * inset, S * (1 - inset)), (S * inset, S * inset),
            (S * (1 - inset - fold), S * inset), (S * (1 - inset), S * (inset + fold)),
            (S * (1 - inset), S * (1 - inset))]
    im = Image.new("L", (S, S), 0)
    ImageDraw.Draw(im).polygon(poly, fill=255)
    m = np.asarray(im, np.float64) / 255.0
    # side/extrusion
    sm = np.clip(m + shift(m, 0, 3 * SS), 0, 1)
    over(base, sm, (0x9B, 0x97, 0x91))
    # face gradient
    chrome_fill(base, m, (0xFF, 0xFF, 0xFF), (0xF4, 0xF2, 0xEF), (0xD8, 0xD4, 0xCE))
    # folded flap
    flap = [(S * (1 - inset - fold), S * inset), (S * (1 - inset), S * (inset + fold)),
            (S * (1 - inset - fold), S * (inset + fold))]
    fi = Image.new("L", (S, S), 0)
    ImageDraw.Draw(fi).polygon(flap, fill=255)
    fm = np.asarray(fi, np.float64) / 255.0
    chrome_fill(base, fm, (0xD8, 0xD4, 0xCE), (0xB5, 0xB0, 0xA9), (0x8F, 0x8A, 0x83))
    bevel(base, fm, depth=1.5 * SS, light=160, dark=140, blur=1.0)
    # engraved grid on the paper
    a, b = S * 0.26, S * 0.74
    n = 4
    step = (b - a) / n
    gi = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(gi)
    lw = int(2.0 * SS)
    for i in range(1, n):
        x = a + step * i
        d.line([(x, a), (x, b)], fill=255, width=lw)
    for i in range(0, n + 1):
        y = a + step * i
        d.line([(S * 0.26, y), (S * 0.94, y)], fill=255, width=lw)
    gm = np.asarray(gi, np.float64) / 255.0 * m
    over(base, blur_mask(gm, 0.6), (0x2E, 0x8F, 0x5B), 0.55)
    over(base, np.clip(blur_mask(shift(gm, 0, lw + 1), 0.8) - gm, 0, 1), WHITE, 0.5)
    bevel(base, m, depth=1.5 * SS, light=140, dark=120, blur=1.0)
    return m


def green_card(base, cx, cy, w, h):
    """Glossy green 3D card with a white grid glyph — the Calc identity."""
    r = w * 0.16
    im = Image.new("L", (S, S), 0)
    ImageDraw.Draw(im).rounded_rectangle(
        [cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], radius=r, fill=255)
    m = np.asarray(im, np.float64) / 255.0
    sm = np.clip(m + shift(m, 0, 3 * SS), 0, 1)
    over(base, sm, (0x0A, 0x5A, 0x2E))
    chrome_fill(base, m, (0x2B, 0xB8, 0x6E), (0x10, 0x7C, 0x41), (0x0A, 0x5A, 0x2E))
    # white grid glyph
    gx, gy = cx - w * 0.30, cy - h * 0.30
    gw, gh = w * 0.60, h * 0.60
    gi = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(gi)
    lw = max(2, int(w * 0.045))
    for i in range(3):
        x = gx + gw * i / 2
        d.line([(x, gy), (x, gy + gh)], fill=255, width=lw)
        y = gy + gh * i / 2
        d.line([(gx, y), (gx + gw, y)], fill=255, width=lw)
    d.rectangle([gx, gy, gx + gw, gy + gh], outline=255, width=lw)
    gm = np.asarray(gi, np.float64) / 255.0 * m
    over(base, gm, WHITE, 0.92)
    bevel(base, m, depth=1.5 * SS, light=170, dark=150, blur=1.0)
    return m


# ---------------------------------------------------------------- candidates

def c1_b3d():
    """Dark tile, glossy extruded red B — the Blood-Office look."""
    base = new_canvas()
    tile(base, INK_HI, INK_LO)
    extruded(base, b_mask(0.66, 0.5, 0.52), (0xFF, 0x24, 0x38),
             (0x8A, 0x0D, 0x1C), (0x5C, 0x08, 0x12),
             (0xFF, 0x4A, 0x5A), (0xD6, 0x1B, 0x33), (0x8A, 0x0D, 0x1C),
             dy=0.045, depth=14, spec=0.40, spec_band=0.10)
    return arr(base)


def c2_drop3d():
    """Dark tile, engraved chrome grid, glossy extruded drop."""
    base = new_canvas()
    m = tile(base, INK_HI, INK_LO)
    grooved_grid(base, m, (0x00, 0x00, 0x00), (0x70, 0x70, 0x70), n=4, inset=0.17)
    glossy_drop3(base, S * 0.5, S * 0.56, S * 0.50)
    return arr(base)


def c3_sheet3d():
    """Dark tile, 3D paper page with green grid and a glossy drop on it."""
    base = new_canvas()
    tile(base, INK_HI, INK_LO)
    paper_sheet(base)
    glossy_drop3(base, S * 0.56, S * 0.60, S * 0.42, glow=False)
    return arr(base)


def c4_grid_b3d():
    """Dark tile, glossy red B with a white grid engraved on its face."""
    base = new_canvas()
    tile(base, INK_HI, INK_LO)
    m = extruded(base, b_mask(0.66, 0.5, 0.52), (0xFF, 0x24, 0x38),
                (0x8A, 0x0D, 0x1C), (0x5C, 0x08, 0x12),
                (0xFF, 0x4A, 0x5A), (0xD6, 0x1B, 0x33), (0x8A, 0x0D, 0x1C),
                dy=0.045, depth=14, spec=0.40, spec_band=0.10)
    # white grid grooves engraved on the B face only
    grooved_grid(base, m, (0x5C, 0x08, 0x12), (0xFF, 0x8A, 0x96), n=4, inset=0.22, w=1.6)
    return arr(base)


def c5_calc_card():
    """Dark tile, glossy red B behind, green Calc card with white grid in front."""
    base = new_canvas()
    tile(base, INK_HI, INK_LO)
    extruded(base, b_mask(0.62, 0.52, 0.50), (0xFF, 0x24, 0x38),
             (0x8A, 0x0D, 0x1C), (0x5C, 0x08, 0x12),
             (0xFF, 0x4A, 0x5A), (0xD6, 0x1B, 0x33), (0x8A, 0x0D, 0x1C),
             dy=0.045, depth=12, spec=0.40, spec_band=0.10)
    green_card(base, S * 0.42, S * 0.56, S * 0.40, S * 0.40)
    return arr(base)


CANDIDATES = [
    ("1-b3d.png", c1_b3d, "Dark tile, glossy extruded red B"),
    ("2-drop3d.png", c2_drop3d, "Dark tile, chrome grid, glossy 3D drop"),
    ("3-sheet3d.png", c3_sheet3d, "3D paper page, green grid, glossy drop"),
    ("4-grid-b3d.png", c4_grid_b3d, "Glossy red B with grid engraved on face"),
    ("5-calc-card.png", c5_calc_card, "Red B + green Calc card with grid"),
]


def sheet():
    rows = []
    for name, _, desc in CANDIDATES:
        base = name.replace(".png", "")
        cells = "".join(f'<td><img src="candidates/{base}-{s}.png" width="{s}"></td>'
                       for s in (64, 48, 32, 24, 16))
        rows.append(f"""
    <tr><td><img src="candidates/{name}" width="160"></td>
    <td>{desc}</td>
    <td style="background:#1e1e1e">{cells}</td></tr>""")
    html = f"""<!doctype html><meta charset="utf-8">
<title>Bloodsheet icon candidates</title>
<style>
 body {{ font: 14px/1.5 system-ui, sans-serif; margin: 24px; background: #fafafa; }}
 h1 {{ font-size: 20px; }} table {{ border-collapse: collapse; }}
 td {{ padding: 12px 16px; vertical-align: middle; border-bottom: 1px solid #ddd; }}
 td img {{ background: repeating-conic-gradient(#eee 0% 25%, #fff 0% 50%) 0 0 / 16px 16px; }}
 td[style] img {{ background: #1e1e1e; }}
 p.note {{ color: #666; max-width: 680px; }}
</style>
<h1>Bloodsheet window icon — pick one</h1>
<p class="note">Left: 160px. Right: on a dark taskbar at 64/48/32/24/16px.
Style follows anomalyco/bloodshot's app icon: gradient tile, bevel, specular.
Palette: green #107c41, Blood red #dc1f3a, ink #242424.</p>
<table>{''.join(rows)}</table>"""
    path = os.path.join(ROOT, "docs", "icons", "candidates.html")
    with open(path, "w") as f:
        f.write(html)
    return path


def main():
    for name, fn, _ in CANDIDATES:
        p = os.path.join(OUT, name)
        os.makedirs(OUT, exist_ok=True)
        fn().save(p)
        img = Image.open(p)
        for s in (64, 48, 32, 24, 16):
            img.resize((s, s), Image.LANCZOS).save(
                os.path.join(OUT, name.replace(".png", f"-{s}.png")))
        print("wrote", p)
    if "--sheet" in sys.argv:
        print("wrote", sheet())


if __name__ == "__main__":
    main()