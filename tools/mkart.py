"""Tiny pixel-art helper library shared by every asset generator.

Everything is drawn into an RGB image with ImageDraw and quantized into the
single global palette at save time, so the same palette index means the same
colour in rooms, props, icons and costumes.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PIL import Image, ImageDraw, ImageFont

import palette as P

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

_fonts = {}


def font(path=FONT_BOLD, size=11):
    key = (path, size)
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(path, size)
    return _fonts[key]


def col(idx):
    return P.PAL[idx]


class Canvas:
    """RGB drawing surface that ends up as an indexed BMP."""

    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGB", (w, h), col(P.BLACK))
        self.d = ImageDraw.Draw(self.img)

    # --- primitives -------------------------------------------------------
    def fill(self, idx):
        self.d.rectangle([0, 0, self.w - 1, self.h - 1], fill=col(idx))

    def rect(self, x, y, w, h, idx):
        if idx is None:
            return
        self.d.rectangle([x, y, x + w - 1, y + h - 1], fill=col(idx))

    def frame(self, x, y, w, h, idx, inner=None):
        self.d.rectangle([x, y, x + w - 1, y + h - 1], outline=col(idx))
        if inner is not None:
            self.rect(x + 1, y + 1, w - 2, h - 2, inner)

    def box3d(self, x, y, w, h, face, light, dark):
        """Rectangle with a light top/left edge and a dark bottom/right edge."""
        self.rect(x, y, w, h, face)
        self.d.line([x, y + h - 1, x + w - 1, y + h - 1], fill=col(dark))
        self.d.line([x + w - 1, y, x + w - 1, y + h - 1], fill=col(dark))
        self.d.line([x, y, x + w - 1, y], fill=col(light))
        self.d.line([x, y, x, y + h - 1], fill=col(light))
        self.d.line([x + 1, y + 1, x + 1, y + h - 2], fill=col(light))

    def hline(self, x, y, w, idx):
        self.d.line([x, y, x + w - 1, y], fill=col(idx))

    def vline(self, x, y, h, idx):
        self.d.line([x, y, x, y + h - 1], fill=col(idx))

    def line(self, x0, y0, x1, y1, idx, width=1):
        self.d.line([x0, y0, x1, y1], fill=col(idx), width=width)

    def poly(self, pts, idx):
        self.d.polygon(pts, fill=col(idx))

    def ellipse(self, x, y, w, h, idx, outline=None):
        self.d.ellipse([x, y, x + w - 1, y + h - 1], fill=col(idx),
                       outline=col(outline) if outline is not None else None)

    def point(self, x, y, idx):
        self.d.point([x, y], fill=col(idx))

    def hatch(self, x, y, w, h, idx, step=7):
        """Diagonal hatching clipped to the rectangle (glass reflections)."""
        for i in range(0, w + h, step):
            x0 = x + max(0, i - (h - 1))
            y0 = y + min(i, h - 1)
            x1 = x + min(i, w - 1)
            y1 = y + max(0, i - (w - 1))
            self.d.line([x0, y0, x1, y1], fill=col(idx))

    def shadow(self, x, y, w, h=4, idx=P.SHADOW):
        """Flat ground shadow: one low ellipse, never a black puddle."""
        self.ellipse(x, y, w, max(3, h), idx)

    # --- text -------------------------------------------------------------
    def _glyph_mask(self, s, size, path):
        """1 bit glyph bitmap of a string, plus its layout offset.

        PIL draws TrueType text antialiased.  Every asset here is quantized into
        a fixed 256 colour palette, and the gray edge pixels of an 8 px glyph
        land on whatever palette entry happens to be nearest - which is how a
        sign ends up as smudged noise.  Asking the font for its 1 bit mask gives
        hard pixel edges that survive any quantization.

        The mask is the ink box only, and getbbox() says where that box sits
        relative to the text origin (FreeTypeFont.getoffset() would be the
        modern spelling, but it is not in every Pillow build).  Subtracting it
        in _stamp() means text(x, y) puts the *ink* at (x, y), not the gap
        above the capitals.
        """
        f = font(path, size)
        mask = f.getmask(s, mode="1")
        box = f.getbbox(s)
        return f, mask, (box[0], box[1])

    def _stamp(self, mask, off, x, y, idx, anchor="lt"):
        mw, mh = mask.size
        ox, oy = off
        if anchor == "mm":
            x, y = x - mw // 2 - ox, y - mh // 2 - oy
        else:
            x, y = x - ox, y - oy
        for my in range(mh):
            sy = int(y) + my
            if sy < 0 or sy >= self.h:
                continue
            for mx in range(mw):
                if not mask.getpixel((mx, my)):
                    continue
                sx = int(x) + mx
                if 0 <= sx < self.w:
                    self.d.point([sx, sy], fill=col(idx))

    def text(self, s, x, y, size=11, idx=P.WHITE, path=FONT_BOLD, anchor="lt",
             shadow=None):
        f, mask, off = self._glyph_mask(s, size, path)
        if shadow is not None:
            self._stamp(mask, off, x + 1, y + 1, shadow, anchor)
        self._stamp(mask, off, x, y, idx, anchor)

    def text_w(self, s, size=11, path=FONT_BOLD):
        _, mask, _ = self._glyph_mask(s, size, path)
        return mask.size[0]

    def fit_size(self, s, max_w, size=11, path=FONT_BOLD):
        """Shrink the font until the string fits in max_w pixels."""
        while size > 5 and self.text_w(s, size, path) > max_w:
            size -= 1
        return size

    def center_text(self, s, cx, cy, size=11, idx=P.WHITE, path=FONT_BOLD,
                    shadow=None, max_w=0):
        if max_w:
            size = self.fit_size(s, max_w, size, path)
        self.text(s, cx, cy, size, idx, path, anchor="mm", shadow=shadow)

    def sign(self, x, y, w, h, s, bg=P.SIGN_RED, fg=P.WHITE, size=11,
            border=P.SIGN_RED_DARK, path=FONT_BOLD):
        self.box3d(x, y, w, h, bg, fg if bg != P.SIGN_RED else P.BANNER_LIGHT,
                   border)
        self.center_text(s, x + w // 2, y + h // 2, size, fg, path=path,
                         shadow=border, max_w=w - 6)

    # --- surfaces ---------------------------------------------------------
    def bands(self, y, h, base, light, step=8):
        """Horizontal stripes, used for walls and floor bands."""
        for i in range(0, h, step):
            self.rect(0, y + i, self.w, min(step, h - i),
                      light if (i // step) % 2 == 0 else base)

    def wall(self, y0, y1, base=P.WALL_CREAM, mid=P.WALL_MID, dark=P.WALL_DARK):
        """Interior wall: light top, slightly darker middle, skirting."""
        self.rect(0, y0, self.w, y1 - y0, base)
        self.rect(0, y0 + (y1 - y0) // 2, self.w, (y1 - y0) // 2, mid)
        self.hline(0, y1 - 1, self.w, dark)
        self.hline(0, y1 - 2, self.w, dark)

    def carpet(self, y0, base=P.CARPET, light=P.CARPET_LIGHT, dark=P.CARPET_DARK):
        self.rect(0, y0, self.w, self.h - y0, base)
        self.hline(0, y0, self.w, light)
        self.hline(0, y0 + 1, self.w, dark)
        for y in range(y0 + 6, self.h, 12):
            self.hline(0, y, self.w, dark)
        for x in range(8, self.w, 24):
            for y in range(y0 + 2, self.h, 12):
                self.vline(x + (y // 12) % 3 * 4, y, 6, dark)

    def pavement(self, y0, base=P.CONCRETE, light=P.CONCRETE_LIGHT,
                 dark=P.CONCRETE_DARK):
        self.rect(0, y0, self.w, self.h - y0, base)
        self.hline(0, y0, self.w, light)
        self.hline(0, y0 + 1, self.w, dark)
        for y in range(y0 + 10, self.h, 14):
            self.hline(0, y, self.w, dark)
        for x in range(0, self.w, 40):
            self.vline(x, y0 + 2, self.h - y0 - 2, dark)

    def speckle(self, x, y, w, h, idx, rng, density=0.06):
        for _ in range(int(w * h * density)):
            self.d.point([x + rng.randrange(w), y + rng.randrange(h)],
                         fill=col(idx))

    def paste(self, other, x, y):
        """Blit another Canvas into this one, top-left at (x, y)."""
        self.img.paste(other.img, (int(x), int(y)))

    # --- output -----------------------------------------------------------
    def save_sprite(self, path):
        """Save with index 255 (magenta) transparent: prop and icon sprites."""
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        img = P.save_sprite(self.img, path)
        print("%s: %dx%d sprite" % (path, self.w, self.h))
        return img

    def save(self, path, full_palette=True):
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        img = P.quantize(self.img)
        P.save_indexed(img, path)
        print("%s: %dx%d backdrop" % (path, self.w, self.h))
        return img
