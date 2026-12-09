# Asset generators.  Run with:  make -C /home/cavac/src/discordmeet assets
#
# Everything the game needs visually or acoustically is generated here, so the
# repository contains only sources: no binary art is hand-made.
PYTHON ?= python3
RATE   ?= 22050
ROOT   := ..

SCUMMC ?= $(HOME)/src/scummc
BUILD  := $(shell ls -d $(SCUMMC)/build.*/*debug 2>/dev/null | head -1)
CHAR   := $(BUILD)/char
SOUN   := $(BUILD)/soun

# Font rendering parameters (measured with tools/mkfonts.sh)
FONT_DIR  ?= /usr/share/fonts/truetype/dejavu
HDPI      ?= 96
VDPI      ?= 96
VSPACE    ?= 2
BMP_WIDTH ?= 800
BMP_SPACE ?= 8

ROOMS := outside hall_left hall_mid hall_right card_later card_end
BOXED_ROOMS := outside hall_left hall_mid hall_right

all: fonts sounds rooms boxes

fonts:
	./mkfonts.sh --char "$(CHAR)" --font-dir $(FONT_DIR) --out-dir $(ROOT)/fonts \
	    --hdpi $(HDPI) --vdpi $(VDPI) --vspace $(VSPACE) \
	    --bmp-width $(BMP_WIDTH) --bmp-space $(BMP_SPACE)

sounds:
	$(PYTHON) mkvoc.py --preset coin --rate $(RATE) --out $(ROOT)/sounds/coin.voc

rooms:
	$(PYTHON) mkrooms.py --room all --out-dir $(ROOT)/graphics/rooms

boxes:
	$(PYTHON) mkbox.py --room all --out-dir $(ROOT)/graphics/rooms

.PHONY: all fonts sounds rooms boxes
