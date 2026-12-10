#!/usr/bin/env python3
"""Generate the room backdrops in graphics/rooms/.

Geometry comes from tools/layout.py so the drawn props always match the hit
boxes and walkboxes the scripts use.
"""

import argparse
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import layout
import mkart as A
import palette as P

W, H = layout.W, layout.H

ROOM_PAINTERS = {}


def painter(name):
    def deco(fn):
        ROOM_PAINTERS[name] = fn
        return fn
    return deco


# --- shared props ---------------------------------------------------------

def bottle(c, x, y, body, label, cap):
    """A 7x16 bottle standing with its base at (x, y+15)."""
    c.rect(x + 2, y, 3, 4, body)          # neck
    c.rect(x + 1, y + 2, 5, 2, cap)       # cap
    c.rect(x, y + 4, 7, 12, body)         # body
    c.rect(x + 1, y + 8, 5, 4, label)     # label
    c.vline(x, y + 4, 12, P.BOTTLE_GREEN)
    c.rect(x + 5, y + 5, 1, 10, P.BOTTLE_LIGHT)


def board(c, x, y, w, h):
    """A little dev board seen from the front."""
    c.rect(x, y, w, h, P.PCB_GREEN)
    c.frame(x, y, w, h, P.GREEN_VDARK)
    c.rect(x + 2, y + 2, 3, 3, P.GREEN_VDARK)
    c.rect(x + w // 2 - 1, y + 2, 4, 3, P.DEVICE_DARK)
    for i in range(3):
        c.vline(x + w - 3 + i, y + h - 3, 2, P.SILVER)
    c.rect(x + 3, y + h - 3, 2, 2, P.LED_GREEN)


def screen_box(c, x, y, w, h, lit=True):
    c.box3d(x, y, w, h, P.DEVICE_WHITE, P.NEAR_WHITE, P.DEVICE_DARK)
    c.rect(x + 2, y + 2, w - 4, h - 6, P.SCREEN_OFF if not lit else P.DEVICE_SCREEN)
    if lit:
        for i in range(3):
            c.hline(x + 4, y + 4 + i * 3, w - 8, P.SCREEN_LIGHT)
    c.hline(x + 2, y + h - 3, w - 4, P.DEVICE_DARK)


# --- screen 0: outside ----------------------------------------------------

@painter("outside")
def draw_outside(c):
    c.rect(0, 0, W, layout.ROOMS["outside"]["floor_top"], P.CONCRETE_LIGHT)
    # facade panels
    for y in (26, 58, 84):
        c.hline(0, y, W, P.CONCRETE_DARK)
        c.hline(0, y + 1, W, P.CONCRETE)
    for x in range(20, W, 60):
        c.vline(x, 20, 84, P.CONCRETE_DARK)
    c.rect(0, 0, W, 20, P.BANNER)
    c.hline(0, 19, W, P.BANNER_LIGHT)
    c.center_text("TANMATSU CONGRESS", 160, 10, 12, P.WHITE, shadow=P.BLUE_VDARK)
    c.rect(0, 96, W, 8, P.CONCRETE)
    c.hline(0, 95, W, P.CONCRETE_DARK)
    c.pavement(layout.ROOMS["outside"]["floor_top"])

    # hedge on the left
    for i, (hx, hy, hw, hh) in enumerate(((0, 74, 44, 30), (26, 68, 44, 36), (52, 78, 34, 26))):
        c.ellipse(hx, hy, hw, hh, P.HEDGE)
        c.ellipse(hx + 4, hy + 4, hw - 12, hh - 12, P.HEDGE_DARK)
        c.ellipse(hx + 8, hy - 2, hw - 16, hh - 14, P.HEDGE)

    # vending machine, left of the door
    x, y, w, h = layout.ROOMS["outside"]["objects"]["vend"]
    c.shadow(x - 2, y + h - 2, w + 4, 4, P.CONCRETE_DARK)
    c.box3d(x, y, w, h, P.METAL, P.METAL_LIGHT, P.METAL_DARK)
    c.rect(x, y, w, 12, P.SIGN_RED)
    c.hline(x, y + 11, w, P.SIGN_RED_DARK)
    c.center_text("DRINKS", x + w // 2, y + 4, 8, P.WHITE, max_w=w - 6)
    c.center_text("1 EUR", x + w // 2, y + 9, 7, P.WHITE, max_w=w - 6)
    # glass window with the two bottles
    c.rect(x + 3, y + 13, 27, 30, P.SCREEN_OFF)
    c.frame(x + 3, y + 13, 27, 30, P.METAL_DARK)
    bottle(c, x + 7, y + 18, P.ALM_GREEN, P.LABEL_WHITE, P.LABEL_RED)
    bottle(c, x + 19, y + 18, P.BEER_AMBER, P.LABEL_WHITE, P.ORANGE)
    c.rect(x + 3, y + 44, 27, 2, P.METAL_DARK)      # shelf edge
    c.hatch(x + 4, y + 14, 25, 28, P.SCREEN_LIGHT, step=9)  # glass reflections
    # control panel
    c.rect(x + 33, y + 13, 15, 12, P.SCREEN_BLUE)
    c.frame(x + 33, y + 13, 15, 12, P.METAL_DARK)
    c.hline(x + 35, y + 17, 11, P.SCREEN_LIGHT)
    c.hline(x + 35, y + 20, 8, P.SCREEN_LIGHT)
    c.rect(x + 33, y + 28, 15, 10, P.KEYBED)
    c.hline(x + 35, y + 31, 11, P.KEY)
    c.hline(x + 35, y + 34, 11, P.KEY)
    c.rect(x + 36, y + 42, 10, 3, P.METAL_DARK)     # coin slot
    c.rect(x + 47, y + 42, 3, 3, P.LED_GREEN)
    c.rect(x + 4, y + 50, 26, 8, P.METAL_DARK)      # take tray
    c.rect(x + 6, y + 52, 22, 4, P.DARK_FILL)
    c.rect(x, y + h - 6, w, 6, P.METAL_DARK)

    # hall door
    x, y, w, h = layout.ROOMS["outside"]["objects"]["door"]
    c.sign(x - 4, y - 16, w + 8, 13, "HALL", size=9)
    c.rect(x, y, w, h, P.METAL_DARK)
    c.frame(x, y, w, h, P.OUTLINE)
    c.rect(x + 3, y + 3, w - 6, h - 6, P.SCREEN_BLUE)
    c.vline(x + w // 2, y + 3, h - 6, P.METAL_DARK)
    half = w // 2 - 4
    c.hatch(x + 4, y + 5, half, h - 11, P.SCREEN_LIGHT, step=11)
    c.hatch(x + w // 2 + 3, y + 5, half, h - 11, P.SCREEN_LIGHT, step=11)
    c.rect(x + w // 2 + 2, y + h // 2, 3, 8, P.SILVER)
    c.rect(x - 1, y + h - 3, w + 2, 3, P.CONCRETE_DARK)

    # poster right of the door
    c.rect(240, 42, 64, 44, P.DEVICE_WHITE)
    c.frame(240, 42, 64, 44, P.DEVICE_DARK)
    c.rect(240, 42, 64, 12, P.BANNER)
    c.center_text("TANMATSU", 272, 48, 10, P.WHITE, max_w=58)
    board(c, 250, 60, 20, 14)
    board(c, 276, 60, 18, 14)
    c.center_text("LORA INSIDE", 272, 82, 8, P.DEVICE_DARK, path=A.FONT_REG)


def hall_openings(c, room, floor):
    """Paint the passage towards the neighbouring screen at a room edge.

    The hit boxes come from layout.EXITS, so what you can walk into is exactly
    what you can see.  `art = False` marks the openings that a real door
    already covers (the hall door), which this function must not overwrite.
    """
    for side, exit in layout.EXITS[room].items():
        if not exit.get("art", True):
            continue
        x, y, w, h = layout.exit_rect(room, side)
        # A dark passage with the carpet of the next room continuing into it.
        c.rect(x, y, w, h, P.BLUE_VDARK)
        c.rect(x + 2, y + 2, w - 4, h - 10, P.BLACK)
        c.rect(x + 2, y + h - 8, w - 4, 8, P.CARPET_DARK)
        c.hline(x + 2, y + h - 8, w - 4, P.OUTLINE)
        c.frame(x, y, w, h, P.OUTLINE)
        c.hline(x, y, w, P.WOOD_LIGHT)            # lintel
        c.hline(x, y + 1, w, P.WOOD_DARK)
        # Chevrons pointing in the direction you are about to travel.
        cx, cy = x + w // 2, y + (h - 10) // 2
        for step in (-5, 2):
            if side.startswith("right"):
                pts = [(cx - 4, cy - 5 + step), (cx + 4, cy + step),
                       (cx - 4, cy + 5 + step)]
            else:
                pts = [(cx + 4, cy - 5 + step), (cx - 4, cy + step),
                       (cx + 4, cy + 5 + step)]
            c.poly(pts, P.TEXT_CYAN)


# --- screen 1: hall left --------------------------------------------------

def door_to_outside(c):
    x, y, w, h = layout.ROOMS["hall_left"]["objects"]["out_door"]
    c.sign(x - 2, y - 14, w + 4, 12, "EXIT", size=9)
    c.rect(x, y, w, h, P.WOOD_DARK)
    c.frame(x, y, w, h, P.BROWN_VDARK)
    c.rect(x + 3, y + 3, w - 6, 24, P.SKY_LIGHT)    # daylight in the glass
    c.rect(x + 3, y + 27, w - 6, h - 33, P.SKY)
    c.hline(x + 3, y + 26, w - 6, P.WOOD_DARK)
    c.rect(x + 3, y + h - 4, w - 6, 4, P.WOOD)
    c.rect(x + w - 6, y + h // 2, 3, 7, P.SILVER)
    c.line(x + 5, y + 24, x + 16, y + 4, P.NEAR_WHITE)
    c.rect(x - 1, y + h - 2, w + 2, 2, P.CARPET_DARK)


def atm_machine(c):
    x, y, w, h = layout.ROOMS["hall_left"]["objects"]["atm"]
    c.shadow(x - 2, y + h - 2, w + 4, 4, P.CARPET_DARK)
    c.box3d(x, y, w, h, P.METAL_LIGHT, P.NEAR_WHITE, P.METAL_DARK)
    c.rect(x, y, w, 11, P.BLUE_VDARK)
    c.center_text("ATM", x + w // 2, y + 6, 9, P.WHITE)
    c.rect(x + 4, y + 15, w - 12, 18, P.SCREEN_OFF)
    c.frame(x + 4, y + 15, w - 12, 18, P.METAL_DARK)
    c.hline(x + 7, y + 19, w - 18, P.SCREEN_LIGHT)
    c.hline(x + 7, y + 23, w - 24, P.SCREEN_BLUE)
    c.hline(x + 7, y + 27, w - 20, P.SCREEN_BLUE)
    c.rect(x + 5, y + 36, w - 14, 10, P.KEYBED)
    for i in range(3):
        c.hline(x + 7, y + 38 + i * 3, w - 18, P.KEY)
    c.rect(x + 6, y + 49, w - 16, 4, P.METAL_DARK)  # note slot
    c.rect(x + 10, y + 48, 12, 3, P.PAPER)          # banknote
    c.rect(x + 6, y + 55, w - 16, 6, P.DEVICE_DARK)
    c.rect(x + 40, y + 20, 3, 3, P.LED_GREEN)
    c.vline(x + w - 2, y, h, P.METAL_DARK)


def renze_table(c):
    x, y, w, h = layout.ROOMS["hall_left"]["objects"]["table"]
    c.shadow(x, y + h - 2, w, 4, P.CARPET_DARK)
    c.rect(x, y, w, 6, P.TABLE_TOP)                 # table top
    c.hline(x, y + 5, w, P.TABLE_DARK)
    c.hline(x, y + 6, w, P.TABLE_DARK)
    c.rect(x + 4, y + 6, 5, h - 6, P.TABLE_DARK)
    c.rect(x + w - 9, y + 6, 5, h - 6, P.TABLE_DARK)
    # stuff on the table
    c.rect(x + 2, y - 10, 22, 10, P.DEVICE_WHITE)   # box of boards
    c.frame(x + 2, y - 10, 22, 10, P.DEVICE_DARK)
    board(c, x + 4, y - 8, 12, 7)
    board(c, x + 18, y - 16, 16, 10)                # standing board
    c.rect(x + 40, y - 8, 14, 8, P.DEVICE_DARK)     # small device
    c.rect(x + 42, y - 6, 10, 4, P.DEVICE_SCREEN)
    c.rect(x + 60, y - 14, 3, 14, P.CABLE)          # antenna
    c.rect(x + 56, y - 16, 11, 3, P.CABLE)
    c.rect(x + 58, y - 2, 8, 2, P.LED_GREEN)
    c.hline(x + 30, y - 1, 24, P.CABLE)
    # a couple of Tanmatsu boards lying in front
    board(c, x + 30, y - 7, 18, 6)
    board(c, x + 52, y - 6, 14, 5)


def app_repository(c):
    x, y, w, h = layout.ROOMS["hall_left"]["objects"]["app_repo"]
    rng = random.Random(20261209)
    c.sign(x + 1, y, w - 2, 17, "App Repository", size=9)
    sy = y + 19
    c.rect(x, sy, w, y + h - sy, P.WOOD_DARK)
    c.frame(x, sy, w, y + h - sy, P.BROWN_VDARK)
    cols = [P.BOOK_RED, P.BOOK_BLUE, P.TAN, P.BANNER, P.GREEN_LIGHT, P.ORANGE,
            P.SIGN_RED, P.CYAN, P.PAPER]
    for row in range(3):
        ry = sy + 4 + row * 22
        c.rect(x + 3, ry, w - 6, 18, P.SHELF)
        bx = x + 5
        while bx < x + w - 8:
            bw = 4 + rng.randrange(4)
            bh = 12 + rng.randrange(6)
            ci = cols[rng.randrange(len(cols))]
            c.rect(bx, ry + 18 - bh, bw, bh, ci)
            c.vline(bx, ry + 18 - bh, bh, P.OUTLINE)
            c.hline(bx, ry + 18 - bh, bw, P.LABEL_WHITE)
            bx += bw + 1
        c.rect(x + 3, ry + 18, w - 6, 3, P.WOOD)    # shelf board
    c.rect(x, y + h - 4, w, 4, P.BROWN_VDARK)


@painter("hall_left")
def draw_hall_left(c):
    floor = layout.ROOMS["hall_left"]["floor_top"]
    c.wall(0, floor)
    c.carpet(floor)
    # bunting along the top
    for i in range(0, W, 20):
        colr = (P.SIGN_RED, P.BANNER, P.YELLOW)[(i // 20) % 3]
        c.poly([(i, 14), (i + 18, 14), (i + 9, 24)], colr)
    c.hline(0, 13, W, P.WOOD_DARK)
    hall_openings(c, "hall_left", floor)
    c.rect(112, 30, 58, 18, P.DEVICE_WHITE)
    c.frame(112, 30, 58, 18, P.DEVICE_DARK)
    c.center_text("FREE WIFI", 141, 39, 9, P.DEVICE_DARK, max_w=52)
    door_to_outside(c)
    atm_machine(c)
    c.sign(184, 26, 54, 13, "TANMATSU", size=9, bg=P.BANNER, border=P.BLUE_VDARK)
    renze_table(c)
    app_repository(c)


# --- screen 2: hall middle ------------------------------------------------

@painter("hall_mid")
def draw_hall_mid(c):
    floor = layout.ROOMS["hall_mid"]["floor_top"]
    c.wall(0, floor, P.WALL_CREAM, P.WALL_MID, P.WALL_DARK)
    c.carpet(floor)
    hall_openings(c, "hall_mid", floor)
    c.rect(0, 0, W, 18, P.BANNER)
    c.hline(0, 17, W, P.BANNER_LIGHT)
    c.center_text("TANMATSU DEV ROOM", 160, 9, 12, P.WHITE, shadow=P.BLUE_VDARK)
    posters = [("GraceLoader", 30, 24, 62, 18), ("SynthEngine3D", 112, 22, 82, 18),
               ("Meshcore", 212, 24, 60, 18)]
    for name, x, y, w, h in posters:
        c.rect(x, y, w, h, P.DEVICE_WHITE)
        c.frame(x, y, w, h, P.DEVICE_DARK)
        c.center_text(name, x + w // 2, y + h // 2, 9, P.BLUE_VDARK)
    c.rect(112, 44, 40, 12, P.DEVICE_DARK)
    c.center_text("LORA 868 MHz", 132, 50, 7, P.TEXT_CYAN, path=A.FONT_MONO)
    # flip chart behind the middle of the room
    c.rect(88, 56, 26, 32, P.PAPER)
    c.frame(88, 56, 26, 32, P.PAPER_SHADOW)
    for i in range(4):
        c.hline(91, 62 + i * 6, 20, P.PAPER_SHADOW)
    c.vline(100, 88, 4, P.METAL_DARK)
    # coffee table between the people
    c.shadow(196, 90, 30, 4, P.CARPET_DARK)
    c.rect(198, 78, 26, 4, P.TABLE_TOP)
    c.rect(201, 82, 3, 12, P.TABLE_DARK)
    c.rect(219, 82, 3, 12, P.TABLE_DARK)
    c.rect(206, 72, 7, 6, P.DEVICE_WHITE)           # cup
    # power strip on the floor
    c.rect(4, 100, 24, 6, P.DEVICE_DARK)
    for i in range(3):
        c.rect(8 + i * 7, 102, 4, 2, P.LED_RED)


# --- screen 3: hall right -------------------------------------------------

@painter("hall_right")
def draw_hall_right(c):
    floor = layout.ROOMS["hall_right"]["floor_top"]
    c.wall(0, floor, P.WALL_MID, P.WALL_DARK, P.TABLE_DARK)
    c.carpet(floor)
    hall_openings(c, "hall_right", floor)
    cx, cy, cw, ch = layout.ROOMS["hall_right"]["objects"]["thecloud"]
    midx = cx + cw // 2
    # halo
    c.ellipse(cx - 8, cy - 4, cw + 16, ch + 12, P.CLOUD_DARK)
    c.ellipse(cx - 2, cy + 2, cw + 4, ch + 4, P.CLOUD_GREY)
    # the cloud itself
    for ex, ey, ew, eh in ((cx + 4, cy + 16, 58, 40), (cx + 30, cy + 2, 62, 48),
                           (cx + 62, cy + 14, 52, 38), (cx + 20, cy + 24, 78, 34)):
        c.ellipse(ex, ey, ew, eh, P.CLOUD_WHITE)
    for ex, ey, ew, eh in ((cx + 14, cy + 34, 34, 14), (cx + 62, cy + 36, 36, 12)):
        c.ellipse(ex, ey, ew, eh, P.CLOUD_GREY)
    for ex, ey, ew, eh in ((cx + 8, cy + 48, 22, 12), (cx + 40, cy + 52, 26, 12),
                           (cx + 78, cy + 48, 24, 12), (cx + 100, cy + 44, 18, 10)):
        c.ellipse(ex, ey, ew, eh, P.CLOUD_WHITE)
    c.ellipse(cx + 20, cy + 12, 78, 22, P.CLOUD_WHITE)
    c.center_text("TheCloud\u2122", midx, cy + 34, 12, P.BLUE_VDARK, shadow=P.CLOUD_GREY)
    c.rect(midx - 30, cy + 46, 60, 2, P.CLOUD_DARK)
    for i in range(5):
        c.rect(midx - 26 + i * 12, cy + 50 + (i % 2) * 4, 2, 2, P.CYAN)
    # connection point under the cloud
    c.shadow(120, floor - 1, 80, 4, P.CARPET_DARK)
    c.rect(130, floor - 8, 60, 8, P.TABLE_TOP)
    c.hline(130, floor - 1, 60, P.TABLE_DARK)
    c.rect(134, floor, 5, 14, P.TABLE_DARK)
    c.rect(181, floor, 5, 14, P.TABLE_DARK)
    c.box3d(138, floor - 20, 44, 12, P.DEVICE_DARK, P.DEVICE_WHITE, P.OUTLINE)
    c.rect(141, floor - 18, 26, 8, P.DEVICE_SCREEN)
    c.hline(143, floor - 15, 22, P.SCREEN_LIGHT)
    for i in range(3):
        c.rect(170, floor - 17 + i * 3, 3, 2, P.LED_GREEN)
    # cables from the cloud down into the box
    for i, off in enumerate((146, 158, 170, 182)):
        c.vline(off, cy + 60, floor - 20 - (cy + 60), P.CABLE)
        if i % 2:
            c.rect(off - 1, floor - 22, 3, 2, P.CABLE)
    c.sign(36, 56, 72, 13, "connection point", size=9, bg=P.DEVICE_DARK,
           fg=P.TEXT_CYAN, border=P.OUTLINE)
    c.hline(72, 69, 2, P.OUTLINE)
    c.rect(58, 72, 28, 12, P.DEVICE_DARK)
    c.frame(58, 72, 28, 12, P.OUTLINE)
    for i in range(3):
        c.rect(62 + i * 8, 76, 5, 4, P.SCREEN_BLUE)
    # server rack on the right
    c.shadow(252, 121, 56, 4, P.CARPET_DARK)
    c.box3d(254, 46, 52, 76, P.DEVICE_WHITE, P.NEAR_WHITE, P.DEVICE_DARK)
    for r in range(4):
        c.rect(258, 52 + r * 18, 44, 12, P.DEVICE_DARK)
        c.hline(260, 58 + r * 18, 30, P.DEVICE_SCREEN)
        c.rect(292, 54 + r * 18, 3, 2, P.LED_GREEN)
        c.rect(296, 54 + r * 18, 3, 2, P.LED_RED)
    # desk on the left
    c.shadow(12, 119, 60, 4, P.CARPET_DARK)
    c.rect(14, 92, 56, 6, P.TABLE_TOP)
    c.rect(18, 98, 5, 20, P.TABLE_DARK)
    c.rect(62, 98, 5, 20, P.TABLE_DARK)
    screen_box(c, 24, 74, 26, 18)
    board(c, 54, 84, 14, 8)


# --- cards ----------------------------------------------------------------

@painter("card_later")
def draw_card_later(c):
    c.fill(P.BLACK)
    for i in range(12):
        c.rect(0, i * 12, W, 6, P.DARK_FILL if i % 2 == 0 else P.OUTLINE)
    c.ellipse(60, 20, 200, 110, P.CARPET_DARK)
    c.ellipse(90, 40, 140, 70, P.DARK_FILL)


@painter("card_end")
def draw_card_end(c):
    c.fill(P.BLACK)
    c.rect(0, 0, W, 60, P.OUTLINE)
    c.rect(0, 60, W, 40, P.DARK_FILL)
    c.hline(0, 59, W, P.TABLE_DARK)
    c.hline(0, 99, W, P.TABLE_DARK)
    c.center_text("FighterChess", 160, 26, 24, P.TEXT_GOLD, shadow=P.TABLE_DARK)
    c.center_text("multiplayer 3D over LoRa", 160, 46, 10, P.TEXT_CYAN,
                  path=A.FONT_REG)
    c.center_text("published by Tanja Greenhorn", 160, 60, 9, P.CARD_DIM,
                  path=A.FONT_REG)
    # a knight chess piece as the logo, facing left
    c.rect(142, 110, 40, 4, P.TEXT_GOLD)
    c.rect(146, 106, 32, 4, P.TEXT_GOLD)
    c.poly([(150, 106), (148, 92), (142, 86), (146, 78), (158, 74),
            (170, 80), (176, 94), (178, 106)], P.TEXT_GOLD)
    c.poly([(152, 104), (152, 94), (148, 88), (152, 82), (160, 82),
            (164, 94), (164, 104)], P.TEXT_WARN)
    c.rect(163, 70, 5, 6, P.TEXT_GOLD)          # ear
    c.rect(172, 72, 5, 5, P.TEXT_GOLD)          # mane tuft
    c.rect(146, 84, 4, 3, P.BLACK)              # eye
    c.rect(143, 88, 3, 2, P.BLACK)              # nostril
    for i in range(3):                          # mane notch
        c.rect(174, 84 + i * 7, 4, 4, P.TEXT_WARN)
    c.center_text("Tanmatsu - GraceLoader - Meshcore - TheCloud(TM)", 160, 122, 8,
                  P.CARD_DIM, path=A.FONT_REG)
    c.center_text("thanks for playing", 160, 134, 9, P.CARD_COLOR, path=A.FONT_REG)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--room", choices=["all"] + sorted(ROOM_PAINTERS), default="all")
    ap.add_argument("--out-dir", default="graphics/rooms")
    ap.add_argument("--png", action="store_true", help="also write a PNG preview next to the BMP")
    args = ap.parse_args()

    names = sorted(ROOM_PAINTERS) if args.room == "all" else [args.room]
    for name in names:
        image = layout.ROOMS[name]["image"]
        c = A.Canvas(W, H)
        ROOM_PAINTERS[name](c)
        img = c.save(os.path.join(args.out_dir, image + ".bmp"))
        if args.png:
            img.convert("RGB").save(os.path.join(args.out_dir, image + ".png"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
