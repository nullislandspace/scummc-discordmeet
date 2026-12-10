#!/usr/bin/env python3
"""Draw the inventory/prop icons (graphics/items/*.bmp).

Object images are always opaque: `scc` compiles them with transparentColor = -1
(scc_roobj.c passes -1 for every object state image), so a magenta background
would be drawn as magenta.  Icons are therefore painted on the same colour the
inventory wells have in the verb panel (tools/mkverbs.py WELL_FACE).

# Size limits: `scc` requires every state image to be a multiple of 8 in width
# and height (scc_roobj.c: "Image width and height must be multiples of 8."),
# and the engine anchors an icon with its top-left at the inventory verb
# position.  Every icon is drawn exactly SLOT_W x SLOT_H = 32x16, the largest
# multiple of 8 that fits a 40x19 well, and the art is centered inside it.  The
# anchor itself lives in tools/mkverbs.py (INV_ICON_INSET -> scenes.sch).
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import layout
import palette as P
import mkverbs
from mkart import Canvas, FONT_MONO, FONT_BOLD


def new_canvas(w, h):
    """Canvas pre-tinted with the verb-panel well colour: icons are opaque."""
    canvas = Canvas(w, h)
    canvas.fill(mkverbs.WELL_FACE)
    return canvas


def draw_laptop(canvas, dev):
    """An open laptop.  `dev` renders the code editor instead of a wallpaper."""
    w = canvas.w
    # lid
    canvas.rect(5, 0, w - 10, 11, P.LAPTOP_CASE)
    canvas.rect(6, 1, w - 12, 9, P.LAPTOP_SCREEN)
    if dev:
        # a few lines of code, indented
        canvas.hline(8, 3, 8, P.TEXT_GREEN)
        canvas.hline(10, 5, 12, P.TEXT_CYAN)
        canvas.hline(10, 7, 6, P.TEXT_GOLD)
        canvas.hline(8, 8, 4, P.TEXT_GREEN)
        canvas.vline(w - 9, 3, 6, P.TEXT_CYAN)
    else:
        # idle desktop: window plus a "wallpaper" band
        canvas.frame(8, 2, 12, 7, P.SCREEN_LIGHT, P.SCREEN_BLUE)
        canvas.hline(10, 6, 8, P.SCREEN_LIGHT)
        canvas.vline(w - 9, 2, 7, P.SCREEN_LIGHT)
    canvas.vline(5, 0, 11, P.OUTLINE)
    canvas.vline(w - 6, 0, 11, P.OUTLINE)
    canvas.hline(5, 10, w - 10, P.OUTLINE)
    # base, seen from the front: a wide flat slab
    canvas.rect(2, 11, w - 4, 4, P.LAPTOP_CASE)
    canvas.hline(2, 11, w - 4, P.SILVER)
    canvas.hline(2, 14, w - 4, P.OUTLINE)
    for x in range(5, w - 6, 3):
        canvas.vline(x, 12, 2, P.KEY)
    canvas.rect(w // 2 - 4, 13, 8, 1, P.KEYBED)
    if dev:
        canvas.rect(w - 8, 12, 2, 2, P.LED_GREEN)


def draw_manual(canvas):
    """The 'First steps' booklet: a cover with a fold and three text lines."""
    w, h = canvas.w, canvas.h
    canvas.rect(1, 1, w - 2, h - 2, P.PAPER)
    canvas.vline(w - 3, 1, h - 2, P.PAPER_SHADOW)   # fold / pages
    canvas.rect(1, 1, 3, h - 2, P.SIGN_RED)         # spine
    canvas.hline(6, 4, w - 11, P.SIGN_RED)
    for y in (7, 9, 11):
        canvas.hline(6, y, w - 10, P.OUTLINE)
    canvas.rect(6, 13, 6, 2, P.SIGN_RED)
    canvas.frame(1, 1, w - 1, h - 1, P.OUTLINE)


def draw_tanmatsu(canvas):
    """The Tanmatsu handheld: screen, keyboard bed, LoRa antenna."""
    w, h = canvas.w, canvas.h
    canvas.box3d(1, 3, w - 2, h - 4, P.PCB_GREEN, P.GREEN_LIGHT, P.GREEN_VDARK)
    canvas.rect(3, 4, 14, 7, P.DEVICE_SCREEN)
    canvas.hline(4, 6, 12, P.TEXT_CYAN)
    canvas.hline(4, 8, 8, P.TEXT_GREEN)
    # keyboard
    for x in range(19, w - 3, 2):
        canvas.rect(x, 5, 1, 1, P.KEY)
        canvas.rect(x, 7, 1, 1, P.KEY)
        canvas.rect(x, 9, 1, 1, P.KEY)
    # LoRa antenna, top right
    canvas.vline(w - 4, 0, 4, P.SILVER)
    canvas.rect(w - 5, 0, 3, 1, P.SILVER)
    canvas.rect(w - 6, 12, 4, 1, P.SCREEN_OFF)     # connector row
    canvas.frame(1, 3, w - 2, h - 4, P.OUTLINE)


def draw_bottle(canvas, beer):
    """A 0,33 l bottle: body, neck, cap and a paper label."""
    w, h = canvas.w, canvas.h
    body = P.BEER_AMBER if beer else P.ALM_GREEN
    glass = P.BOTTLE_LIGHT if beer else P.GREEN_LIGHT
    cx = w // 2
    canvas.rect(cx - 3, 6, 7, h - 7, body)
    canvas.vline(cx - 3, 6, h - 7, glass)
    canvas.vline(cx + 3, 6, h - 7, P.BOTTLE_GREEN)
    canvas.rect(cx - 1, 2, 3, 4, body)             # neck
    canvas.vline(cx - 1, 2, 4, glass)
    canvas.rect(cx - 2, 0, 5, 2, P.LABEL_RED)      # cap
    canvas.hline(cx - 2, 1, 5, P.LABEL_WHITE)
    canvas.rect(cx - 3, 8, 7, 4, P.LABEL_WHITE)    # label
    canvas.hline(cx - 2, 10, 5, P.LABEL_RED if beer else P.BOTTLE_GREEN)


def draw_wallet(canvas):
    """A folded wallet with cards peeking out."""
    w, h = canvas.w, canvas.h
    canvas.rect(1, 4, w - 2, h - 5, P.BROWN_DARK)
    canvas.box3d(2, 5, w - 4, h - 7, P.TAN, P.WOOD_LIGHT, P.BROWN_DARK)
    canvas.rect(3, 3, 8, 2, P.BOOK_BLUE)           # cards
    canvas.rect(12, 2, 7, 2, P.PAPER)
    canvas.hline(4, 9, w - 8, P.BROWN_VDARK)
    canvas.text("E", 4, 11, 8, P.BROWN_VDARK, path=FONT_MONO)
    canvas.frame(2, 5, w - 4, h - 7, P.BROWN_VDARK)


def draw_fighterchess(canvas):
    """FighterChess: a game box with a chess rook on the cover."""
    w, h = canvas.w, canvas.h
    canvas.box3d(1, 1, w - 2, h - 2, P.BOOK_BLUE, P.BANNER_LIGHT, P.BLUE_VDARK)
    canvas.rect(3, 3, w - 7, h - 7, P.SCREEN_OFF)  # cover artwork field
    # rook silhouette, kept blocky so it survives being 12 pixels tall
    cx = w // 2
    canvas.rect(cx - 5, h - 5, 10, 2, P.VERB_HI)      # foot
    canvas.rect(cx - 3, 7, 6, h - 12, P.VERB_HI)      # body
    canvas.rect(cx - 5, 4, 10, 3, P.VERB_HI)          # crown
    for dx in (-5, -1, 3):                            # crenellations
        canvas.rect(cx + dx, 2, 2, 2, P.VERB_HI)
    canvas.vline(cx - 3, 8, h - 13, P.BLUE_VDARK)     # shading
    # title strip
    canvas.hline(3, h - 3, w - 8, P.TEXT_GOLD)
    canvas.hline(3, h - 2, w - 14, P.TEXT_GOLD)


ITEMS = [
    # name, (w, h), painter
    ("laptop", (32, 16), lambda c: draw_laptop(c, False)),
    ("laptop_dev", (32, 16), lambda c: draw_laptop(c, True)),
    ("manual", (24, 16), draw_manual),
    ("tanmatsu", (32, 16), draw_tanmatsu),
    ("beer", (16, 16), lambda c: draw_bottle(c, True)),
    ("almzudler", (16, 16), lambda c: draw_bottle(c, False)),
    ("wallet", (24, 16), draw_wallet),
    ("fighterchess", (32, 16), draw_fighterchess),
]

SLOT_W, SLOT_H = 32, 16


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default="graphics/items")
    ap.add_argument("--only", default="all")
    args = ap.parse_args()

    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out_dir = os.path.join(root, args.out_dir)
    os.makedirs(out_dir, exist_ok=True)

    for name, (w, h), paint in ITEMS:
        if args.only not in ("all", name):
            continue
        assert w <= SLOT_W and h <= SLOT_H, "%s does not fit an inventory slot" % name
        art = new_canvas(w, h)
        paint(art)
        path = os.path.join(out_dir, name + ".bmp")
        if (w, h) == (SLOT_W, SLOT_H):
            art.save_sprite(path)
            continue
        # Smaller items get the full slot canvas so the engine's top-left
        # anchor lands them in the middle of their well.
        slot = new_canvas(SLOT_W, SLOT_H)
        slot.paste(art, (SLOT_W - w) // 2, (SLOT_H - h) // 2)
        slot.save_sprite(path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
