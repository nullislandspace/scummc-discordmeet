#!/usr/bin/env python3
"""Terminal preview of a costume frame: one letter per palette *role*.

Costume frames store local indices 0..31, which are exactly the role slots of
tools/palette.py, so a frame can be read as a role map in the terminal.  This
is a development QA aid (no image viewer in the agent sandbox), kept in the
repo so anybody can eyeball a frame.

  tools/ascii.py graphics/chars/tanja/frames/stand_S.bmp --legend
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PIL import Image

import palette as P

# One glyph per ROLES entry, uppercase = lighter shade of the same role.
GLYPHS = {
    "trans": " ", "skin": "s", "skin_hi": "S", "skin_sh": "d",
    "skin_deep": "D", "hair": "h", "hair_hi": "H", "hair_sh": "x",
    "hair_deep": "X", "cloth": "c", "cloth_hi": "C", "cloth_sh": "v",
    "cloth_deep": "V", "cloth2": "t", "cloth2_hi": "T", "cloth2_sh": "u",
    "cloth2_deep": "U", "accent": "a", "accent_hi": "A", "accent_sh": "q",
    "white": "w", "grey": "g", "grey_sh": "G", "eye": "e", "mouth": "m",
    "shoe": "k", "shoe_hi": "K", "shoe_sh": "J", "metal": "M",
    "outline": "o", "dark": "n", "spare": "?",
}


def render(path, scale=2):
    img = Image.open(path)
    if img.mode != "P":
        img = img.convert("P")
    px = img.load()
    glyph = [GLYPHS[P.ROLES[i]] for i in range(32)]
    lines = []
    for y in range(img.height):
        row = []
        for x in range(img.width):
            g = glyph[px[x, y]]
            row.append("  " * scale if g == " " else g * scale)
        lines.append("".join(row))
    return "\n".join(lines)


def legend():
    used = {}
    for i, role in enumerate(P.ROLES):
        used[GLYPHS[role]] = "%2d %s" % (i, role)
    keys = sorted(used)
    cols = [keys[i:i + 8] for i in range(0, len(keys), 8)]
    width = max(len(used[k]) for k in keys)
    out = []
    for col in cols:
        out.append("  ".join(used[k].ljust(width) for k in col))
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("paths", nargs="*", help="costume frame BMPs")
    ap.add_argument("--scale", type=int, default=2)
    ap.add_argument("--legend", action="store_true")
    args = ap.parse_args()
    if args.legend or not args.paths:
        print(legend())
    for path in args.paths:
        print("=== %s" % path)
        print(render(path, args.scale))


if __name__ == "__main__":
    main()
