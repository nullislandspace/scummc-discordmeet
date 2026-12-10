"""Geometry of the discordmeet world.

Everything that has to agree between the drawn backdrop, the walkboxes and the
ScummC `object` declarations lives here.  `write_scenes_header()` emits
scenes.sch so the scripts use the very same numbers.
"""

W, H = 320, 144          # room image size (v6, virtual screen is 320x200)
VERB_TOP = 144           # first row of the verb panel

# Walkbox defaults used by tools/mkbox.py (mask 1, no flags, scale 255).
BOX_MASK = 1
BOX_SCALE = 255

# rect = (x, y, w, h); the hit box of an invisible background object.
ROOMS = {
    "outside": {
        "image": "outside",
        "floor_top": 104,
        "ego_start": (96, 126),
        "objects": {
            # door to the conference hall
            "door": (176, 36, 48, 68),
            # drink vending machine, left of the door
            "vend": (96, 34, 52, 70),
        },
        "boxes": [
            ((0, 104), (319, 104), (319, 143), (0, 143)),
        ],
    },
    "hall_left": {
        "image": "hall_left",
        "floor_top": 96,
        "ego_start": (30, 122),
        "objects": {
            "out_door": (6, 34, 40, 62),
            "atm": (54, 30, 44, 66),
            "table": (112, 66, 78, 38),
            "renze": (196, 96, 32, 40),      # hit box around the vendor
            "app_repo": (226, 14, 74, 90),
        },
        "boxes": [
            ((0, 96), (230, 96), (230, 143), (0, 143)),
            ((230, 104), (319, 104), (319, 143), (230, 143)),
        ],
    },
    "hall_mid": {
        "image": "hall_mid",
        "floor_top": 92,
        "ego_start": (24, 124),
        "objects": {
            "cavac": (28, 96, 36, 44),
            "cvjs": (146, 96, 34, 46),
            "annejan": (250, 96, 36, 44),
        },
        "boxes": [
            ((0, 92), (110, 92), (110, 143), (0, 143)),
            ((110, 92), (210, 92), (210, 143), (110, 143)),
            ((210, 92), (319, 92), (319, 143), (210, 143)),
        ],
    },
    "hall_right": {
        "image": "hall_right",
        "floor_top": 94,
        "ego_start": (26, 124),
        "objects": {
            "thecloud": (100, 14, 118, 66),
        },
        "boxes": [
            ((0, 94), (160, 94), (160, 143), (0, 143)),
            ((160, 94), (319, 94), (319, 143), (160, 143)),
        ],
    },
    "card_later": {
        # plain dark card: the script prints "Later that day." on top of it
        "image": "card_later",
        "floor_top": 0,
        "ego_start": (0, 0),
        "objects": {},
        "boxes": [],
    },
    "card_end": {
        # title card with the FighterChess logo baked in
        "image": "card_end",
        "floor_top": 0,
        "ego_start": (0, 0),
        "objects": {},
        "boxes": [],
    },
}

# Where the NPC actors stand (x, y = feet position in the room).
ACTORS = {
    "renze": ("hall_left", 210, 118),
    "cavac": ("hall_mid", 44, 120),
    "cvjs": ("hall_mid", 162, 124),
    "annejan": ("hall_mid", 266, 120),
}

# Actor -> hit box object that represents them to the sentence handler.
ACTOR_OBJECT = {
    "renze": "renze",
    "cavac": "cavac",
    "cvjs": "cvjs",
    "annejan": "annejan",
}

# Stand points for the clickable scenery hotspots (x, y).  They must lie on a
# walkbox, otherwise walkActorToObj() refuses and the ego never reaches the
# object.  `hs_x`/`hs_y` in ScummC are offsets from the object's x/y, so the
# header emits the difference.
HOTSPOTS = {
    "outside": {"vend": (122, 116)},
    "hall_left": {"atm": (70, 110), "table": (140, 116), "app_repo": (252, 124)},
    "hall_right": {"thecloud": (140, 112)},
}

# Room travel.  Every exit is a hotspot the scripts put on the room edge;
# walking Tanja into it starts the target room, where `enter` is the drop
# point and `go` the point she immediately walks to, so a transition feels
# like stepping through instead of being teleported.
#
#   rect        hit box (x, y, w, h) or the name of an object in ROOMS[room]
#   stand       where ego stands before the screen changes
#   to          target room key
#   enter_side  name of the exit in the *target* room she came through
#   art         False: the backdrop already draws this opening (real doors)
EXITS = {
    "outside": {
        "door": dict(rect="door", stand=(200, 126), to="hall_left",
                     enter_side="left", enter=(40, 120), go=(90, 124), art=False),
    },
    "hall_left": {
        "out": dict(rect="out_door", stand=(24, 122), to="outside",
                    enter_side="right", enter=(196, 126), go=(140, 126), art=False),
        "right": dict(rect=(303, 46, 16, 50), stand=(306, 130), to="hall_mid",
                      enter_side="left", enter=(14, 124), go=(56, 124)),
    },
    "hall_mid": {
        "left": dict(rect=(2, 46, 18, 46), stand=(12, 130), to="hall_left",
                     enter_side="right", enter=(300, 132), go=(262, 130)),
        "right": dict(rect=(300, 46, 18, 46), stand=(308, 130), to="hall_right",
                      enter_side="left", enter=(14, 126), go=(56, 126)),
    },
    "hall_right": {
        "left": dict(rect=(2, 46, 18, 48), stand=(12, 130), to="hall_mid",
                     enter_side="right", enter=(306, 126), go=(230, 130)),
    },
}


