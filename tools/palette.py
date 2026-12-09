"""The single 256 colour palette used by every discordmeet asset.

Rule: the palette *index* is the semantic id.  Room backdrops, prop sprites,
inventory icons and charset bitmaps all store pixels as indices into this very
table, because the SCUMM v6 resources in the game share one palette.

Layout
  0   .. 79   environment / props
  80  .. 95   verbs, sentence line, talk text, cards
  96  .. 127  Tanja costume block    (palette([96-127]))
  128 .. 159  Renze costume block    (palette([128-159]))
  160 .. 191  Cavac costume block    (palette([160-191]))
  192 .. 223  CVJS costume block     (palette([192-223]))
  224 .. 255  Annejan costume block  (palette([224-255]))

See ROLES/COSTUMES at the bottom of this file: each costume block uses the
same 32 role slots, so the character generators can share one drawing routine.

Index 255 is magenta: ScummC treats the *last* palette entry of an image as its
transparent colour (scc_img.c: img->trans = img->ncol-1), so sprites and icons
must keep index 255 free and magenta.  Costume frames use index 0 as the
transparent colour instead (the first entry of the costume palette).
"""

from PIL import Image

MAGENTA = (255, 0, 255)

PAL = [
    # --- 0..79: environment, props, furniture -----------------------------
    (0, 0, 0),          # 0   BLACK
    (24, 26, 32),       # 1   OUTLINE
    (44, 48, 56),       # 2   GREY_VDARK
    (70, 76, 86),       # 3   GREY_DARK
    (104, 112, 124),    # 4   GREY_MID
    (140, 148, 160),    # 5   GREY
    (178, 186, 196),    # 6   GREY_LIGHT
    (212, 218, 226),    # 7   GREY_PALE
    (240, 244, 248),    # 8   NEAR_WHITE
    (48, 36, 28),       # 9   BROWN_VDARK
    (92, 64, 40),       # 10  BROWN_DARK
    (132, 94, 58),      # 11  WOOD
    (172, 132, 88),     # 12  WOOD_LIGHT
    (206, 176, 124),    # 13  TAN
    (24, 64, 40),       # 14  GREEN_VDARK
    (44, 104, 64),      # 15  GREEN
    (86, 146, 96),      # 16  GREEN_LIGHT
    (18, 32, 64),       # 17  BLUE_VDARK
    (40, 72, 124),      # 18  BLUE
    (96, 132, 188),     # 19  BLUE_MID
    (152, 184, 224),    # 20  BLUE_LIGHT
    (168, 44, 44),      # 21  RED
    (108, 28, 28),      # 22  RED_DARK
    (212, 124, 52),     # 23  ORANGE
    (226, 206, 96),     # 24  YELLOW
    (112, 150, 196),    # 25  SKY
    (150, 182, 220),    # 26  SKY_LIGHT
    (124, 124, 120),    # 27  CONCRETE
    (156, 156, 150),    # 28  CONCRETE_LIGHT
    (92, 92, 88),       # 29  CONCRETE_DARK
    (96, 58, 58),       # 30  CARPET
    (128, 84, 84),      # 31  CARPET_LIGHT
    (32, 40, 48),       # 32  CARPET_DARK
    (198, 186, 160),    # 33  WALL_CREAM
    (168, 154, 128),    # 34  WALL_MID
    (126, 114, 92),     # 35  WALL_DARK
    (56, 60, 68),       # 36  METAL_DARK
    (94, 100, 110),     # 37  METAL
    (146, 152, 162),    # 38  METAL_LIGHT
    (12, 16, 24),       # 39  SCREEN_OFF
    (28, 56, 96),       # 40  SCREEN_BLUE
    (74, 124, 176),     # 41  SCREEN_LIGHT
    (86, 196, 214),     # 42  CYAN
    (226, 232, 240),    # 43  CLOUD_WHITE
    (190, 200, 214),    # 44  CLOUD_GREY
    (150, 162, 180),    # 45  CLOUD_DARK
    (36, 40, 48),       # 46  SHADOW
    (28, 58, 34),       # 47  HEDGE_DARK
    (48, 92, 52),       # 48  HEDGE
    (200, 64, 56),      # 49  SIGN_RED
    (140, 40, 36),      # 50  SIGN_RED_DARK
    (44, 96, 64),       # 51  BOTTLE_GREEN
    (86, 140, 96),      # 52  BOTTLE_LIGHT
    (196, 140, 52),     # 53  BEER_AMBER
    (120, 180, 96),     # 54  ALM_GREEN
    (236, 236, 228),    # 55  LABEL_WHITE
    (196, 72, 64),      # 56  LABEL_RED
    (40, 44, 52),       # 57  TABLE_DARK
    (76, 82, 94),       # 58  TABLE_TOP
    (60, 64, 72),       # 59  CABLE
    (86, 220, 110),     # 60  LED_GREEN
    (230, 86, 72),      # 61  LED_RED
    (64, 68, 76),       # 62  DARK_FILL
    (232, 228, 214),    # 63  PAPER
    (196, 192, 178),    # 64  PAPER_SHADOW
    (48, 52, 60),       # 65  KEYBED
    (120, 126, 136),    # 66  KEY
    (66, 72, 84),       # 67  LAPTOP_CASE
    (30, 40, 58),       # 68  LAPTOP_SCREEN
    (52, 110, 72),      # 69  PCB_GREEN
    (166, 172, 182),    # 70  SILVER
    (232, 236, 240),    # 71  DEVICE_WHITE
    (110, 116, 126),    # 72  DEVICE_DARK
    (36, 90, 120),      # 73  DEVICE_SCREEN
    (150, 110, 68),     # 74  CRATE
    (46, 86, 140),      # 75  BANNER
    (86, 126, 180),     # 76  BANNER_LIGHT
    (68, 46, 30),       # 77  WOOD_DARK
    (116, 80, 50),      # 78  SHELF
    (178, 86, 72),      # 79  BOOK_RED
    (72, 96, 152),      # 80  BOOK_BLUE  (also used by props)
    # --- 81..95: interface and text ---------------------------------------
    (24, 32, 52),       # 81  VERB_BACK
    (158, 170, 190),    # 82  VERB_COLOR
    (246, 250, 254),    # 83  VERB_HI
    (86, 96, 116),      # 84  VERB_DIM
    (214, 222, 236),    # 85  SNTC_COLOR
    (244, 248, 252),    # 86  TALK_COLOR
    (60, 66, 78),       # 87  TEXT_SHADOW
    (120, 214, 232),    # 88  TEXT_CYAN
    (200, 232, 192),    # 89  TEXT_GREEN
    (236, 240, 246),    # 90  CARD_COLOR
    (120, 130, 146),    # 91  CARD_DIM
    (240, 200, 90),     # 92  TEXT_GOLD
    (238, 120, 96),     # 93  TEXT_WARN
    (255, 255, 255),    # 94  WHITE
    (196, 206, 220),    # 95  CURSOR_GREY
]


