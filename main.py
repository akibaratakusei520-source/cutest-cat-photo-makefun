#!/usr/bin/env python3
"""Cutest Cat Photo Contest entry.

Draws an adorable kitten portrait with a tiny hand-rolled vector
rasterizer, renders it at 2048x2048, box-downsamples to 1024x1024,
and writes a PNG with zlib+struct.

Pure Python 3 standard library only. Fully deterministic: two runs
produce byte-identical output.
"""

import math
import os
import struct
import zlib

S = 2048          # render size (supersampled)
OUT = 1024        # output size

# ---------------------------------------------------------------- colours
CREAM = (255, 236, 205)
CREAM_DARK = (250, 222, 180)
GINGER = (238, 164, 96)
GINGER_DARK = (224, 140, 70)
PINK = (255, 150, 170)
PINK_DEEP = (255, 110, 150)
PINK_SOFT = (255, 190, 200)
BROWN = (96, 62, 40)
DARK = (52, 32, 22)
AMBER = (198, 122, 42)
AMBER_DARK = (150, 86, 26)
WHITE = (255, 255, 255)
GOLD = (255, 205, 90)
BG_TOP = (255, 208, 178)
BG_BOT = (255, 243, 222)

# ---------------------------------------------------------------- canvas
# canvas[y] is a bytearray of 3*S bytes (RGB).
canvas = [bytearray(S * 3) for _ in range(S)]


def _span(y, x0, x1, rgb):
    """Fill row y, columns [x0, x1), with a solid colour."""
    if y < 0 or y >= S:
        return
    x0 = max(0, x0)
    x1 = min(S, x1)
    if x1 <= x0:
        return
    row = canvas[y]
    row[x0 * 3:x1 * 3] = bytes(rgb) * (x1 - x0)


def _blend_span(y, x0, x1, rgb, alpha):
    """Fill row y, columns [x0, x1), blending over what is there."""
    if y < 0 or y >= S:
        return
    x0 = max(0, x0)
    x1 = min(S, x1)
    if x1 <= x0:
        return
    row = canvas[y]
    ia = 1.0 - alpha
    r, g, b = rgb
    for x in range(x0, x1):
        i = x * 3
        row[i] = int(r * alpha + row[i] * ia + 0.5)
        row[i + 1] = int(g * alpha + row[i + 1] * ia + 0.5)
        row[i + 2] = int(b * alpha + row[i + 2] * ia + 0.5)


def ellipse(cx, cy, rx, ry, rgb, alpha=1.0):
    """Filled ellipse."""
    for y in range(int(cy - ry), int(cy + ry) + 1):
        dy = (y - cy) / ry
        if abs(dy) >= 1.0:
            continue
        dx = rx * math.sqrt(1.0 - dy * dy)
        if alpha >= 1.0:
            _span(y, int(cx - dx), int(cx + dx) + 1, rgb)
        else:
            _blend_span(y, int(cx - dx), int(cx + dx) + 1, rgb, alpha)


def circle(cx, cy, r, rgb, alpha=1.0):
    ellipse(cx, cy, r, r, rgb, alpha)


def triangle(p0, p1, p2, rgb):
    """Filled triangle via scanlines."""
    pts = sorted([p0, p1, p2], key=lambda p: p[1])
    (x0, y0), (x1, y1), (x2, y2) = pts
    if y2 == y0:
        return
    for y in range(int(y0), int(y2) + 1):
        if y < y1:
            if y1 == y0:
                continue
            xa = x0 + (x1 - x0) * (y - y0) / (y1 - y0)
        else:
            if y2 == y1:
                continue
            xa = x1 + (x2 - x1) * (y - y1) / (y2 - y1)
        xb = x0 + (x2 - x0) * (y - y0) / (y2 - y0)
        if xa > xb:
            xa, xb = xb, xa
        _span(y, int(xa), int(xb) + 1, rgb)


def disc_stamp(cx, cy, r, rgb):
    """Small filled disc (used for lines / arcs)."""
    ellipse(cx, cy, r, r, rgb)


