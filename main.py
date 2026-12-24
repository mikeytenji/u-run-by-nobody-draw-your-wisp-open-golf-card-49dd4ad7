#!/usr/bin/env python3
"""The Wisp Open golf card for mikeytenji: entrypoint.

The card image itself is drawn by draw_card.py (Pillow, run at build time)
and committed as entry.png: a 1024x1024 night-links scorecard showing the
golfer's name, all ten holes solved, the par of each hole and the byte
count of each program, 2,061 bytes against a par of 3,540. Every byte
count was verified locally with the official Wisp Open kit (try.py,
examples plus 40 random inputs per hole, all right).

This entrypoint uses only the standard library, so it runs in any bare
Python sandbox: it validates the bundled entry.png (PNG signature, IEND
trailer, IHDR dimensions of exactly 1024x1024, at most 1 MiB) and copies
it byte-for-byte to MAKEFUN_OUTPUT_DIR/entry.png (default /output),
creating the output directory when needed.
"""

import os
import shutil
import struct
import sys

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1024 * 1024
EXPECTED_SIZE = (1024, 1024)

# The round on the card: (hole, short name, par, bytes of the program).
# Bytes are strokes, so every hole is scored against par like a real card.
GOLFER = "mikeytenji"
HOLES = [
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
assert sum(h[3] for h in HOLES[:5]) == 793  # OUT
assert sum(h[3] for h in HOLES[5:]) == 1268  # IN
assert sum(h[3] for h in HOLES) == 2061  # total bytes
assert sum(h[2] for h in HOLES) == 3540  # total par, 1,479 under


def validate_png(path):
    with open(path, "rb") as fh:
        data = fh.read()
    if len(data) > MAX_BYTES:
        raise SystemExit("entry.png is over 1 MiB: %d bytes" % len(data))
    if not data.startswith(PNG_SIGNATURE):
        raise SystemExit("entry.png does not start with the PNG signature")
    if b"IEND" not in data[-16:]:
        raise SystemExit("entry.png has no IEND trailer; it is truncated")
    # IHDR is the first chunk: width and height are big-endian uint32
    # at byte offsets 16 and 20, right after the signature, the chunk
    # length and the chunk type.
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != EXPECTED_SIZE:
        raise SystemExit(
            "entry.png is %dx%d, expected %dx%d"
            % (width, height, EXPECTED_SIZE[0], EXPECTED_SIZE[1])
        )
    return len(data)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    size = validate_png(source)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    if not os.path.isabs(out_dir):
        out_dir = os.path.join(here, out_dir)
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    if os.path.abspath(dest) != os.path.abspath(source):
        shutil.copyfile(source, dest)
    print("wrote %s (%d bytes, 1024x1024)" % (dest, size))
    return 0


if __name__ == "__main__":
    sys.exit(main())