# --- costume blocks -------------------------------------------------------
#
# Every character owns one 32 entry block.  Costume frame BMPs store *local*
# indices 0..31; the "cost" tool maps them onto the global indices named by
# palette([96-127]) in the .scost file.  SCUMM looks costume colours up in the
# current room palette, so every room/panel backdrop must carry these very
# colours at these very indices (openquest does exactly that).  That is why the
# blocks are plain data here rather than something mkchars.py invents at draw
# time.
#
# Role layout (local index -> role name), the same for all five characters so
# the drawing code can stay generic.

ROLES = (
    "trans",                               #  0  transparent, never drawn
    "skin", "skin_hi", "skin_sh", "skin_deep",
    "hair", "hair_hi", "hair_sh", "hair_deep",
    "cloth", "cloth_hi", "cloth_sh", "cloth_deep",
    "cloth2", "cloth2_hi", "cloth2_sh", "cloth2_deep",
    "accent", "accent_hi", "accent_sh",
    "white", "grey", "grey_sh",
    "eye", "mouth",
    "shoe", "shoe_hi", "shoe_sh",
    "metal", "outline", "dark",
    "spare",                               # 31  transparent, never drawn
)

R_TRANSPARENT, R_SKIN, R_SKIN_HI, R_SKIN_SH, R_SKIN_DEEP = 0, 1, 2, 3, 4
R_HAIR, R_HAIR_HI, R_HAIR_SH, R_HAIR_DEEP = 5, 6, 7, 8
R_CLOTH, R_CLOTH_HI, R_CLOTH_SH, R_CLOTH_DEEP = 9, 10, 11, 12
R_CLOTH2, R_CLOTH2_HI, R_CLOTH2_SH, R_CLOTH2_DEEP = 13, 14, 15, 16
R_ACCENT, R_ACCENT_HI, R_ACCENT_SH = 17, 18, 19
R_WHITE, R_GREY, R_GREY_SH = 20, 21, 22
R_EYE, R_MOUTH = 23, 24
R_SHOE, R_SHOE_HI, R_SHOE_SH = 25, 26, 27
R_METAL, R_OUTLINE, R_DARK, R_SPARE = 28, 29, 30, 31