def line(x0, y0, x1, y1, width, rgb):
    """Thick line drawn as a chain of small discs."""
    dx = x1 - x0
    dy = y1 - y0
    dist = math.hypot(dx, dy)
    steps = max(1, int(dist / (width * 0.4)))
    r = width / 2.0
    for i in range(steps + 1):
        t = i / steps
        disc_stamp(x0 + dx * t, y0 + dy * t, r, rgb)


def arc(cx, cy, r, a0, a1, width, rgb):
    """Arc (angles in radians) drawn as a chain of small discs."""
    steps = max(8, int(abs(a1 - a0) * r / (width * 0.5)))
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        disc_stamp(cx + r * math.cos(a), cy + r * math.sin(a),
                   width / 2.0, rgb)


def heart(cx, cy, size, rgb, alpha=1.0):
    """Small heart: two lobes plus a downward triangle."""
    circle(cx - size * 0.38, cy - size * 0.18, size * 0.42, rgb, alpha)
    circle(cx + size * 0.38, cy - size * 0.18, size * 0.42, rgb, alpha)
    triangle((cx - size * 0.78, cy - size * 0.05),
             (cx + size * 0.78, cy - size * 0.05),
             (cx, cy + size * 0.95), rgb)


def bow(cx, cy, size, rgb, dark):
    """Little bow: two triangles and a centre knot."""
    triangle((cx, cy), (cx - size, cy - size * 0.62),
             (cx - size, cy + size * 0.62), rgb)
    triangle((cx, cy), (cx + size, cy - size * 0.62),
             (cx + size, cy + size * 0.62), rgb)
    circle(cx, cy, size * 0.30, dark)


# ---------------------------------------------------------------- scene
def draw_background():
    # vertical peach -> cream gradient
    for y in range(S):
        t = y / (S - 1)
        r = int(BG_TOP[0] + (BG_BOT[0] - BG_TOP[0]) * t + 0.5)
        g = int(BG_TOP[1] + (BG_BOT[1] - BG_TOP[1]) * t + 0.5)
        b = int(BG_TOP[2] + (BG_BOT[2] - BG_TOP[2]) * t + 0.5)
        canvas[y][:] = bytes((r, g, b)) * S
    # soft bokeh dots
    bokeh = [
        (300, 320, 130, (255, 190, 200), 0.30),
        (1760, 300, 110, (255, 220, 160), 0.30),
        (180, 1500, 150, (255, 200, 190), 0.26),
        (1900, 1560, 130, (255, 205, 175), 0.26),
        (420, 1900, 100, (255, 215, 205), 0.24),
        (1650, 1920, 120, (255, 225, 190), 0.24),
        (1024, 180, 90, (255, 255, 255), 0.22),
        (90, 700, 80, (255, 235, 220), 0.22),
        (1960, 800, 90, (255, 225, 200), 0.22),
    ]
    for cx, cy, r, rgb, a in bokeh:
        circle(cx, cy, r, rgb, a)
    # tiny hearts floating around the edges
    heart(220, 480, 46, PINK_SOFT, 0.55)
    heart(1830, 560, 40, PINK_SOFT, 0.55)
    heart(330, 1180, 36, PINK_SOFT, 0.45)
    heart(1740, 1250, 42, PINK_SOFT, 0.45)
    heart(1560, 190, 34, PINK_SOFT, 0.50)
    heart(470, 240, 34, PINK_SOFT, 0.50)


