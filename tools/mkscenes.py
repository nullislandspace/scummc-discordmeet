"""Regenerate scenes.sch from tools/layout.py.

Run through `make -C /home/cavac/src/discordmeet assets`; the header is a
build product of the layout data, never edited by hand.
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import layout


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="scenes.sch")
    args = ap.parse_args()

    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    layout.write_scenes_header(os.path.join(root, args.out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
