#!/usr/bin/env python3
"""The Wisp Open golf card for mikeytenji — v2 candidate.

1024x1024 night-links scorecard. Changes vs the live card:
- the wisp is a clear character (glowing teardrop body, face, dotted
  flight trail, tiny club) flying to the flag, not a small glow;
- hole names and pars are large, bold and dark (were small pale grey);
- alternating column bands so each hole scans as one column;
- hole numbers in green discs, vs-par in green pills;
- the total sits in a dark-green band with cream type.

Data is identical to the live card (verified round): 2,061 bytes,
par 3,540. Output: entry.png next to this file (or $MAKEFUN_OUTPUT_DIR).
Deterministic: stars use a fixed seed.
"""

import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W = H = 1024

GOLFER = "mikeytenji"
HOLES = [  # (number, short name, par, bytes)
    (1, "sum", 170, 92),
    (2, "fizz", 234, 145),
    (3, "letters", 227, 143),
    (4, "say", 250, 162),
    (5, "roman", 406, 251),
    (6, "spiral", 238, 231),
    (7, "life", 511, 301),
    (8, "factors", 315, 183),
    (9, "maze", 596, 275),
    (10, "calc", 593, 278),
]
OUT_BYTES = sum(h[3] for h in HOLES[:5])
IN_BYTES = sum(h[3] for h in HOLES[5:])
TOTAL_BYTES = sum(h[3] for h in HOLES)
TOTAL_PAR = sum(h[2] for h in HOLES)
assert (OUT_BYTES, IN_BYTES, TOTAL_BYTES, TOTAL_PAR) == (793, 1268, 2061, 3540)
assert TOTAL_PAR - TOTAL_BYTES == 1479

CREAM = (250, 244, 226)
CREAM_DIM = (222, 235, 214)
GOLD = (240, 205, 105)
INK = (13, 46, 32)
NAME_INK = (20, 70, 48)      # hole names: dark green, not pale grey
PAR_INK = (52, 84, 66)       # par numerals: clearly readable
ACCENT = (18, 110, 62)
PILL_BG = (214, 238, 218)
BAND = (243, 236, 210)       # alternating column band
GRID = (205, 196, 164)
FLAG_RED = (222, 58, 42)
WISP = (170, 235, 255)
WISP_CORE = (245, 253, 255)

FONT_DIRS = [
    "/usr/share/fonts/truetype/liberation/LiberationSans-{}.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans{}.ttf",
]


def font(style, size):
    for pattern in FONT_DIRS:
        for name in (style, "-" + style if style else "", ""):
            path = pattern.format(name)
            if os.path.exists(path):
                return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def tracked_width(draw, text, fnt, tracking):
    return sum(draw.textlength(ch, font=fnt) for ch in text) + tracking * (len(text) - 1)


def draw_tracked(draw, cx, y, text, fnt, fill, tracking):
    x = cx - tracked_width(draw, text, fnt, tracking) / 2
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += draw.textlength(ch, font=fnt) + tracking


def centre(draw, cx, cy, text, fnt, fill):
    draw.text((cx, cy), text, font=fnt, fill=fill, anchor="mm")


