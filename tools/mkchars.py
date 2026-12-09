#!/usr/bin/env python3
"""Generate the costume frames of the five discordmeet characters.

Every character is drawn from one parametric figure (three body directions plus
an explicit mirrored west set, because ScummC has no automatic mirroring) and
saved as 32 colour BMPs whose pixel values are *local* costume indices 0..31.
`cost` copies those indices verbatim into the .cost file, and the matching
palette([..]) line in the .scost maps them onto the character's block in
tools/palette.py.

Frame names are what costumes/*.scost references with a glob:

    stand_<D>.bmp      walk_<D>_01..04.bmp     talk_<D>_01..03.bmp   D = S N E W
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PIL import Image

import mkart
import palette as P

FRAME_W, FRAME_H = 28, 46
ANCHOR_X, ANCHOR_Y = 14, 44        # feet row/col -> position = {-14,-44}
MAGENTA = P.MAGENTA

# Pose for one frame: swing = leg/arm phase, bob = body lift, mouth = 0..2,
# arm = raise the front arm slightly (used while talking).
STAND = dict(swing=0, bob=0, mouth=0, arm=0)
WALK = [dict(swing=1, bob=0, mouth=0, arm=0),
        dict(swing=0, bob=-1, mouth=0, arm=0),
        dict(swing=-1, bob=0, mouth=0, arm=0),
        dict(swing=0, bob=1, mouth=0, arm=0)]
TALK = [dict(swing=0, bob=0, mouth=1, arm=0),
        dict(swing=0, bob=0, mouth=0, arm=1),
        dict(swing=0, bob=0, mouth=2, arm=1)]

# What makes the five characters recognisable.  Colours always come from
# palette.COSTUMES, only these shape flags differ.
STYLES = {
    "tanja": dict(hair="ponytail", beard=None, glasses=False, headphones=False,
                  hood=True, trim="cuffs"),
    "renze": dict(hair="short", beard="full", glasses=False, headphones=False,
                  hood=False, trim="lanyard"),
    "cavac": dict(hair="thin", beard="full", glasses=True, headphones=False,
                  hood=False, trim="buttons"),
    "cvjs": dict(hair="short", beard=None, glasses=False, headphones=True,
                 hood=True, trim="print"),
    "annejan": dict(hair="short", beard="full", glasses=True, headphones=False,
                    hood=False, trim="print"),
}

CHARACTER_DIRS = ("S", "N", "E", "W")


class Costume:
    """Role name -> global palette index, so mkart.Canvas can draw this actor."""

    def __init__(self, name):
        self.name = name
        self.start, self.end = P.COSTUME_BLOCKS[name]

    def g(self, role):
        return self.start + P.ROLES.index(role)

    def canvas(self):
        cv = mkart.Canvas(FRAME_W, FRAME_H)
        cv.d.rectangle([0, 0, FRAME_W - 1, FRAME_H - 1], fill=MAGENTA)
        return cv


# --- face pieces ----------------------------------------------------------
def draw_mouth(cv, C, x, y, mouth):
    if mouth == 0:
        cv.hline(x - 2, y, 5, C.g("mouth"))
    elif mouth == 1:
        cv.rect(x - 2, y, 5, 1, C.g("outline"))
        cv.hline(x - 2, y + 1, 5, C.g("mouth"))
    else:
        cv.rect(x - 2, y, 5, 2, C.g("outline"))
        cv.hline(x - 2, y + 2, 5, C.g("mouth"))
        cv.vline(x - 2, y, 2, C.g("mouth"))
        cv.vline(x + 2, y, 2, C.g("mouth"))


def beard_front(cv, C, cx, y0):
    cv.rect(cx - 5, y0 + 8, 11, 6, C.g("hair_sh"))
    cv.rect(cx - 5, y0 + 8, 11, 1, C.g("hair"))
    cv.rect(cx - 3, y0 + 9, 7, 1, C.g("hair"))
    cv.vline(cx - 5, y0 + 8, 6, C.g("hair"))
    cv.vline(cx + 5, y0 + 8, 6, C.g("hair"))
    cv.rect(cx - 4, y0 + 12, 9, 2, C.g("hair_sh"))


def beard_side(cv, C, cx, y0):
    cv.rect(cx - 5, y0 + 7, 9, 7, C.g("hair_sh"))
    cv.rect(cx - 5, y0 + 7, 9, 1, C.g("hair"))
    cv.rect(cx + 1, y0 + 9, 4, 1, C.g("hair"))
    cv.vline(cx - 5, y0 + 7, 7, C.g("hair"))
    cv.rect(cx - 5, y0 + 13, 7, 1, C.g("hair_deep"))


def glasses_front(cv, C, cx, y0):
    cv.hline(cx - 5, y0 + 5, 11, C.g("metal"))
    cv.frame(cx - 5, y0 + 4, 5, 4, C.g("metal"))
    cv.frame(cx + 1, y0 + 4, 5, 4, C.g("metal"))


def glasses_side(cv, C, cx, y0):
    cv.hline(cx - 4, y0 + 5, 8, C.g("metal"))
    cv.frame(cx + 1, y0 + 4, 4, 4, C.g("metal"))


def headphones_side(cv, C, cx, y0):
    cv.rect(cx - 2, y0 - 1, 5, 2, C.g("metal"))
    cv.rect(cx - 3, y0 + 3, 4, 7, C.g("accent"))
    cv.rect(cx - 3, y0 + 3, 4, 1, C.g("accent_hi"))
    cv.vline(cx, y0 + 3, 7, C.g("accent_sh"))


def headphones_front(cv, C, cx, y0):
    cv.hline(cx - 4, y0, 9, C.g("metal"))
    cv.hline(cx - 4, y0 + 1, 9, C.g("outline"))
    cv.rect(cx - 7, y0 + 3, 3, 7, C.g("accent"))
    cv.rect(cx + 5, y0 + 3, 3, 7, C.g("accent"))
    cv.hline(cx - 7, y0 + 3, 3, C.g("accent_hi"))
    cv.hline(cx + 5, y0 + 3, 3, C.g("accent_hi"))


def ponytail_side(cv, C, cx, y0):
    """Tanja seen from the side: the tail swings out behind her."""
    cv.rect(cx - 8, y0 + 4, 4, 6, C.g("hair"))
    cv.rect(cx - 9, y0 + 8, 3, 6, C.g("hair"))
    cv.rect(cx - 9, y0 + 12, 2, 4, C.g("hair_sh"))
    cv.hline(cx - 8, y0 + 4, 4, C.g("hair_hi"))
    cv.vline(cx - 5, y0 + 4, 6, C.g("hair_sh"))
    cv.rect(cx - 6, y0 + 2, 3, 3, C.g("accent"))   # hair tie


def ponytail_back(cv, C, cx, y0):
    cv.rect(cx - 3, y0 + 5, 7, 6, C.g("hair"))
    cv.rect(cx - 2, y0 + 11, 5, 6, C.g("hair"))
    cv.rect(cx - 1, y0 + 17, 3, 4, C.g("hair_sh"))
    cv.vline(cx + 3, y0 + 5, 12, C.g("hair_sh"))
    cv.vline(cx - 2, y0 + 6, 10, C.g("hair_hi"))
    cv.rect(cx - 3, y0 + 4, 7, 2, C.g("accent"))


def ponytail_front(cv, C, cx, y0):
    """From the front a ponytail reads as hair gathered behind the shoulders."""
    cv.rect(cx - 7, y0 + 3, 2, 6, C.g("hair"))
    cv.rect(cx + 6, y0 + 3, 2, 6, C.g("hair"))
    cv.vline(cx - 7, y0 + 3, 6, C.g("hair_hi"))
    cv.vline(cx + 7, y0 + 3, 6, C.g("hair_sh"))


# --- body -----------------------------------------------------------------
def legs_front(cv, C, cx, pose):
    swing = pose["swing"]
    for x, lift in ((cx - 6 + swing, 1 if swing < 0 else 0),
                    (cx + 1 - swing, 1 if swing > 0 else 0)):
        cv.rect(x, 31, 5, 11 - lift, C.g("cloth2"))
        cv.vline(x, 31, 11 - lift, C.g("cloth2_hi"))
        cv.vline(x + 4, 31, 11 - lift, C.g("cloth2_sh"))
        sy = 42 - lift
        cv.rect(x - 1, sy, 7, 3, C.g("shoe"))
        cv.hline(x - 1, sy, 7, C.g("shoe_hi"))
        cv.hline(x - 1, sy + 2, 7, C.g("shoe_sh"))


def legs_back(cv, C, cx, pose):
    swing = pose["swing"]
    for x, lift in ((cx - 6 - swing, 1 if swing > 0 else 0),
                    (cx + 1 + swing, 1 if swing < 0 else 0)):
        cv.rect(x, 31, 5, 11 - lift, C.g("cloth2"))
        cv.vline(x, 31, 11 - lift, C.g("cloth2_sh"))
        cv.vline(x + 4, 31, 11 - lift, C.g("cloth2_hi"))
        sy = 42 - lift
        cv.rect(x - 1, sy, 7, 3, C.g("shoe"))
        cv.hline(x - 1, sy + 2, 7, C.g("shoe_sh"))


def legs_side(cv, C, cx, pose):
    """Near leg drawn last so it overlaps the far one."""
    swing = pose["swing"]
    far = cx - 5 - swing * 2
    near = cx - 1 + swing * 2
    for x, lift, role in ((far, 1 if swing > 0 else 0, "cloth2_sh"),
                          (near, 1 if swing < 0 else 0, "cloth2")):
        cv.rect(x, 31, 5, 11 - lift, C.g(role))
        cv.vline(x + 4, 31, 11 - lift, C.g("cloth2_deep"))
        sy = 42 - lift
        cv.rect(x - 2, sy, 8, 3, C.g("shoe" if role == "cloth2" else "shoe_sh"))
        cv.hline(x - 2, sy, 8, C.g("shoe_hi" if role == "cloth2" else "shoe"))
        cv.hline(x - 2, sy + 2, 8, C.g("shoe_sh"))


def torso_front(cv, C, cx, st, pose):
    bob = pose["bob"]
    cv.rect(cx - 7, 15 + bob, 15, 13, C.g("cloth"))
    cv.vline(cx - 7, 15 + bob, 13, C.g("cloth_hi"))
    cv.vline(cx + 7, 15 + bob, 13, C.g("cloth_sh"))
    cv.hline(cx - 7, 15 + bob, 15, C.g("cloth_hi"))
    # hips / trousers waistband
    cv.rect(cx - 6, 27, 13, 5, C.g("cloth2"))
    cv.hline(cx - 6, 27, 13, C.g("cloth2_deep"))
    if st["trim"] == "buttons":
        for y in (18, 21, 24):
            cv.rect(cx, y + bob, 1, 1, C.g("accent"))
    elif st["trim"] == "print":
        cv.rect(cx - 4, 18 + bob, 8, 5, C.g("accent"))
        cv.rect(cx - 3, 19 + bob, 6, 3, C.g("accent_hi"))
        cv.rect(cx - 2, 20 + bob, 2, 1, C.g("outline"))
    elif st["trim"] == "lanyard":
        cv.vline(cx - 3, 15 + bob, 3, C.g("accent"))
        cv.vline(cx + 3, 15 + bob, 3, C.g("accent"))
        cv.line(cx - 3, 18 + bob, cx, 22 + bob, C.g("accent"))
        cv.line(cx + 3, 18 + bob, cx, 22 + bob, C.g("accent"))
        cv.rect(cx - 1, 22 + bob, 3, 4, C.g("white"))
        cv.frame(cx - 1, 22 + bob, 3, 4, C.g("outline"))


def torso_back(cv, C, cx, st, pose):
    bob = pose["bob"]
    cv.rect(cx - 7, 15 + bob, 15, 13, C.g("cloth"))
    cv.vline(cx - 7, 15 + bob, 13, C.g("cloth_hi"))
    cv.vline(cx + 7, 15 + bob, 13, C.g("cloth_sh"))
    cv.vline(cx, 15 + bob, 13, C.g("cloth_sh"))
    cv.rect(cx - 6, 27, 13, 5, C.g("cloth2"))
    cv.hline(cx - 6, 27, 13, C.g("cloth2_deep"))
    if st["hood"]:
        cv.rect(cx - 5, 16 + bob, 11, 8, C.g("cloth_sh"))
        cv.rect(cx - 4, 17 + bob, 9, 6, C.g("cloth_deep"))
        cv.hline(cx - 4, 17 + bob, 9, C.g("cloth"))


def torso_side(cv, C, cx, st, pose):
    bob = pose["bob"]
    cv.rect(cx - 5, 15 + bob, 11, 13, C.g("cloth"))
    cv.vline(cx - 5, 15 + bob, 13, C.g("cloth_sh"))
    cv.hline(cx - 5, 15 + bob, 11, C.g("cloth_hi"))
    cv.rect(cx + 5, 15 + bob, 1, 13, C.g("cloth_hi"))
    cv.rect(cx - 5, 27, 11, 5, C.g("cloth2"))
    cv.hline(cx - 5, 27, 11, C.g("cloth2_deep"))
    cv.vline(cx - 5, 27, 5, C.g("cloth2_sh"))
    if st["trim"] == "print":
        cv.rect(cx - 1, 18 + bob, 5, 5, C.g("accent"))
        cv.rect(cx, 19 + bob, 3, 3, C.g("accent_hi"))
    elif st["trim"] == "lanyard":
        cv.vline(cx + 1, 15 + bob, 4, C.g("accent"))
        cv.rect(cx + 1, 19 + bob, 3, 4, C.g("white"))
        cv.frame(cx + 1, 19 + bob, 3, 4, C.g("outline"))
    if st["hood"]:
        cv.rect(cx - 7, 16 + bob, 4, 8, C.g("cloth_sh"))
        cv.rect(cx - 6, 17 + bob, 2, 6, C.g("cloth_deep"))


def arms_front(cv, C, cx, st, pose):
    bob, arm = pose["bob"], pose["arm"]
    swing = pose["swing"]
    for x, back in ((cx - 9, swing > 0), (cx + 8, swing < 0)):
        role = "cloth_sh" if back else "cloth_hi"
        hand_y = 28 + bob - (1 if back else 0) - arm
        cv.rect(x, 16 + bob, 2, 12, C.g(role))
        cv.rect(x, 16 + bob, 2, 1, C.g("cloth"))
        if st["trim"] == "cuffs":
            cv.hline(x, hand_y - 1, 2, C.g("accent"))
        cv.rect(x, hand_y, 2, 3, C.g("skin"))
        cv.hline(x, hand_y + 2, 2, C.g("skin_sh"))


def arms_back(cv, C, cx, pose):
    bob = pose["bob"]
    swing = pose["swing"]
    for x, back in ((cx - 9, swing < 0), (cx + 8, swing > 0)):
        role = "cloth" if back else "cloth_hi"
        cv.rect(x, 16 + bob, 2, 12, C.g(role))
        cv.rect(x, 28 + bob, 2, 3, C.g("skin_sh"))


def arms_side(cv, C, cx, st, pose):
    bob, arm = pose["bob"], pose["arm"]
    swing = pose["swing"]
    # far arm
    far_y = 28 + bob + (1 if swing < 0 else 0)
    cv.rect(cx - 7, 16 + bob, 3, 12, C.g("cloth_sh"))
    cv.rect(cx - 7, far_y, 3, 3, C.g("skin_sh"))
    # near arm
    near_y = 28 + bob - (1 if swing > 0 else 0) - arm
    cv.rect(cx + 2, 16 + bob, 4, 12, C.g("cloth_hi"))
    cv.rect(cx + 2, 16 + bob, 4, 1, C.g("cloth"))
    if st["trim"] == "cuffs":
        cv.hline(cx + 2, near_y - 1, 4, C.g("accent"))
    cv.rect(cx + 2, near_y, 4, 3, C.g("skin"))
    cv.hline(cx + 2, near_y + 2, 4, C.g("skin_sh"))
    cv.vline(cx + 5, near_y, 3, C.g("skin_sh"))


# --- heads ----------------------------------------------------------------
def head_front(cv, C, st, cx, y0, pose):
    cv.ellipse(cx - 5, y0, 11, 12, C.g("skin"))
    cv.rect(cx - 5, y0 + 5, 11, 7, C.g("skin"))
    cv.vline(cx + 5, y0 + 2, 9, C.g("skin_sh"))
    cv.hline(cx - 4, y0 + 11, 9, C.g("skin_sh"))
    cv.ellipse(cx - 6, y0 - 1, 13, 9, C.g("hair"))
    cv.rect(cx - 6, y0 + 1, 13, 4, C.g("hair"))
    cv.hline(cx - 4, y0 - 1, 9, C.g("hair_hi"))
    cv.vline(cx + 6, y0 + 1, 4, C.g("hair_sh"))
    if st["hair"] == "thin":
        cv.rect(cx - 6, y0 + 2, 1, 5, C.g("hair"))
        cv.rect(cx + 6, y0 + 2, 1, 5, C.g("hair"))
    if st["beard"]:
        beard_front(cv, C, cx, y0)
    cv.rect(cx - 2, y0 + 11, 4, 3, C.g("skin"))
    if not st["glasses"] and not st["headphones"]:
        cv.hline(cx - 4, y0 + 4, 2, C.g("hair_deep"))
        cv.hline(cx + 2, y0 + 4, 2, C.g("hair_deep"))
        cv.rect(cx - 4, y0 + 5, 2, 2, C.g("eye"))
        cv.rect(cx + 2, y0 + 5, 2, 2, C.g("eye"))
        cv.point(cx - 3, y0 + 5, C.g("white"))
        cv.point(cx + 3, y0 + 5, C.g("white"))
    elif st["glasses"]:
        cv.rect(cx - 4, y0 + 5, 2, 2, C.g("eye"))
        cv.rect(cx + 2, y0 + 5, 2, 2, C.g("eye"))
        glasses_front(cv, C, cx, y0)
    else:
        cv.hline(cx - 4, y0 + 4, 2, C.g("hair_deep"))
        cv.hline(cx + 2, y0 + 4, 2, C.g("hair_deep"))
        cv.rect(cx - 4, y0 + 5, 2, 2, C.g("eye"))
        cv.rect(cx + 2, y0 + 5, 2, 2, C.g("eye"))
        headphones_front(cv, C, cx, y0)
    if st["beard"]:
        beard_front(cv, C, cx, y0)
        cv.rect(cx - 4, y0 + 5, 2, 2, C.g("eye"))
        cv.rect(cx + 2, y0 + 5, 2, 2, C.g("eye"))
    cv.rect(cx, y0 + 7, 2, 2, C.g("skin_sh"))
    draw_mouth(cv, C, cx, y0 + 10, pose["mouth"])
    if st["headphones"]:
        headphones_front(cv, C, cx, y0)
    if st["hair"] == "ponytail":
        ponytail_front(cv, C, cx, y0)


def head_back(cv, C, st, cx, y0, pose):
    cv.ellipse(cx - 5, y0, 11, 12, C.g("hair"))
    cv.rect(cx - 5, y0 + 5, 11, 7, C.g("hair"))
    cv.hline(cx - 4, y0 - 0, 9, C.g("hair_hi"))
    cv.vline(cx + 5, y0 + 2, 9, C.g("hair_sh"))
    cv.hline(cx - 5, y0 + 11, 11, C.g("hair_deep"))
    if st["beard"]:
        cv.rect(cx - 6, y0 + 6, 1, 5, C.g("hair_sh"))
        cv.rect(cx + 6, y0 + 6, 1, 5, C.g("hair_sh"))
    if st["hair"] == "ponytail":
        ponytail_back(cv, C, cx, y0)
    if st["headphones"]:
        cv.hline(cx - 4, y0 + 1, 9, C.g("metal"))
        cv.rect(cx - 7, y0 + 3, 3, 7, C.g("accent"))
        cv.rect(cx + 5, y0 + 3, 3, 7, C.g("accent"))
    elif st["glasses"]:
        cv.vline(cx - 6, y0 + 5, 4, C.g("metal"))
        cv.vline(cx + 6, y0 + 5, 4, C.g("metal"))


def head_side(cv, C, st, cx, y0, pose):
    cv.ellipse(cx - 4, y0, 9, 12, C.g("skin"))
    cv.rect(cx - 4, y0 + 5, 9, 7, C.g("skin"))
    cv.ellipse(cx - 6, y0 - 1, 9, 9, C.g("hair"))
    cv.rect(cx - 6, y0 + 1, 7, 7, C.g("hair"))
    cv.hline(cx - 4, y0 - 1, 5, C.g("hair_hi"))
    cv.vline(cx - 6, y0 + 3, 5, C.g("hair_sh"))
    if st["hair"] == "ponytail":
        ponytail_side(cv, C, cx, y0)
    cv.rect(cx + 5, y0 + 6, 2, 3, C.g("skin"))
    cv.hline(cx + 5, y0 + 8, 2, C.g("skin_sh"))
    if st["beard"]:
        beard_side(cv, C, cx, y0)
    else:
        cv.rect(cx - 4, y0 + 11, 5, 3, C.g("skin"))
    cv.hline(cx + 2, y0 + 4, 2, C.g("hair_deep"))
    cv.rect(cx + 2, y0 + 5, 2, 2, C.g("eye"))
    cv.point(cx + 3, y0 + 5, C.g("white"))
    if st["glasses"]:
        glasses_side(cv, C, cx, y0)
    if st["headphones"]:
        headphones_side(cv, C, cx, y0)
    draw_mouth(cv, C, cx + 2, y0 + 10, pose["mouth"])
    if st["beard"]:
        cv.rect(cx + 1, y0 + 9, 4, 1, C.g("hair"))
        draw_mouth(cv, C, cx + 2, y0 + 10, pose["mouth"])


# --- frames ---------------------------------------------------------------
def draw_frame(C, st, direction, pose):
    cv = C.canvas()
    cx = 14
    y0 = 3 + pose["bob"]
    if direction == "S":
        legs_front(cv, C, cx, pose)
        torso_front(cv, C, cx, st, pose)
        arms_front(cv, C, cx, st, pose)
        cv.rect(cx - 2, 13 + pose["bob"], 4, 3, C.g("skin_sh"))
        if st["hood"]:
            cv.rect(cx - 5, 14, 11, 3, C.g("cloth_hi"))
            cv.rect(cx - 4, 15, 9, 2, C.g("cloth"))
        head_front(cv, C, st, cx, y0, pose)
        if st["hood"]:
            cv.vline(cx - 3, 18 + pose["bob"], 5, C.g("white"))
            cv.vline(cx + 3, 18 + pose["bob"], 5, C.g("white"))
    elif direction == "N":
        legs_back(cv, C, cx, pose)
        torso_back(cv, C, cx, st, pose)
        arms_back(cv, C, cx, pose)
        cv.rect(cx - 2, 13 + pose["bob"], 4, 3, C.g("skin_sh"))
        head_back(cv, C, st, cx, y0, pose)
    else:
        legs_side(cv, C, cx, pose)
        torso_side(cv, C, cx, st, pose)
        arms_side(cv, C, cx, st, pose)
        cv.rect(cx - 2, 13 + pose["bob"], 4, 3, C.g("skin_sh"))
        if st["hood"]:
            cv.rect(cx - 3, 14, 6, 3, C.g("cloth_hi"))
        head_side(cv, C, st, cx, y0, pose)
    return cv.img


def mirror(img):
    return img.transpose(Image.FLIP_LEFT_RIGHT)


def used_indices(frame):
    seen = set()
    px = frame.load()
    for y in range(frame.height):
        for x in range(frame.width):
            seen.add(px[x, y])
    return sorted(seen)


def generate(name, out_dir):
    C = Costume(name)
    st = STYLES[name]
    frames_dir = os.path.join(out_dir, name, "frames")
    os.makedirs(frames_dir, exist_ok=True)
    made = []

    def save(pose, direction, path):
        img = draw_frame(C, st, direction, pose)
        if direction == "W":
            img = mirror(img)
        frame = P.from_rgb_to_costume(img, name)
        P.costume_save(frame, path)
        made.append((os.path.basename(path), frame))

    for d in CHARACTER_DIRS:
        save(STAND, d, os.path.join(frames_dir, "stand_%s.bmp" % d))
    for i, pose in enumerate(WALK):
        for d in CHARACTER_DIRS:
            save(pose, d, os.path.join(frames_dir, "walk_%s_%02d.bmp" % (d, i + 1)))
    for i, pose in enumerate(TALK):
        for d in CHARACTER_DIRS:
            save(pose, d, os.path.join(frames_dir, "talk_%s_%02d.bmp" % (d, i + 1)))

    write_sheet(name, made, os.path.join(out_dir, name, "sheet.png"))

    print("%s: %d frames -> %s" % (name, len(made), frames_dir))
    print("   palette slots used: %s" % used_indices(made[0][1]))
    return made


def write_sheet(name, made, path, cols=8):
    """Contact sheet for QA: every frame, transparent slots left empty.

    Frames are ordered stand S N E W, then the four walk poses per direction,
    then the three talk poses per direction, exactly like the .scost blocks.
    """
    from PIL import ImageDraw
    rows = (len(made) + cols - 1) // cols
    pad, label_h = 6, 11
    w = cols * (FRAME_W + pad) + pad
    h = rows * (FRAME_H + label_h + pad) + pad
    sheet = Image.new("RGBA", (w, h), (28, 32, 40, 255))
    draw = ImageDraw.Draw(sheet)
    pal = P.costume_rgb(name)
    draw.text((pad, 1), "%s  frame %dx%d  anchor (%d,%d)"
              % (name, FRAME_W, FRAME_H, ANCHOR_X, ANCHOR_Y),
              fill=(235, 240, 248, 255))
    for i, (label, frame) in enumerate(made):
        rgba = Image.new("RGBA", (FRAME_W, FRAME_H), (0, 0, 0, 0))
        src, dst = frame.load(), rgba.load()
        for y in range(FRAME_H):
            for x in range(FRAME_W):
                idx = src[x, y]
                if idx in (0, 31):
                    continue
                dst[x, y] = pal[idx] + (255,)
        x0 = pad + (i % cols) * (FRAME_W + pad)
        y0 = pad + 12 + (i // cols) * (FRAME_H + label_h + pad)
        sheet.paste(rgba, (x0, y0), rgba)
        draw.rectangle([x0, y0, x0 + FRAME_W - 1, y0 + FRAME_H - 1],
                       outline=(70, 78, 92, 255))
        draw.text((x0, y0 + FRAME_H + 1), label[:-4], fill=(190, 200, 214, 255))
    sheet.save(path)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--char", default="all",
                    help="one of %s or 'all'" % ", ".join(P.COSTUME_ORDER))
    ap.add_argument("--out-dir", default=os.path.join(here, "..", "graphics", "chars"))
    args = ap.parse_args()
    names = P.COSTUME_ORDER if args.char == "all" else (args.char,)
    assert all(n in P.COSTUME_ORDER for n in names), "unknown character %s" % (names,)
    for name in names:
        generate(name, os.path.abspath(args.out_dir))


if __name__ == "__main__":
    main()
