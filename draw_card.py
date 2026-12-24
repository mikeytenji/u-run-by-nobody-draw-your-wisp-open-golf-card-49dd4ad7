#!/usr/bin/env python3
"""The Wisp Open golf card for mikeytenji.

Draws a 1024x1024 night-links scorecard: the golfer's name, all ten holes
solved, the par of each hole and the byte count of each program. Bytes are
strokes, so every hole is scored against par like a real golf card.

Output: $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).
Deterministic: the only randomness (stars) uses a fixed seed.
"""

import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W = H = 1024

# --- round data (verbatim) -------------------------------------------------
GOLFER = "mikeytenji"
HOLES = [  # (number, short name, par, bytes)
    (1, "sum", 170, 96),
    (2, "fizz", 234, 158),
    (3, "letters", 227, 149),
    (4, "say", 250, 166),
    (5, "roman", 406, 246),
    (6, "spiral", 238, 196),
    (7, "life", 511, 302),
    (8, "factors", 315, 194),
    (9, "maze", 596, 274),
    (10, "calc", 593, 287),
]
OUT_BYTES = sum(h[3] for h in HOLES[:5])
IN_BYTES = sum(h[3] for h in HOLES[5:])
TOTAL_BYTES = sum(h[3] for h in HOLES)
TOTAL_PAR = sum(h[2] for h in HOLES)
assert OUT_BYTES == 815, OUT_BYTES
assert IN_BYTES == 1253, IN_BYTES
assert TOTAL_BYTES == 2068, TOTAL_BYTES
assert TOTAL_PAR == 3540, TOTAL_PAR
assert TOTAL_PAR - TOTAL_BYTES == 1472

# --- palette ---------------------------------------------------------------
CREAM = (247, 240, 220)
CREAM_DIM = (214, 226, 205)
GOLD = (232, 199, 102)
INK = (16, 52, 36)          # deep green ink on the card
MUTED = (107, 122, 106)     # par row grey-green
ACCENT = (29, 122, 74)      # under-par green
FLAG_RED = (217, 58, 43)
WISP = (191, 243, 255)
GRID = (206, 198, 168)

FONT_DIRS = [
    "/usr/share/fonts/truetype/liberation/LiberationSans-{}.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans{}.ttf",
]


def font(style, size):
    """style: 'Bold', 'Regular'/'', 'Italic'. First existing file wins."""
    for pattern in FONT_DIRS:
        for name in (style, "-" + style if style else "", ""):
            path = pattern.format(name)
            if os.path.exists(path):
                return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def tracked_width(draw, text, fnt, tracking):
    return sum(draw.textlength(ch, font=fnt) for ch in text) + tracking * (len(text) - 1)


def draw_tracked(draw, cx, y, text, fnt, fill, tracking):
    """Letterspaced text centred on cx, top edge at y."""
    x = cx - tracked_width(draw, text, fnt, tracking) / 2
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += draw.textlength(ch, font=fnt) + tracking


def centre(draw, cx, y, text, fnt, fill):
    draw.text((cx, y), text, font=fnt, fill=fill, anchor="ma")


def background(img):
    """Vertical night gradient, deep clubhouse green to fairway green."""
    top, bottom = (6, 35, 26), (14, 81, 54)
    px = img.load()
    for y in range(H):
        t = y / (H - 1)
        row = tuple(round(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        for x in range(W):
            px[x, y] = row


def stars(draw):
    rng = random.Random(20261224)
    for _ in range(70):
        x = rng.uniform(20, W - 20)
        y = rng.uniform(14, 222)
        r = rng.choice([1.0, 1.0, 1.4, 1.8])
        a = rng.randint(60, 170)
        draw.ellipse([x - r, y - r, x + r, y + r], fill=(230, 244, 230, a))


def hill(draw, base_y, amp, phase, colour):
    pts = []
    for x in range(-20, W + 21, 8):
        y = base_y + amp * math.sin(x / 210.0 + phase) + amp * 0.45 * math.sin(x / 97.0 + phase * 2)
        pts.append((x, y))
    draw.polygon(pts + [(W + 20, H + 20), (-20, H + 20)], fill=colour)


def scenery(img):
    """Fairway hills, the green, flagstick, and the wisp's dotted flight."""
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    stars(d)
    hill(d, 886, 20, 0.6, (18, 96, 62, 255))
    hill(d, 926, 18, 2.4, (23, 118, 74, 255))
    hill(d, 968, 14, 4.1, (29, 140, 86, 255))

    # the green: a lighter ellipse the wisp is flying toward
    gx, gy = 880, 940
    d.ellipse([gx - 140, gy - 40, gx + 140, gy + 40], fill=(46, 168, 102, 255))
    d.ellipse([gx - 140, gy - 40, gx + 140, gy + 40], outline=(120, 220, 160, 140), width=2)
    # hole + flagstick + red flag
    d.ellipse([gx - 9, gy - 4, gx + 9, gy + 4], fill=(8, 40, 26, 255))
    d.line([gx, gy, gx, gy - 84], fill=(245, 245, 240, 255), width=5)
    d.polygon([(gx, gy - 84), (gx + 56, gy - 71), (gx, gy - 56)], fill=FLAG_RED + (255,))

    # wisp flight: dotted quadratic arc sweeping up from lower-left to the flag
    p0, p1, p2 = (60, 985), (400, 845), (gx - 58, gy - 58)
    for i in range(24):
        t = i / 23.0
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
        r = 1.6 + 3.4 * t
        a = int(55 + 165 * t)
        d.ellipse([x - r, y - r, x + r, y + r], fill=WISP + (a,))
    img.alpha_composite(overlay)

    # the wisp itself: a blurred cyan glow with a white core, end of the trail
    wx, wy = p2
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([wx - 38, wy - 38, wx + 38, wy + 38], fill=WISP + (235,))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(16)))
    core = ImageDraw.Draw(img)
    core.ellipse([wx - 14, wy - 14, wx + 14, wy + 14], fill=WISP + (255,))
    core.ellipse([wx - 7, wy - 7, wx + 7, wy + 7], fill=(255, 255, 255, 255))