def background(img):
    top, bottom = (5, 32, 24), (16, 88, 58)
    px = img.load()
    for y in range(H):
        t = y / (H - 1)
        row = tuple(round(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        for x in range(W):
            px[x, y] = row


def stars(draw):
    rng = random.Random(20261226)
    for _ in range(90):
        x = rng.uniform(16, W - 16)
        y = rng.uniform(10, 210)
        r = rng.choice([1.0, 1.0, 1.5, 2.0])
        a = rng.randint(70, 190)
        draw.ellipse([x - r, y - r, x + r, y + r], fill=(235, 248, 235, a))
    # a few four-point sparkles
    for (x, y, s) in [(92, 116, 8), (936, 112, 9)]:
        draw.line([x - s, y, x + s, y], fill=(240, 250, 240, 200), width=2)
        draw.line([x, y - s, x, y + s], fill=(240, 250, 240, 200), width=2)


def hill(draw, base_y, amp, phase, colour):
    pts = []
    for x in range(-20, W + 21, 8):
        y = base_y + amp * math.sin(x / 210.0 + phase) + amp * 0.45 * math.sin(x / 97.0 + phase * 2)
        pts.append((x, y))
    draw.polygon(pts + [(W + 20, H + 20), (-20, H + 20)], fill=colour)


def wisp_body(img, cx, cy, scale=1.0):
    """A friendly wisp: layered glow, teardrop body, face, tiny club."""
    # outer glow
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    r = 86 * scale
    gd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=WISP + (200,))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(26)))

    d = ImageDraw.Draw(img, "RGBA")
    # teardrop body: round base, soft flame tip leaning back (flight)
    bw, bh = 54 * scale, 66 * scale
    body = []
    for i in range(73):
        t = i / 72.0 * 2 * math.pi
        # pinch the top into a tip, widen the base
        pinch = 1.0 - 0.42 * max(0.0, -math.sin(t)) ** 1.5
        x = cx + bw * math.cos(t) * pinch - 14 * scale * max(0.0, -math.sin(t))
        y = cy + bh * math.sin(t)
        body.append((x, y))
    d.polygon(body, fill=(150, 226, 252, 255))
    # inner light
    inner = [(cx + (x - cx) * 0.72, cy + 8 * scale + (y - cy) * 0.72) for (x, y) in body]
    d.polygon(inner, fill=(205, 245, 255, 255))
    core = [(cx + (x - cx) * 0.46, cy + 14 * scale + (y - cy) * 0.46) for (x, y) in body]
    d.polygon(core, fill=WISP_CORE + (255,))

    # face: two dark eyes with highlights, small smile, soft cheeks
    eye_y = cy + 2 * scale
    for ex in (cx - 19 * scale, cx + 17 * scale):
        d.ellipse([ex - 6 * scale, eye_y - 8 * scale, ex + 6 * scale, eye_y + 8 * scale],
                  fill=(10, 44, 54, 255))
        d.ellipse([ex - 2 * scale, eye_y - 6 * scale, ex + 2.5 * scale, eye_y - 1.5 * scale],
                  fill=(255, 255, 255, 255))
    d.arc([cx - 11 * scale, cy + 8 * scale, cx + 11 * scale, cy + 26 * scale],
          start=15, end=165, fill=(10, 44, 54, 255), width=max(2, int(3.4 * scale)))
    for chx in (cx - 32 * scale, cx + 30 * scale):
        d.ellipse([chx - 8 * scale, cy + 12 * scale, chx + 8 * scale, cy + 20 * scale],
                  fill=(255, 170, 170, 110))

    # tiny golf club held low-right, head near the green
    hx, hy = cx + 44 * scale, cy + 34 * scale
    tx, ty = cx + 78 * scale, cy + 92 * scale
    d.line([hx, hy, tx, ty], fill=(240, 240, 235, 255), width=max(3, int(5 * scale)))
    d.rounded_rectangle([tx - 4 * scale, ty - 6 * scale, tx + 20 * scale, ty + 8 * scale],
                        radius=6 * scale, fill=(52, 58, 62, 255))


def scenery(img):
    """Fairway hills, green, flag, dotted flight trail and the wisp."""
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    stars(d)
    hill(d, 862, 18, 0.6, (18, 96, 62, 255))
    hill(d, 908, 16, 2.4, (24, 120, 76, 255))
    hill(d, 956, 13, 4.1, (30, 144, 88, 255))

    gx, gy = 922, 958
    d.ellipse([gx - 128, gy - 38, gx + 128, gy + 38], fill=(48, 172, 104, 255))
    d.ellipse([gx - 128, gy - 38, gx + 128, gy + 38], outline=(130, 226, 168, 150), width=2)
    d.ellipse([gx - 10, gy - 4.5, gx + 10, gy + 4.5], fill=(8, 40, 26, 255))
    d.line([gx, gy, gx, gy - 96], fill=(248, 248, 242, 255), width=6)
    d.polygon([(gx, gy - 96), (gx + 62, gy - 82), (gx, gy - 66)], fill=FLAG_RED + (255,))

    # dotted flight trail sweeping in from the left to the wisp
    wx, wy = 762, 920
    p0, p1, p2 = (40, 978), (320, 862), (wx - 64, wy + 16)
    for i in range(26):
        t = i / 25.0
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
        r = 2.0 + 4.6 * t
        a = int(70 + 170 * t)
        d.ellipse([x - r, y - r, x + r, y + r], fill=WISP + (a,))
    img.alpha_composite(overlay)
    pass  # wisp drawn after card