COSTUME_ORDER = ("tanja", "renze", "cavac", "cvjs", "annejan")

# Who is who, for the header of each generated costumes/<name>.scost.
COSTUME_LABELS = {
    "tanja": "Tanja Greenhorn (ego): blonde ponytail, green hoodie, jeans",
    "renze": "Renze (Tanmatsu vendor): dark beard, navy vest, red lanyard",
    "cavac": "Cavac (retired developer): white hair and beard, glasses, "
             "beige cardigan",
    "cvjs": "CVJS (young developer): blonde, blue hoodie, orange headphones",
    "annejan": "Annejan (veteran developer): brown beard, glasses, dark "
               "printed T-shirt",
}

COSTUMES = {
    "tanja": {
        "skin": (238, 186, 146), "skin_hi": (252, 214, 178),
        "skin_sh": (206, 150, 112), "skin_deep": (168, 112, 80),
        "hair": (226, 190, 96), "hair_hi": (246, 220, 140),
        "hair_sh": (184, 148, 64), "hair_deep": (140, 110, 44),
        "cloth": (62, 124, 74), "cloth_hi": (104, 164, 112),
        "cloth_sh": (38, 86, 50), "cloth_deep": (24, 56, 34),
        "cloth2": (58, 80, 120), "cloth2_hi": (94, 118, 160),
        "cloth2_sh": (38, 54, 84), "cloth2_deep": (24, 36, 58),
        "accent": (238, 242, 246), "accent_hi": (252, 252, 252),
        "accent_sh": (196, 204, 214),
        "white": (250, 250, 250), "grey": (176, 184, 194),
        "grey_sh": (128, 136, 148),
        "eye": (36, 54, 88), "mouth": (190, 96, 92),
        "shoe": (118, 80, 48), "shoe_hi": (156, 112, 72),
        "shoe_sh": (82, 52, 30),
        "metal": (168, 176, 188), "outline": (20, 24, 28),
        "dark": (30, 34, 40),
    },
    "renze": {
        "skin": (226, 170, 130), "skin_hi": (244, 200, 164),
        "skin_sh": (192, 136, 100), "skin_deep": (154, 104, 74),
        "hair": (58, 48, 42), "hair_hi": (92, 76, 64),
        "hair_sh": (36, 30, 26), "hair_deep": (22, 18, 16),
        "cloth": (56, 64, 92), "cloth_hi": (92, 102, 134),
        "cloth_sh": (34, 40, 60), "cloth_deep": (22, 26, 40),
        "cloth2": (212, 204, 188), "cloth2_hi": (238, 232, 220),
        "cloth2_sh": (172, 164, 150), "cloth2_deep": (132, 124, 112),
        "accent": (196, 66, 58), "accent_hi": (226, 104, 96),
        "accent_sh": (140, 40, 36),
        "white": (246, 246, 246), "grey": (166, 172, 182),
        "grey_sh": (118, 124, 134),
        "eye": (30, 34, 40), "mouth": (166, 86, 80),
        "shoe": (46, 42, 40), "shoe_hi": (78, 72, 68),
        "shoe_sh": (28, 26, 24),
        "metal": (178, 186, 196), "outline": (16, 18, 22),
        "dark": (28, 30, 36),
    },
    "cavac": {
        "skin": (236, 190, 158), "skin_hi": (250, 218, 188),
        "skin_sh": (202, 152, 118), "skin_deep": (164, 116, 86),
        "hair": (222, 224, 226), "hair_hi": (244, 246, 248),
        "hair_sh": (184, 188, 194), "hair_deep": (146, 152, 160),
        "cloth": (196, 170, 120), "cloth_hi": (226, 204, 160),
        "cloth_sh": (156, 132, 88), "cloth_deep": (118, 98, 62),
        "cloth2": (108, 102, 92), "cloth2_hi": (146, 140, 128),
        "cloth2_sh": (76, 72, 64), "cloth2_deep": (52, 50, 44),
        "accent": (214, 168, 60), "accent_hi": (240, 200, 110),
        "accent_sh": (160, 116, 36),
        "white": (252, 252, 252), "grey": (178, 184, 192),
        "grey_sh": (130, 136, 144),
        "eye": (44, 52, 66), "mouth": (178, 92, 88),
        "shoe": (86, 60, 40), "shoe_hi": (122, 92, 64),
        "shoe_sh": (58, 40, 26),
        "metal": (206, 212, 220), "outline": (22, 24, 28),
        "dark": (34, 36, 42),
    },
    "cvjs": {
        "skin": (240, 192, 152), "skin_hi": (252, 220, 186),
        "skin_sh": (208, 156, 116), "skin_deep": (170, 116, 84),
        "hair": (238, 214, 124), "hair_hi": (252, 236, 172),
        "hair_sh": (198, 170, 74), "hair_deep": (152, 128, 48),
        "cloth": (52, 94, 150), "cloth_hi": (92, 134, 192),
        "cloth_sh": (32, 64, 106), "cloth_deep": (20, 42, 72),
        "cloth2": (92, 104, 124), "cloth2_hi": (130, 142, 162),
        "cloth2_sh": (62, 72, 88), "cloth2_deep": (42, 50, 62),
        "accent": (224, 124, 48), "accent_hi": (246, 164, 96),
        "accent_sh": (166, 84, 28),
        "white": (248, 248, 248), "grey": (172, 180, 190),
        "grey_sh": (124, 132, 142),
        "eye": (34, 44, 60), "mouth": (192, 100, 96),
        "shoe": (40, 44, 52), "shoe_hi": (78, 84, 94),
        "shoe_sh": (24, 26, 32),
        "metal": (162, 170, 182), "outline": (18, 20, 26),
        "dark": (28, 32, 38),
    },
    "annejan": {
        "skin": (230, 180, 142), "skin_hi": (248, 212, 176),
        "skin_sh": (198, 146, 110), "skin_deep": (160, 110, 80),
        "hair": (128, 88, 48), "hair_hi": (166, 122, 74),
        "hair_sh": (94, 62, 32), "hair_deep": (66, 44, 22),
        "cloth": (52, 58, 70), "cloth_hi": (88, 96, 112),
        "cloth_sh": (34, 38, 48), "cloth_deep": (22, 26, 32),
        "cloth2": (150, 132, 96), "cloth2_hi": (186, 168, 130),
        "cloth2_sh": (112, 96, 64), "cloth2_deep": (80, 68, 44),
        "accent": (56, 158, 150), "accent_hi": (104, 196, 188),
        "accent_sh": (32, 108, 102),
        "white": (246, 248, 250), "grey": (170, 178, 188),
        "grey_sh": (122, 130, 140),
        "eye": (32, 40, 54), "mouth": (176, 90, 86),
        "shoe": (96, 66, 42), "shoe_hi": (132, 98, 66),
        "shoe_sh": (64, 44, 26),
        "metal": (200, 208, 216), "outline": (20, 22, 26),
        "dark": (32, 34, 40),
    },
}


