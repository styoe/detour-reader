#!/usr/bin/env python3
"""Generate the Detour Reader icon set.

Renders the Font Awesome "reply" glyph (free solid), rotated 90 degrees so it
points UP, in white on a green rounded square. Draws at 4x and downsamples for
crisp edges at every size.

No SVG library is available, so we parse the glyph path ourselves, flatten its
cubic beziers to a polygon, rotate, scale, and fill with PIL.
"""
import re
import math
from PIL import Image, ImageDraw

S = 1024                       # supersample canvas
GREEN = (22, 163, 74, 255)     # #16A34A  (tailwind green-600)
WHITE = (255, 255, 255, 255)
SIZES = [16, 32, 48, 128]

# Font Awesome 6 free-solid "reply" glyph. viewBox 0 0 512 512. Points left.
FA_REPLY = ("M8.309 189.836L184.313 37.851C199.719 24.546 224 35.347 224 "
            "56.015v80.053c160.629 1.839 288 34.032 288 186.258 0 61.441"
            "-39.581 122.309-83.333 154.132-13.653 9.931-33.111-2.533-28.077"
            "-18.631 45.344-145.012-21.507-183.526-176.59-185.864V360c0 20.7"
            "-24.3 31.453-39.687 18.164l-176.004-152c-11.071-9.562-11.086"
            "-26.753 0-36.328z")

NUM = re.compile(r"[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?")
TOKEN = re.compile(r"([MmLlHhVvCcSsQqTtAaZz])|" + NUM.pattern)


def tokenize(d):
    out = []
    for m in TOKEN.finditer(d):
        out.append(m.group(0))
    return out


def cubic(p0, p1, p2, p3, n=28):
    pts = []
    for i in range(1, n + 1):
        t = i / n
        mt = 1 - t
        x = (mt**3 * p0[0] + 3 * mt**2 * t * p1[0]
             + 3 * mt * t**2 * p2[0] + t**3 * p3[0])
        y = (mt**3 * p0[1] + 3 * mt**2 * t * p1[1]
             + 3 * mt * t**2 * p2[1] + t**3 * p3[1])
        pts.append((x, y))
    return pts


def flatten(d):
    """Return a list of (x, y) points approximating the filled outline."""
    toks = tokenize(d)
    i = 0
    pts = []
    cur = (0.0, 0.0)
    start = (0.0, 0.0)
    cmd = None
    prev_ctrl = None

    def num():
        nonlocal i
        v = float(toks[i]); i += 1
        return v

    while i < len(toks):
        t = toks[i]
        if re.match(r"[A-Za-z]", t):
            cmd = t
            i += 1
        rel = cmd.islower()
        c = cmd.upper()

        if c == "M":
            x, y = num(), num()
            cur = (cur[0] + x, cur[1] + y) if rel else (x, y)
            start = cur
            pts.append(cur)
            cmd = "l" if rel else "L"   # subsequent pairs are lineto
            prev_ctrl = None
        elif c == "L":
            x, y = num(), num()
            cur = (cur[0] + x, cur[1] + y) if rel else (x, y)
            pts.append(cur); prev_ctrl = None
        elif c == "H":
            x = num()
            cur = (cur[0] + x, cur[1]) if rel else (x, cur[1])
            pts.append(cur); prev_ctrl = None
        elif c == "V":
            y = num()
            cur = (cur[0], cur[1] + y) if rel else (cur[0], y)
            pts.append(cur); prev_ctrl = None
        elif c == "C":
            x1, y1, x2, y2, x, y = (num() for _ in range(6))
            if rel:
                p1 = (cur[0] + x1, cur[1] + y1)
                p2 = (cur[0] + x2, cur[1] + y2)
                p3 = (cur[0] + x, cur[1] + y)
            else:
                p1, p2, p3 = (x1, y1), (x2, y2), (x, y)
            pts.extend(cubic(cur, p1, p2, p3))
            prev_ctrl = p2; cur = p3
        elif c == "S":
            x2, y2, x, y = (num() for _ in range(4))
            if rel:
                p2 = (cur[0] + x2, cur[1] + y2)
                p3 = (cur[0] + x, cur[1] + y)
            else:
                p2, p3 = (x2, y2), (x, y)
            p1 = (2 * cur[0] - prev_ctrl[0], 2 * cur[1] - prev_ctrl[1]) \
                if prev_ctrl else cur
            pts.extend(cubic(cur, p1, p2, p3))
            prev_ctrl = p2; cur = p3
        elif c == "Z":
            pts.append(start); prev_ctrl = None
        else:
            raise ValueError(f"Unhandled path command: {cmd}")
    return pts


def rotate90_cw(pts, cx=256, cy=256):
    # SVG rotate(90 cx cy): x' = cx - (y-cy), y' = cy + (x-cx)
    return [(cx - (y - cy), cy + (x - cx)) for (x, y) in pts]


def fit(pts, target, margin_frac=0.30):
    """Scale/center points (in 512 space) into a target-sized box."""
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    minx, maxx, miny, maxy = min(xs), max(xs), min(ys), max(ys)
    w, h = maxx - minx, maxy - miny
    avail = target * (1 - 2 * margin_frac)
    scale = avail / max(w, h)
    ox = (target - w * scale) / 2 - minx * scale
    oy = (target - h * scale) / 2 - miny * scale
    return [(x * scale + ox, y * scale + oy) for (x, y) in pts]


def build():
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    m = int(S * 0.06)
    d.rounded_rectangle([m, m, S - m, S - m], radius=int(S * 0.22), fill=GREEN)

    glyph = fit(rotate90_cw(flatten(FA_REPLY)), S, margin_frac=0.27)
    d.polygon(glyph, fill=WHITE)
    return img


def main():
    master = build()
    for sz in SIZES:
        master.resize((sz, sz), Image.LANCZOS).save(f"icon{sz}.png")
        print(f"wrote icon{sz}.png")


if __name__ == "__main__":
    main()
