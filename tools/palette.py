"""The single 256 colour palette used by every discordmeet asset.

Rule: the palette *index* is the semantic id.  Room backdrops, prop sprites,
inventory icons and charset bitmaps all store pixels as indices into this very
table, because the SCUMM v6 resources in the game share one palette.

Layout
  0   .. 79   environment / props
  80  .. 95   verbs, sentence line, talk text, cards
  96  .. 127  Tanja costume block   (palette([96-127]))
  128 .. 159  Renze costume block
  160 .. 191  Cavac costume block
  192 .. 223  CVJS costume block
  224 .. 255  Annejan costume block (entry 255 doubles as sprite transparency)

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
    # --- 96..255: costume blocks (see the module docstring) ---------------
] + [MAGENTA] * 160

# Costume blocks: first entry of each block is the transparent colour.
TANJA_PAL = (96, 127)
RENZE_PAL = (128, 159)
CAVAC_PAL = (160, 191)
CVJS_PAL = (192, 223)
ANNEJAN_PAL = (224, 255)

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


def quantize(rgb_img):
    """Map an RGB image onto PAL with no dithering (byte-for-byte repeatable)."""
    return rgb_img.convert("RGB").quantize(palette=palette_image(), dither=Image.Dither.NONE)


def save_indexed(img, path, comment=""):
    """Save an already indexed image untouched (palette must be PAL).

    The BMP must carry exactly 256 palette entries: `scc` reads clrused as the
    colour count, so the header has to say 256 and the data offset stays at
    14 + 40 + 4 * 256 = 1078.
    """
    img = img.convert("P")
    img.putpalette([c for rgb in PAL for c in rgb])
    img.save(path, "BMP", palettesize=256)
    if comment:
        print("%s: %dx%d %s" % (path, img.width, img.height, comment))


def costume_palette_image(block_size=32):
    """Palette for a costume frame: index 0 magenta, 1.. = the block colours.

    `cost` only looks at the number of colours (it must match palette([...]))
    and at the pixel indices, so the RGB values here are decorative.
    """
    img = Image.new("P", (1, 1))
    img.putpalette([c for rgb in PAL for c in rgb][: block_size * 3])
    return img


def costume_save(img, path, block):
    """Write a 32 colour frame BMP: pixels are costume indices 0..31."""
    start, end = block
    assert end - start + 1 == 32
    img.save(path, "BMP", palettesize=32)
