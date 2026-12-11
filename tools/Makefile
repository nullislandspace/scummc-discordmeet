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
SCUMM_FONT ?= $(abspath $(ROOT)/fonts/src/lucasarts-scumm-outline.otf)
TEXT_CH   ?= 768
VERB_CH   ?= 384
GUI_CH    ?= 384
HDPI      ?= 96
VDPI      ?= 96
VSPACE    ?= 2
BMP_WIDTH ?= 800
BMP_SPACE ?= 8

ROOMS := outside hall_left hall_mid hall_right card_later card_end
BOXED_ROOMS := outside hall_left hall_mid hall_right

# chars first: the costume blocks of tools/palette.py must exist in every
# backdrop and panel palette before those images are quantized.
all: scenes chars costs fonts verbs items rooms boxes sounds ref

scenes:
	$(PYTHON) mkscenes.py --out scenes.sch

chars:
	$(PYTHON) mkchars.py --char all

# costumes/*.scost are sources: they tell the ScummC `cost` tool which frames
# and which palette block each actor uses (built by `make costs` upstream).
costs:
	$(PYTHON) mkcost.py

verbs:
	$(PYTHON) mkverbs.py

items:
	$(PYTHON) mkitems.py

fonts:
	./mkfonts.sh --char "$(CHAR)" --font-dir $(FONT_DIR) --out-dir $(ROOT)/fonts \
	    --scumm-font $(SCUMM_FONT) --text-ch $(TEXT_CH) \
	    --verb-ch $(VERB_CH) --gui-ch $(GUI_CH) \
	    --hdpi $(HDPI) --vdpi $(VDPI) --vspace $(VSPACE) \
	    --bmp-width $(BMP_WIDTH) --bmp-space $(BMP_SPACE)

# Every preset in mkvoc.py becomes sounds/<preset>.voc; example.mak turns each
# one into a .soun resource, and the `voice` entries in common.scc reference the
# same names.
sounds:
	$(PYTHON) mkvoc.py --all --rate $(RATE) --out-dir $(ROOT)/sounds

rooms:
	$(PYTHON) mkrooms.py --room all --out-dir $(ROOT)/graphics/rooms

boxes:
	$(PYTHON) mkbox.py --room all --out-dir $(ROOT)/graphics/rooms

# docs/scummc-reference.md: the whole ScummC language + every built-in function,
# extracted once from the ScummC checkout so the scripts never have to go and
# read the compiler sources again.
ref:
	$(PYTHON) mkref.py

# tools/xplay: synthetic mouse/keyboard input plus window capture, used by
# `make playtest`.  It is part of the project so a playtest is reproducible.
CC ?= gcc
XLIBS := $(shell pkg-config --cflags --libs x11 xtst)

xplay: xplay-tool

xplay-tool: xplay.c
	$(CC) -O2 -Wall -o xplay xplay.c $(XLIBS)

.PHONY: all scenes chars costs fonts verbs items rooms boxes sounds ref xplay xplay-tool
