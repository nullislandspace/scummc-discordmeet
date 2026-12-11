#!/usr/bin/env python3
"""Turn an outlined charset grid into a two-tone (outline + fill) charset grid.

`char -font` renders "LucasArts SCUMM - Outline" as a grid in which every glyph
is a hollow contour: the body of each stroke and the counters of letters such
as 'o' or 'e' stay empty.  A SCUMM CHAR resource carries up to 4 bits per pixel
and ScummVM's `CharsetRendererClassic::drawBitsN()` maps every non-zero pixel
value through `_charsetColorMap[]`, so a single charset can legitimately paint
two colours at once:

    index 0  transparent  - the room backdrop shows through
    index 1  the fill     - owned by the engine: it always equals the current
                            text colour (setActorTalkColor / printColor /
                            setVerbColor)
    index 2  the outline  - a fixed colour, chosen with setCharsetColors()

This script re-indexes the grid exported by `char -obmp` so the stroke body
becomes index 1 and the contour becomes index 2.  Geometry is untouched: cell
positions and every glyph's w/h/x/y stay identical, only pixel values change,
so `char -ibmp` produces the same glyphs with two colours.

Input grid (as written by ScummC's `char`):
    0 = black background, 1 = white glyph ink, 2 = red cell frame

Output grid (4 colours, so `char -ibmp` uses 2 bits per pixel and expects the
frame at index 3 = (1 << bpp) - 1):
    0 = transparent, 1 = stroke body, 2 = contour, 3 = cell frame

The empty areas are measured by a 0-1 BFS over the whole grid - crossing a
contour costs 1, walking on background or through a cell frame costs 0.  Every
margin pixel (background next to a cell frame or at the grid edge) is a seed,
so the areas a glyph is drawn *in* are depth 0:

    depth 0   margin and the outside of a letter
    depth 1   the body of a stroke  -> index 1
    depth 2+  a counter             -> transparent again

Doing it over the whole grid instead of per cell is deliberate: ScummC's own
cell scanning in `new_charmap_from_bitmap()` cuts glyph rectangles one column
short of the frame they sit in, and a per-cell flood fill would therefore leave
a transparent seam in the last column of some strokes.

`--variant solid` fills every enclosed region instead, counters included.
"""

import argparse
import sys
from collections import deque

from PIL import Image

BG, INK, FRAME = 0, 1, 2      # grid as written by `char -obmp`
OUT_FRAME = 3                # frame index wanted by `char -ibmp`
OUT_BODY = 1                 # engine text colour
OUT_CONTOUR = 2              # fixed colour, via setCharsetColors()

PREVIEW_PALETTE = [0, 0, 0,             # 0 transparent -> black
                   255, 255, 255,       # 1 body        -> white
                   60, 66, 78,          # 2 contour     -> TEXT_SHADOW
                   255, 0, 0]           # 3 cell frame  -> red


def load_grid(path):
    img = Image.open(path)
    if img.mode != "P":
        sys.exit(f"{path}: expected an 8 bit indexed BMP, got mode {img.mode}")
    used = set(img.get_flattened_data())
    if not used <= {BG, INK, FRAME}:
        sys.exit(f"{path}: unexpected palette indices {sorted(used)}, expected "
                 "only 0 (background), 1 (ink) and 2 (cell frame)")
    return img


def contour_depth(img):
    """Contour-crossing depth of every background pixel in the grid."""
    w, h = img.size
    px = img.load()
    depth = bytearray(b"\xff") * (w * h)
    todo = deque()

    def seed(x, y):
        if px[x, y] == BG and depth[y * w + x] == 0xFF:
            depth[y * w + x] = 0
            todo.append((x, y))

    for y in range(h):
        for x in range(w):
            v = px[x, y]
            if v == BG:
                # The empty margin of a cell: background touching a frame or the
                # grid edge is by definition outside every letter.
                if (x in (0, w - 1) or y in (0, h - 1)
                        or (x > 0 and px[x - 1, y] == FRAME)
                        or (x + 1 < w and px[x + 1, y] == FRAME)
                        or (y > 0 and px[x, y - 1] == FRAME)
                        or (y + 1 < h and px[x, y + 1] == FRAME)):
                    seed(x, y)

    while todo:
        x, y = todo.popleft()
        d = depth[y * w + x]
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if not (0 <= nx < w and 0 <= ny < h):
                continue
            cost = 1 if px[nx, ny] == INK else 0
            if d + cost >= depth[ny * w + nx]:
                continue
            depth[ny * w + nx] = d + cost
            if cost:
                todo.append((nx, ny))
            else:
                todo.appendleft((nx, ny))
    return depth


def two_tone(img, variant="band"):
    """Re-index the grid; returns (image, histogram)."""
    px = img.load()
    out = Image.new("P", img.size)
    opx = out.load()
    depth = contour_depth(img)
    for y in range(img.size[1]):
        for x in range(img.size[0]):
            v = px[x, y]
            if v == FRAME:
                n = OUT_FRAME
            elif v == INK:
                n = OUT_CONTOUR
            else:
                d = depth[y * img.size[0] + x]
                filled = (d == 1) if variant == "band" else (d >= 1)
                n = OUT_BODY if filled else BG
            opx[x, y] = n
    hist = {}
    for v in out.get_flattened_data():
        hist[v] = hist.get(v, 0) + 1
    out.putpalette(PREVIEW_PALETTE)
    return out, hist


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("bmp", help="charset grid written by `char -obmp`")
    ap.add_argument("-o", "--out", help="output BMP (default: rewrite in place)")
    ap.add_argument("--variant", choices=("band", "solid"), default="band",
                    help="'band' keeps counters transparent (default)")
    args = ap.parse_args()

    img = load_grid(args.bmp)
    out, hist = two_tone(img, args.variant)
    dest = args.out or args.bmp
    out.save(dest)
    print(f"{dest}: {img.size[0]}x{img.size[1]} two-tone '{args.variant}': "
          f"{hist.get(OUT_CONTOUR, 0)} contour px, "
          f"{hist.get(OUT_BODY, 0)} body px, "
          f"{hist.get(OUT_FRAME, 0)} frame px")


if __name__ == "__main__":
    main()
