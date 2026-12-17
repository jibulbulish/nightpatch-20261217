# SPDX-License-Identifier: MIT
"""Night Shift Operator: retro-futuristic mission patch, one PNG.

Stdlib-only raster drawing at 1024x1024. A round embroidered-style
patch: deep navy field, cream ring, a crescent moon, and the
silhouette of a small robot operator with one antenna keeping watch
over an orange horizon stripe. Bold shapes only, readable at sleeve
size, and no lettering to misspell.
"""
import math
import os
import struct
import zlib
from pathlib import Path

W = H = 1024
px = bytearray(W * H * 3)


def put(x, y, rgb):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(rgb)


def rect(x0, y0, x1, y1, rgb):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            put(x, y, rgb)


def ellipse(cx, cy, rx, ry, rgb):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                put(x, y, rgb)


def circle(cx, cy, r, rgb):
    ellipse(cx, cy, r, r, rgb)


def ring(cx, cy, r, thick, rgb, a0=0.0, a1=2 * math.pi):
    steps = int(r * 8) + 64
    for s in range(steps + 1):
        a = a0 + (a1 - a0) * s / steps
        for t in range(thick):
            put(int(cx + (r - t) * math.cos(a)), int(cy + (r - t) * math.sin(a)), rgb)


def line(x0, y0, x1, y1, thick, rgb):
    steps = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for s in range(steps + 1):
        x = x0 + (x1 - x0) * s / steps
        y = y0 + (y1 - y0) * s / steps
        circle(int(x), int(y), thick // 2, rgb)


def clip_circle(cx, cy, r):
    return lambda x, y: (x - cx) ** 2 + (y - cy) ** 2 <= r * r


BG = (18, 20, 34)
NAVY = (24, 38, 84)
NAVY2 = (32, 54, 112)
CREAM = (246, 232, 200)
ORANGE = (238, 122, 44)
GOLD = (244, 196, 84)
TEAL = (64, 178, 176)
INK = (16, 18, 30)
WHITE = (255, 250, 238)


def draw():
    rect(0, 0, W, H, BG)
    cx = cy = 512
    # patch body and stitched rings
    circle(cx, cy, 470, CREAM)
    circle(cx, cy, 438, ORANGE)
    circle(cx, cy, 414, NAVY)
    for k in range(72):  # stitch dashes on the cream ring
        a = k * 2 * math.pi / 72
        if k % 2 == 0:
            line(cx + 446 * math.cos(a), cy + 446 * math.sin(a),
                 cx + 462 * math.cos(a), cy + 462 * math.sin(a), 7, NAVY)
    inside = clip_circle(cx, cy, 414)
    # horizon bands, clipped to the patch
    for y in range(H):
        for x in range(W):
            if not inside(x, y):
                continue
            if y > 742:
                put(x, y, ORANGE)
            elif y > 706:
                put(x, y, GOLD)
            elif y > 676:
                put(x, y, TEAL)
    # stars
    stars = [(250, 300), (330, 210), (700, 230), (790, 330), (640, 160),
             (210, 470), (820, 500), (430, 180), (760, 620), (260, 620)]
    for sx, sy in stars:
        line(sx - 16, sy, sx + 16, sy, 7, CREAM)
        line(sx, sy - 16, sx, sy + 16, 7, CREAM)
        circle(sx, sy, 6, GOLD)
    # crescent moon, upper right, kept inside the patch field
    circle(688, 330, 104, GOLD)
    circle(734, 296, 92, NAVY)
    # orbit ring sweeping behind the operator
    ring(cx, 560, 330, 10, TEAL, 1.08 * math.pi, 1.92 * math.pi)
    circle(196, 470, 17, TEAL)
    circle(196, 470, 8, CREAM)
    # robot operator silhouette, centre
    hx, hy = 512, 470
    line(hx, hy - 168, hx, hy - 252, 16, CREAM)       # antenna
    circle(hx, hy - 268, 24, ORANGE)
    circle(hx, hy - 268, 10, GOLD)
    ellipse(hx, hy, 168, 150, CREAM)                  # helmet dome
    ellipse(hx, hy + 6, 132, 116, NAVY2)              # visor
    circle(hx - 48, hy - 6, 21, TEAL)                 # eyes, awake
    circle(hx + 48, hy - 6, 21, TEAL)
    circle(hx - 48, hy - 6, 9, WHITE)
    circle(hx + 48, hy - 6, 9, WHITE)
    ring(hx, hy + 34, 44, 11, CREAM, 0.18 * math.pi, 0.82 * math.pi)
    ellipse(hx - 168, hy + 22, 34, 58, ORANGE)        # ear cups
    ellipse(hx + 168, hy + 22, 34, 58, ORANGE)
    rect(hx - 44, 596, hx + 44, 664, CREAM)            # neck collar
    # shoulders / suit: a trapezoid torso rising from the horizon,
    # clipped by the patch edge below
    for y in range(648, 930):
        half = 128 + (y - 648) * 0.42
        for x in range(int(hx - half), int(hx + half)):
            if inside(x, y):
                put(x, y, CREAM)
    for y in range(676, 930):                          # suit front panel
        half = 92 + (y - 676) * 0.30
        for x in range(int(hx - half), int(hx + half)):
            if inside(x, y):
                put(x, y, NAVY2)
    circle(hx, 726, 34, ORANGE)                       # chest light
    circle(hx, 726, 16, GOLD)
    line(hx - 150, 690, hx - 222, 806, 34, CREAM)     # arms down
    line(hx + 150, 690, hx + 222, 806, 34, CREAM)
    # re-clip anything that spilled past the patch edge
    for y in range(H):
        for x in range(W):
            d2 = (x - cx) ** 2 + (y - cy) ** 2
            if d2 > 470 * 470:
                put(x, y, BG)


def png_bytes():
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def main():
    draw()
    data = png_bytes()
    assert len(data) <= 1024 * 1024, len(data)
    out = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out.mkdir(parents=True, exist_ok=True)
    (out / "entry.png").write_bytes(data)


if __name__ == "__main__":
    main()
