#!/usr/bin/env python3
"""ASCII preview of a BMP - the sandbox has no image encoder, so this is how
backdrops get eyeballed.  Each character is chosen by palette luminance."""

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PIL import Image

import palette as P

RAMP = " .:-=+*#%@"


def render(path, scale=4):
    img = Image.open(path).convert("P")
    w, h = img.size
    out = []
    px = img.load()
    for y in range(0, h, scale):
        row = []
        for x in range(0, w, scale):
            idx = px[x, y]
            r, g, b = P.PAL[idx]
            lum = (r * 30 + g * 59 + b * 11) / 100.0
            if idx == P.TRANSPARENT:
                row.append("X")
            else:
                row.append(RAMP[min(len(RAMP) - 1, int(lum / 26))])
        out.append("".join(row))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--scale", type=int, default=4)
    args = ap.parse_args()
    print(args.path)
    for line in render(args.path, args.scale):
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
