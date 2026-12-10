#!/usr/bin/env python3
"""Draw the verb panel (graphics/verbs/verb_background.bmp, 320x56).

The panel is an ordinary object image that verbs.scc pins at (0, VERB_TOP); the
verb names and the inventory icons are drawn on top of it by the engine, so this
script only provides the wells they land in.

All coordinates below are **panel relative** (0 .. 55).  layout.py emits them
into scenes.sch, where verbs.scc adds VERB_TOP - so the art and the scripts can
never drift apart.  Virtual screen layout (320x200, room image 320x144):

    144  separator line
    145  sentence line well        text at (160, 147), verbCenter()
    159  verb wells (2 x 3)        text at y = 161, 174, 187, x = 104, 150
    159  inventory wells (3 x 2)   wells at (194 + c*40, 159 + l*18),
                                   32x16 icons at (198 + c*40, 160 + l*18)
    159  logo block                x 4 .. 80

The charsets from tools/mkfonts.sh only cover Latin-1, so every label baked here
is plain ASCII: the euro sign (U+20AC) is *not* in Latin-1 and would be blank.
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PIL import Image

import layout
import palette as P
from mkart import Canvas

PANEL_H = 56

SENTENCE_RECT = (2, 1, 316, 12)      # x, y, w, h (panel relative)
SENTENCE_TEXT = (160, 3)             # verbCenter() position

VERB_COLS = [104, 150]               # 2 columns x 3 rows = 6 verb wells
VERB_ROWS = [17, 30, 43]             # top of the glyphs, panel relative
VERB_WELL = (44, 12)                 # w, h

INV_WELL0 = (194, 15)                # top-left of the first inventory well
INV_DX, INV_DY = 40, 18
INV_COL, INV_LINE = 3, 2             # 6 inventory slots
INV_WELL = (40, 19)
WELL_FACE, WELL_LIGHT, WELL_DARK = P.BLUE_VDARK, P.GREY_DARK, P.BLACK

# The engine anchors an object image with its top-left at the verb position, so
# an icon needs its own inset inside the well: a 32x16 icon centered in the
# interior of a 40x19 well.  layout.py writes the inset position into scenes.sch
# and mkitems.py draws every icon exactly 32x16, so both stay centered.
INV_ICON_INSET = (4, 1)
INV_X0, INV_Y0 = (INV_WELL0[0] + INV_ICON_INSET[0],
                  INV_WELL0[1] + INV_ICON_INSET[1])

LOGO_RECT = (4, 15, 76, 37)

# Inventory paging arrows: the gap between the verb wells (which end at x172)
# and the first inventory well (x194) is the only space left on the panel.
# They line up with the first and the last verb row.  Only the wells are baked
# here, verbs.scc draws the labels so they can be switched on and off.
ARROW_X = 185                      # centre of both arrow wells
ARROW_WELL = (176, 15, 18, 12)     # x, y, w, h of the up well
ARROW_ROWS = [17, 43]              # glyph tops, panel relative


def draw_panel(path, preview=False):
    canvas = Canvas(layout.W, PANEL_H)
    canvas.fill(P.VERB_BACK)
    canvas.hline(0, 0, layout.W, P.GREY_DARK)
    canvas.hline(0, 1, layout.W, P.OUTLINE)

    # Sentence line well.
    x, y, w, h = SENTENCE_RECT
    canvas.rect(x, y, w, h, P.BLACK)
    canvas.hline(x, y, w, P.GREY_DARK)
    canvas.hline(x, y + h - 1, w, P.OUTLINE)

    # Verb wells: light top/left edge, dark bottom/right edge.
    ww, wh = VERB_WELL
    for cx in VERB_COLS:
        for ty in VERB_ROWS:
            canvas.box3d(cx - ww // 2, ty - 2, ww, wh,
                         WELL_FACE, WELL_LIGHT, WELL_DARK)

    # Inventory wells.
    ww, wh = INV_WELL
    for c in range(INV_COL):
        for l in range(INV_LINE):
            canvas.box3d(INV_WELL0[0] + c * INV_DX, INV_WELL0[1] + l * INV_DY,
                         ww, wh, WELL_FACE, WELL_LIGHT, WELL_DARK)

    # Inventory paging arrows.
    ax, ay, aw, ah = ARROW_WELL
    for row in ARROW_ROWS:
        canvas.box3d(ax, row - 2, aw, ah, WELL_FACE, WELL_LIGHT, WELL_DARK)
    # Logo block: the panel is recognisable before the first verb is drawn.
    x, y, w, h = LOGO_RECT
    canvas.box3d(x, y, w, h, WELL_FACE, WELL_LIGHT, WELL_DARK)
    canvas.center_text("discord", x + w // 2, y + 12, 13, P.VERB_HI, max_w=w - 8)
    canvas.center_text("meet", x + w // 2, y + 27, 13, P.TEXT_GOLD, max_w=w - 8)

    img = canvas.save(path)
    if preview:
        prev = os.path.splitext(path)[0] + ".preview.png"
        img.convert("RGB").resize((layout.W * 3, PANEL_H * 3), Image.NEAREST).save(prev)
        print("%s: enlarged preview" % prev)
    return img


def layout_lines():
    """#defines consumed by verbs.scc (appended to scenes.sch)."""
    out = ["", "// verb panel layout, panel relative (tools/mkverbs.py)",
           "#define VERB_PANEL_H %d" % PANEL_H,
           "#define SENTENCE_X %d" % SENTENCE_TEXT[0],
           "#define SENTENCE_Y %d" % (layout.VERB_TOP + SENTENCE_TEXT[1]),
           "#define INVENTORY_COL %d" % INV_COL,
           "#define INVENTORY_LINE %d" % INV_LINE,
           "#define INVENTORY_SLOTS %d" % (INV_COL * INV_LINE),
           "#define INV_X0 %d" % INV_X0,
           "#define INV_Y0 %d" % (layout.VERB_TOP + INV_Y0),
           "#define INV_DX %d" % INV_DX,
           "#define INV_DY %d" % INV_DY]
    for i, cx in enumerate(VERB_COLS):
        out.append("#define VERB_COL%d_X %d" % (i, cx))
    for i, ty in enumerate(VERB_ROWS):
        out.append("#define VERB_ROW%d_Y %d" % (i, layout.VERB_TOP + ty))
    out.append("#define INV_UP_X %d" % ARROW_X)
    out.append("#define INV_UP_Y %d" % (layout.VERB_TOP + ARROW_ROWS[0]))
    out.append("#define INV_DOWN_X %d" % ARROW_X)
    out.append("#define INV_DOWN_Y %d" % (layout.VERB_TOP + ARROW_ROWS[1]))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default="graphics/verbs")
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--emit-layout", help="append the panel #defines to this file")
    args = ap.parse_args()

    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out_dir = os.path.join(root, args.out_dir)
    os.makedirs(out_dir, exist_ok=True)
    draw_panel(os.path.join(out_dir, "verb_background.bmp"), preview=args.preview)

    if args.emit_layout:
        with open(args.emit_layout, "a") as f:
            f.write("\n".join(layout_lines()) + "\n")
        print("%s: verb panel constants" % args.emit_layout)
    return 0


if __name__ == "__main__":
    sys.exit(main())