def _fill_block(colors):
    """Role dict -> exactly 32 palette entries.

    Slots 0 and 31 are magenta.  Slot 0 is the colour "cost" treats as the
    costume transparency (scc_cost.c: trans = cost->pal[0]); slot 31 exists so
    that the last entry of a costume block is also the last entry of the global
    palette, which is where "scc" derives sprite transparency (img->trans =
    ncol-1).  Costumes must simply never draw role "spare".
    """
    out = [MAGENTA]
    for role in ROLES[1:-1]:
        out.append(colors[role])
    out.append(MAGENTA)
    assert len(out) == 32
    assert len(set(out[1:-1])) == 30, "a costume block must not repeat a colour"
    return out


COSTUME_BLOCKS = {name: (96 + 32 * i, 96 + 32 * i + 31)
                  for i, name in enumerate(COSTUME_ORDER)}
COSTUME_PALS = {name: _fill_block(colors) for name, colors in COSTUMES.items()}

# Costume blocks 96..255, laid out in COSTUME_ORDER.
PAL = PAL + [rgb for name in COSTUME_ORDER for rgb in COSTUME_PALS[name]]




BLACK = 0
OUTLINE = 1
GREY_VDARK = 2
GREY_DARK = 3
GREY_MID = 4
GREY = 5
GREY_LIGHT = 6
GREY_PALE = 7
NEAR_WHITE = 8
BROWN_VDARK = 9
BROWN_DARK = 10
WOOD = 11
WOOD_LIGHT = 12
TAN = 13
GREEN_VDARK = 14
GREEN = 15
GREEN_LIGHT = 16
BLUE_VDARK = 17
BLUE = 18
BLUE_MID = 19
BLUE_LIGHT = 20
RED = 21
RED_DARK = 22
ORANGE = 23
YELLOW = 24
SKY = 25
SKY_LIGHT = 26
CONCRETE = 27
CONCRETE_LIGHT = 28
CONCRETE_DARK = 29
CARPET = 30
CARPET_LIGHT = 31
CARPET_DARK = 32
WALL_CREAM = 33
WALL_MID = 34
WALL_DARK = 35
METAL_DARK = 36
METAL = 37
METAL_LIGHT = 38
SCREEN_OFF = 39
SCREEN_BLUE = 40
SCREEN_LIGHT = 41
CYAN = 42
CLOUD_WHITE = 43
CLOUD_GREY = 44
CLOUD_DARK = 45
SHADOW = 46
HEDGE_DARK = 47
HEDGE = 48
SIGN_RED = 49
SIGN_RED_DARK = 50
BOTTLE_GREEN = 51
BOTTLE_LIGHT = 52
BEER_AMBER = 53
ALM_GREEN = 54
LABEL_WHITE = 55
LABEL_RED = 56
TABLE_DARK = 57
TABLE_TOP = 58
CABLE = 59
LED_GREEN = 60
LED_RED = 61
DARK_FILL = 62
PAPER = 63
PAPER_SHADOW = 64
KEYBED = 65
KEY = 66
LAPTOP_CASE = 67
LAPTOP_SCREEN = 68
PCB_GREEN = 69
SILVER = 70
DEVICE_WHITE = 71
DEVICE_DARK = 72
DEVICE_SCREEN = 73
CRATE = 74
BANNER = 75
BANNER_LIGHT = 76
WOOD_DARK = 77
SHELF = 78
BOOK_RED = 79
BOOK_BLUE = 80
VERB_BACK = 81
VERB_COLOR = 82
VERB_HI = 83
VERB_DIM = 84
SNTC_COLOR = 85
TALK_COLOR = 86
TEXT_SHADOW = 87
TEXT_CYAN = 88
TEXT_GREEN = 89
CARD_COLOR = 90
CARD_DIM = 91
TEXT_GOLD = 92
TEXT_WARN = 93
WHITE = 94
CURSOR_GREY = 95
TRANSPARENT = 255