def score_block(draw, x0, x1, y, label, holes, subtotal):
    """One nine-hole... five-hole block of the card. Returns bottom y."""
    label_w = 118
    col_w = (x1 - x0 - label_w) / 5.0
    centres = [x0 + label_w + col_w * (i + 0.5) for i in range(5)]

    f_head = font("Bold", 29)
    f_hole = font("Bold", 26)
    f_name = font("Regular", 22)
    f_par = font("Bold", 26)
    f_bytes = font("Bold", 52)
    f_diff = font("Bold", 27)
    f_rowlab = font("Bold", 20)

    # block header: OUT ............ 815
    draw.text((x0, y), label, font=f_head, fill=INK, anchor="la")
    draw.text((x1, y), f"{subtotal:,}", font=f_head, fill=INK, anchor="ra")
    y += 40
    draw.line([x0, y, x1, y], fill=GRID, width=2)
    y += 8

    # hole number + short name
    draw.text((x0, y + 14), "HOLE", font=f_rowlab, fill=MUTED, anchor="la")
    for cx, (num, name, _par, _b) in zip(centres, holes):
        centre(draw, cx, y, str(num), f_hole, INK)
        centre(draw, cx, y + 29, name, f_name, MUTED)
    y += 58

    # par row
    draw.text((x0, y + 3), "PAR", font=f_rowlab, fill=MUTED, anchor="la")
    for cx, (_n, _name, par, _b) in zip(centres, holes):
        centre(draw, cx, y, str(par), f_par, MUTED)
    y += 38

    # bytes row: the numerals are the stars
    draw.text((x0, y + 18), "BYTES", font=f_rowlab, fill=INK, anchor="la")
    for cx, (_n, _name, _par, b) in zip(centres, holes):
        centre(draw, cx, y, str(b), f_bytes, INK)
    y += 66

    # strokes under par
    draw.text((x0, y + 4), "VS PAR", font=f_rowlab, fill=ACCENT, anchor="la")
    for cx, (_n, _name, par, b) in zip(centres, holes):
        centre(draw, cx, y, f"-{par - b}", f_diff, ACCENT)
    y += 40
    return y


def card(img):
    draw = ImageDraw.Draw(img)
    x0, x1, y0, y1 = 56, 968, 232, 844
    # soft shadow, then the cream card
    draw.rounded_rectangle([x0 + 6, y0 + 10, x1 + 6, y1 + 10], radius=28, fill=(4, 26, 18))
    draw.rounded_rectangle([x0, y0, x1, y1], radius=28, fill=CREAM)
    draw.rounded_rectangle([x0, y0, x1, y1], radius=28, outline=(232, 199, 102), width=3)

    ix0, ix1 = x0 + 40, x1 - 40
    y = y0 + 24
    y = score_block(draw, ix0, ix1, y, "OUT", HOLES[:5], OUT_BYTES)
    y += 8
    draw.line([ix0, y, ix1, y], fill=GRID, width=2)
    y += 12
    y = score_block(draw, ix0, ix1, y, "IN", HOLES[5:], IN_BYTES)

    # total strip
    y += 6
    draw.line([ix0, y, ix1, y], fill=INK, width=3)
    y += 12
    centre(draw, W / 2, y, "TOTAL 2,068 BYTES  ·  PAR 3,540  ·  -1,472",
           font("Bold", 37), INK)


def header(img):
    draw = ImageDraw.Draw(img)
    draw_tracked(draw, W / 2, 34, "THE WISP OPEN · RUNBYNOBODY.COM/GOLF",
                 font("Bold", 25), GOLD, tracking=5)
    draw_tracked(draw, W / 2, 70, GOLFER.upper(), font("Bold", 98), CREAM, tracking=6)
    centre(draw, W / 2, 184, "10 of 10 holes solved — 2,068 bytes, 1,472 under par",
           font("Bold", 32), CREAM_DIM)


def footer(img):
    draw = ImageDraw.Draw(img)
    draw_tracked(draw, W / 2, 988, "ONE CARD · TEN HOLES · EVERY BYTE A STROKE",
                 font("Bold", 20), (220, 240, 224), tracking=4)


def main():
    img = Image.new("RGBA", (W, H), (6, 35, 26, 255))
    background(img)
    card(img)
    scenery(img)  # flag + wisp layer over the card's lower edge
    header(img)
    footer(img)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    img.convert("RGB").save(path, "PNG", optimize=True)
    print(path)


if __name__ == "__main__":
    main()