def score_block(draw, x0, x1, y, label, holes, subtotal):
    """One five-hole block, header to vs-par pills. Returns bottom y."""
    label_w = 104
    col_w = (x1 - x0 - label_w) / 5.0
    centres = [x0 + label_w + col_w * (i + 0.5) for i in range(5)]
    block_h = 252

    for i, cx in enumerate(centres):
        if i % 2 == 0:
            draw.rounded_rectangle(
                [cx - col_w / 2 + 3, y + 44, cx + col_w / 2 - 3, y + block_h - 4],
                radius=14, fill=BAND)

    f_head = font("Bold", 32)
    f_num = font("Bold", 26)
    f_name = font("Bold", 29)
    f_par = font("Bold", 31)
    f_bytes = font("Bold", 56)
    f_diff = font("Bold", 29)
    f_rowlab = font("Bold", 21)

    draw.text((x0, y + 17), label, font=f_head, fill=INK, anchor="lm")
    txt = f"{subtotal:,}"
    tw = draw.textlength(txt, font=f_head)
    draw.rounded_rectangle([x1 - tw - 36, y, x1, y + 36], radius=18, fill=INK)
    draw.text((x1 - tw / 2 - 18, y + 18), txt, font=f_head, fill=CREAM, anchor="mm")
    draw.line([x0, y + 44, x1, y + 44], fill=GRID, width=2)

    draw.text((x0, y + 72), "HOLE", font=f_rowlab, fill=PAR_INK, anchor="lm")
    for cx, (num, _name, _par, _b) in zip(centres, holes):
        draw.ellipse([cx - 18, y + 54, cx + 18, y + 90], fill=ACCENT)
        centre(draw, cx, y + 72, str(num), f_num, CREAM)
    for cx, (_num, name, _par, _b) in zip(centres, holes):
        centre(draw, cx, y + 108, name, f_name, NAME_INK)

    draw.text((x0, y + 140), "PAR", font=f_rowlab, fill=PAR_INK, anchor="lm")
    for cx, (_n, _name, par, _b) in zip(centres, holes):
        centre(draw, cx, y + 140, str(par), f_par, PAR_INK)

    draw.text((x0, y + 186), "BYTES", font=f_rowlab, fill=INK, anchor="lm")
    for cx, (_n, _name, _par, b) in zip(centres, holes):
        centre(draw, cx, y + 186, str(b), f_bytes, INK)

    draw.text((x0, y + 230), "VS PAR", font=f_rowlab, fill=ACCENT, anchor="lm")
    for cx, (_n, _name, par, b) in zip(centres, holes):
        txt = f"-{par - b}"
        tw = draw.textlength(txt, font=f_diff)
        draw.rounded_rectangle([cx - tw / 2 - 14, y + 212, cx + tw / 2 + 14, y + 248],
                               radius=18, fill=PILL_BG)
        centre(draw, cx, y + 230, txt, f_diff, ACCENT)
    return y + block_h


def card(img):
    draw = ImageDraw.Draw(img)
    x0, x1, y0, y1 = 48, 976, 202, 842
    draw.rounded_rectangle([x0 + 7, y0 + 11, x1 + 7, y1 + 11], radius=30, fill=(4, 26, 18))
    draw.rounded_rectangle([x0, y0, x1, y1], radius=30, fill=CREAM)
    draw.rounded_rectangle([x0, y0, x1, y1], radius=30, outline=GOLD, width=3)

    ix0, ix1 = x0 + 38, x1 - 38
    y = y0 + 18
    y = score_block(draw, ix0, ix1, y, "OUT", HOLES[:5], OUT_BYTES)
    y += 10
    draw.line([ix0, y, ix1, y], fill=GRID, width=2)
    y += 12
    y = score_block(draw, ix0, ix1, y, "IN", HOLES[5:], IN_BYTES)

    y += 14
    draw.rounded_rectangle([ix0, y, ix1, y + 60], radius=16, fill=INK)
    centre(draw, W / 2, y + 30,
           "TOTAL 2,061 BYTES  ·  PAR 3,540  ·  -1,479", font("Bold", 39), CREAM)


def header(img):
    draw = ImageDraw.Draw(img)
    draw_tracked(draw, W / 2, 30, "THE WISP OPEN · RUNBYNOBODY.COM/GOLF",
                 font("Bold", 25), GOLD, tracking=5)
    draw_tracked(draw, W / 2, 58, GOLFER.upper(), font("Bold", 88), CREAM, tracking=6)
    centre(draw, W / 2, 174, "10 of 10 holes solved — 2,061 bytes, 1,479 under par",
           font("Bold", 33), CREAM_DIM)


def footer(img):
    draw = ImageDraw.Draw(img)
    draw_tracked(draw, 362, 984, "ONE CARD · TEN HOLES · EVERY BYTE A STROKE",
                 font("Bold", 19), (224, 242, 226), tracking=2)


def main():
    img = Image.new("RGBA", (W, H), (5, 32, 24, 255))
    background(img)
    scenery(img)   # hills/trail/wisp behind + below the card
    card(img)
    # redraw the wisp over the card's lower edge so it reads as the golfer
    wisp_body(img, 762, 920, scale=1.0)
    header(img)
    footer(img)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.path.dirname(os.path.abspath(__file__))
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    img.convert("RGB").save(path, "PNG", optimize=True)
    print(path)


if __name__ == "__main__":
    main()