def exit_rect(room, side):
    """Hit box of an exit, resolving a string rect to that room's object."""
    rect = EXITS[room][side]["rect"]
    if isinstance(rect, str):
        return ROOMS[room]["objects"][rect]
    return rect


ROOM_ENUM = {
    "outside": "Outside",
    "hall_left": "HallLeft",
    "hall_mid": "HallMiddle",
    "hall_right": "HallRight",
    "card_later": "CutScene",
    "card_end": "EndRoom",
}


def write_scenes_header(path):
    """Emit scenes.sch: #defines for every hit box, box count and start pos."""
    out = [
        "// generated by tools/layout.py - do not edit by hand.",
        "#define SCREEN_W %d" % W,
        "#define SCREEN_H %d" % H,
        "#define VERB_TOP %d" % VERB_TOP,
        "",
    ]
    for room, data in ROOMS.items():
        name = ROOM_ENUM[room]
        prefix = name.upper()
        out.append("// %s" % name)
        out.append("#define %s_FLOOR %d" % (prefix, data["floor_top"]))
        out.append("#define %s_EGO_X %d" % (prefix, data["ego_start"][0]))
        out.append("#define %s_EGO_Y %d" % (prefix, data["ego_start"][1]))
        out.append("#define %s_BOXES %d" % (prefix, len(data["boxes"])))
        for obj, (x, y, w, h) in data["objects"].items():
            out.append("#define %s_%s_X %d" % (prefix, obj.upper(), x))
            out.append("#define %s_%s_Y %d" % (prefix, obj.upper(), y))
            out.append("#define %s_%s_W %d" % (prefix, obj.upper(), w))
            out.append("#define %s_%s_H %d" % (prefix, obj.upper(), h))
        out.append("")
    out.append("// room travel (tools/layout.py EXITS)")
    for room, exits in EXITS.items():
        prefix = ROOM_ENUM[room].upper()
        out.append("// %s" % ROOM_ENUM[room])
        for side, exit in exits.items():
            tag = "%s_%s" % (prefix, side.upper())
            x, y, w, h = exit_rect(room, side)
            if not isinstance(exit["rect"], str):
                out.append("#define %s_X %d" % (tag, x))
                out.append("#define %s_Y %d" % (tag, y))
                out.append("#define %s_W %d" % (tag, w))
                out.append("#define %s_H %d" % (tag, h))
            out.append("#define %s_HSX %d" % (tag, exit["stand"][0] - x))
            out.append("#define %s_HSY %d" % (tag, exit["stand"][1] - y))
        out.append("")

    out.append("// scenery hotspot stand points (tools/layout.py HOTSPOTS)")
    for room, spots in HOTSPOTS.items():
        out.append("// %s" % ROOM_ENUM[room])
        for obj, (sx, sy) in spots.items():
            x, y, w, h = ROOMS[room]["objects"][obj]
            out.append("#define %s_%s_HSX %d" % (ROOM_ENUM[room].upper(), obj.upper(), sx - x))
            out.append("#define %s_%s_HSY %d" % (ROOM_ENUM[room].upper(), obj.upper(), sy - y))
        out.append("")

    out.append("// drop points and first steps after a transition")
    for room, exits in EXITS.items():
        for side, exit in exits.items():
            target = ROOM_ENUM[exit["to"]].upper()
            enter = exit["enter_side"].upper()
            out.append("#define %s_ENTER_%s_X %d" % (target, enter, exit["enter"][0]))
            out.append("#define %s_ENTER_%s_Y %d" % (target, enter, exit["enter"][1]))
            out.append("#define %s_GO_%s_X %d" % (target, enter, exit["go"][0]))
            out.append("#define %s_GO_%s_Y %d" % (target, enter, exit["go"][1]))
    out.append("")
    for actor, (room, x, y) in ACTORS.items():
        out.append("#define %s_AT_X %d" % (actor.upper(), x))
        out.append("#define %s_AT_Y %d" % (actor.upper(), y))
    out.append("")

    # Interface and talk colours: the same names tools/palette.py uses while
    # drawing, so a script can never invent a colour the art does not have.
    import palette
    out.append("// interface colours (tools/palette.py)")
    for name in ("VERB_BACK", "VERB_COLOR", "VERB_HI", "VERB_DIM", "SNTC_COLOR",
                 "TALK_COLOR", "TEXT_SHADOW", "TEXT_CYAN", "TEXT_GREEN",
                 "CARD_COLOR", "CARD_DIM", "TEXT_GOLD", "TEXT_WARN", "WHITE",
                 "CURSOR_GREY"):
        define = name if name.endswith("COLOR") else "%s_COLOR" % name
        out.append("#define %s %d" % (define, getattr(palette, name)))
    out.append("")
    out.append("// actor palette blocks and talk colours")
    for name in palette.COSTUME_ORDER:
        lo, hi = palette.COSTUME_BLOCKS[name]
        out.append("#define %s_PAL_START %d" % (name.upper(), lo))
        out.append("#define %s_PAL_END %d" % (name.upper(), hi))
        role = "hair_hi" if name == "tanja" else "accent_hi"
        out.append("#define %s_COLOR %d"
                   % (name.upper(), lo + palette.ROLES.index(role)))
    out.append("")

    # The verb panel geometry lives in mkverbs.py; import it lazily so the
    # header always carries the same numbers the panel art was drawn with.
    import mkverbs
    out.extend(mkverbs.layout_lines())
    out.append("")
    with open(path, "w") as f:
        f.write("\n".join(out))
    print("%s: scene constants" % path)
