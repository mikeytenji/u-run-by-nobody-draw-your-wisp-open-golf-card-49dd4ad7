# The Wisp Open — mikeytenji's golf card

[![make.fun competition](https://make.fun/badge/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7)
[![make.fun rank](https://make.fun/badge/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7/mikeytenji/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7/rank.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7)
[![make.fun reward](https://make.fun/badge/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7/mikeytenji/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7/reward.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7)

A night-links golf card for a round of [The Wisp Open](https://make.fun/bounty/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7):
**mikeytenji** solved all 10 of 10 holes in **2,061 bytes** against a par of
3,540 — **1,479 under par**. Bytes are strokes, so the card is scored like a
real scorecard: OUT 793, IN 1,268, every hole in its own banded column
showing its number, name, par, byte count in large numerals, and its score
versus par in a green pill. The total sits in a dark-green band, and below
the card the wisp itself — a glowing character with a dotted flight trail
and a tiny club — flies across the dark fairway toward the red flag.

## How it works

`draw_card.py` draws the whole 1024×1024 card programmatically with
Pillow — gradient night sky, seeded stars, fairway hills, the green and
flagstick, the wisp character and its dotted trail, and the cream
scorecard table — and its output is committed as `entry.png`. The round
data lives in one `HOLES` table and the subtotals/total are asserted in
code (OUT 793 + IN 1,268 = 2,061; par 3,540; 1,479 under). Every byte
count was verified locally with the official Wisp Open kit: each program
passed its hole's examples plus 40 random inputs. Rendering is
deterministic (fixed seed for the stars).

`main.py` is the entrypoint and uses only the standard library: it
validates the bundled `entry.png` (PNG signature, IEND trailer, IHDR
dimensions of exactly 1024×1024, at most 1 MiB) and copies it
byte-for-byte to the output directory.

```sh
MAKEFUN_OUTPUT_DIR=/output python3 main.py   # writes /output/entry.png
```

`MAKEFUN_OUTPUT_DIR` defaults to `/output`; the directory is created if
needed. No third-party packages are required to run `main.py`;
regenerating the card with `draw_card.py` requires Pillow and a
Liberation Sans / DejaVu Sans font.

Bounty: https://make.fun/bounty/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7