def draw_cat():
    cx, cy, fr = 1024, 1180, 620

    # --- ears (behind the face): bigger, so the pink inner ear shows ---
    # left ear
    triangle((560, 470), (420, 1010), (930, 900), GINGER)
    triangle((610, 600), (520, 950), (860, 860), PINK)
    # right ear
    triangle((1488, 470), (1628, 1010), (1118, 900), GINGER)
    triangle((1438, 600), (1528, 950), (1188, 860), PINK)

    # --- face: ginger outline, then cream, then cheek fluff ---
    circle(cx, cy, fr + 22, GINGER_DARK)
    circle(cx, cy, fr, CREAM)
    circle(790, 1520, 250, CREAM)
    circle(1258, 1520, 250, CREAM)
    # soft forehead shading
    ellipse(cx, 780, 420, 150, CREAM_DARK, 0.35)

    # --- tabby stripes on the forehead (kept inside the face circle) ---
    for sx, sw, sh in ((-190, 52, 130), (0, 60, 160), (190, 52, 130)):
        ellipse(cx + sx, 770, sw, sh, GINGER, 0.85)
    # cheek stripes
    ellipse(560, 1330, 60, 26, GINGER, 0.55)
    ellipse(1488, 1330, 60, 26, GINGER, 0.55)

    # --- eyes: huge, glossy, looking at the viewer ---
    for ex in (790, 1258):
        # eye white / glow
        circle(ex, 1120, 178, WHITE)
        # iris
        circle(ex, 1120, 150, AMBER)
        circle(ex, 1120, 122, AMBER_DARK)
        # pupil
        circle(ex, 1120, 78, DARK)
        # glossy highlights
        circle(ex - 52, 1062, 52, WHITE)
        circle(ex + 58, 1180, 26, WHITE)
        # upper lash line
        arc(ex, 1120, 178, math.pi * 1.08, math.pi * 1.92, 14, BROWN)

    # --- blush cheeks ---
    ellipse(660, 1430, 118, 72, PINK, 0.45)
    ellipse(1388, 1430, 118, 72, PINK, 0.45)

    # --- tiny pink nose ---
    triangle((958, 1330), (1090, 1330), (1024, 1428), PINK_DEEP)
    # little shine on the nose
    ellipse(1000, 1352, 18, 10, (255, 210, 220), 0.9)

    # --- mouth: a tiny cat "w" smile ---
    arc(972, 1452, 58, math.pi * 0.15, math.pi * 0.95, 12, BROWN)
    arc(1076, 1452, 58, math.pi * 0.05, math.pi * 0.85, 12, BROWN)
    # little tongue peeking out
    ellipse(1024, 1548, 46, 30, PINK, 0.95)

    # --- whiskers ---
    for (x0, y0, x1, y1) in (
            (600, 1360, 250, 1290), (600, 1420, 240, 1420),
            (600, 1480, 260, 1560),
            (1448, 1360, 1798, 1290), (1448, 1420, 1808, 1420),
            (1448, 1480, 1788, 1560)):
        line(x0, y0, x1, y1, 7, (255, 255, 255))

    # --- pink collar with a gold bell ---
    arc(cx, cy, fr - 60, math.pi * 0.28, math.pi * 0.72, 46, PINK)
    circle(cx, 1752, 62, GOLD)
    circle(cx, 1752, 62, GOLD)
    circle(cx, 1768, 14, (200, 140, 40))
    # little bow on the collar
    bow(cx - 150, 1718, 52, PINK_DEEP, (210, 70, 110))

    # --- small bow on the right ear ---
    bow(1330, 800, 58, PINK_DEEP, (210, 70, 110))


# ---------------------------------------------------------------- downsample
def downsample():
    """Box-average 2x2 blocks: 2048 -> 1024."""
    out = bytearray(OUT * OUT * 3)
    for oy in range(OUT):
        y0 = oy * 2
        for ox in range(OUT):
            x0 = ox * 6  # 2 px * 3 bytes
            i = (oy * OUT + ox) * 3
            for c in range(3):
                a = canvas[y0][x0 + c]
                b = canvas[y0][x0 + 3 + c]
                d = canvas[y0 + 1][x0 + c]
                e = canvas[y0 + 1][x0 + 3 + c]
                out[i + c] = (a + b + d + e + 2) // 4
    return out


# ---------------------------------------------------------------- PNG encode
def png_bytes(rgb, width, height):
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    raw = bytearray()
    stride = width * 3
    for y in range(height):
        raw.append(0)  # filter 0
        raw += rgb[y * stride:(y + 1) * stride]
    idat = zlib.compress(bytes(raw), 9)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", idat) + chunk(b"IEND", b""))


def main():
    draw_background()
    draw_cat()
    data = png_bytes(downsample(), OUT, OUT)
    try:
        os.makedirs("/output", exist_ok=True)
        path = "/output/entry.png"
        with open(path, "wb") as f:
            f.write(data)
    except OSError:
        path = "./entry.png"
        with open(path, "wb") as f:
            f.write(data)
    print("wrote %s (%d bytes)" % (path, len(data)))


if __name__ == "__main__":
    main()