def palette_image():
    """A PIL 8 bit image carrying PAL, usable as the quantisation source."""
    img = Image.new("P", (16, 16))
    flat = []
    for i in range(256):
        flat.extend(PAL[i])
    img.putpalette(flat)
    return img


# Backdrops, panels, props and icons may only use 0..CURSOR_GREY.  96..255
# belong to the actor costumes: SCUMM draws actors over the room with the very
# same palette, so a backdrop pixel in a costume block would be a colour the
# actors "own" and would shift whenever a costume is re-tuned.
SAVE_LIMIT = CURSOR_GREY

_nearest_cache = {}


def quantize(rgb_img, limit=SAVE_LIMIT):
    """Map an RGB image onto PAL with no dithering (byte-for-byte repeatable).

    Only entries 0..SAVE_LIMIT are candidates; the costume blocks are never
    chosen, so room art and costume art cannot collide.
    """
    src = rgb_img.convert("RGB")
    out = Image.new("P", src.size)
    src_px, out_px = src.load(), out.load()
    for y in range(src.height):
        for x in range(src.width):
            out_px[x, y] = nearest_index(src_px[x, y], limit)
    out.putpalette([c for rgb in PAL for c in rgb])
    return out


def save_indexed(img, path, comment=""):
    """Save an already indexed image untouched (palette must be PAL).

    The BMP must carry exactly 256 palette entries: `scc` reads clrused as the
    colour count, so the header has to say 256 and the data offset stays at
    14 + 40 + 4 * 256 = 1078.
    """
    img = img.convert("P")
    used = sorted(set(img.getdata()))
    if used and used[-1] > SAVE_LIMIT:
        raise ValueError("%s: uses palette indices %s, backdrops stop at %d "
                         "(the rest belongs to the costumes)"
                         % (path_hint(img), used[used.index(SAVE_LIMIT + 1):],
                            SAVE_LIMIT))
    img.putpalette([c for rgb in PAL for c in rgb])
    img.save(path, "BMP", palettesize=256)
    if comment:
        print("%s: %dx%d %s" % (path, img.width, img.height, comment))


def nearest_index(rgb, limit=SAVE_LIMIT):
    """Nearest palette entry for one colour, only looking at 0..limit.

    The candidate set never includes the magenta costume placeholders, so a
    colour can never quietly turn into a transparent index.  Memoized: a
    backdrop only ever contains a few dozen distinct colours.
    """
    key = (rgb, limit)
    cached = _nearest_cache.get(key)
    if cached is not None:
        return cached
    best, best_d = 0, None
    for i in range(limit + 1):
        r, g, b = PAL[i]
        d = (r - rgb[0]) ** 2 + (g - rgb[1]) ** 2 + (b - rgb[2]) ** 2
        if best_d is None or d < best_d:
            best, best_d = i, d
    _nearest_cache[key] = best
    return best


def save_sprite(img, path):
    """Save an RGB drawing as a 256 colour sprite with index 255 transparent.

    Pixels that are exactly MAGENTA become index 255 (the transparent colour
    ScummC derives from the last palette entry); everything else maps onto the
    environment/interface entries 0..95.
    """
    src = img.convert("RGB")
    out = Image.new("P", src.size)
    src_px, out_px = src.load(), out.load()
    for y in range(src.height):
        for x in range(src.width):
            rgb = src_px[x, y]
            if rgb == MAGENTA:
                out_px[x, y] = TRANSPARENT
            else:
                out_px[x, y] = nearest_index(rgb)
    out.putpalette([c for rgb in PAL for c in rgb])
    out.save(path, "BMP", palettesize=256)
    return out


def costume_rgb(name):
    """The 32 RGB entries of one costume block, in local index order."""
    return COSTUME_PALS[name]


def costume_global(name, role):
    """Global palette index of a role, for drawing with mkart.Canvas.col()."""
    start = COSTUME_BLOCKS[name][0]
    return start + ROLES.index(role)


def costume_frame(name, size):
    """A 32 colour frame image primed with the transparent colour (index 0)."""
    img = Image.new("P", size)
    img.putpalette([c for rgb in COSTUME_PALS[name] for c in rgb])
    return img


def costume_save(frame, path):
    """Write a 32 colour frame BMP; pixels are costume indices 0..31.

    The BMP palette is the block itself (clrused = 32), because `cost` takes
    the colour count and the pixel indices straight from the file.
    """
    frame.save(path, "BMP", palettesize=32)
    with open(path, "rb") as handle:
        head = handle.read(54)
    clrused = int.from_bytes(head[46:50], "little")
    doff = int.from_bytes(head[10:14], "little")
    if clrused != 32 or doff != 182:
        raise ValueError("%s: wrote clrused=%d data offset=%d, expected 32/182"
                         % (path_hint(frame), clrused, doff))


def from_rgb_to_costume(rgb_img, name):
    """Map an RGB drawing onto one costume block, exactly (no dithering).

    Every pixel colour must be one of the block colours: magenta maps to index
    0 (the colour "cost" treats as transparent, scc_cost.c: trans = pal[0]).
    """
    block = costume_rgb(name)
    lookup = {}
    for i, rgb in enumerate(block):
        lookup.setdefault(rgb, i)   # magenta must stay index 0
    src = rgb_img.convert("RGB")
    # costume_frame() primes the 32 entry palette: without it Pillow writes a
    # palette-less BMP, and `cost` reads the colour count from the BMP header.
    out = costume_frame(name, src.size)
    src_px, out_px = src.load(), out.load()
    for y in range(src.height):
        for x in range(src.width):
            rgb = src_px[x, y]
            if rgb not in lookup:
                raise ValueError("%s: colour %r is not in the %s block"
                                 % (path_hint(src), rgb, name))
            out_px[x, y] = lookup[rgb]
    return out


def path_hint(img):
    return getattr(img, "_discordmeet_name", "image")
