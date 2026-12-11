# discordmeet - a ScummC game
#
# Built with ScummC's examples/example.mak. SCUMMC must point at the ScummC
# source checkout (set in ~/.bashrc_cavac); the tools are taken from its
# build.<hostname>/ directory.
#
#   make             build scummc6.000/.001/.sou (ScummC's own scvm VM)
#   make tentacle    build the DOTT-masked link that stock ScummVM detects
#   make install     masked link + README into ~/games/discordmeet
#   make run         install, then start it in ScummVM
#   make detect      install, then ask ScummVM to detect the game
#   make assets      regenerate graphics/sounds with the scripts in tools/
#   make check       build + install + detection smoke test
#   make check-menus audit every question menu against its switch() index defines
#   make test        md5 regression on the unmasked scummc6 build
#   make install-ref / install-test   md5 regression on the installed files
#   make playtest    install, then drive the game with tools/xplay and take
#                    screenshots (STEPS="...; shot name; ..." KEEP=1 OUT=dir)

GAME_NAME = discordmeet

SRCS = common.scc \
       verbs.scc \
       dialog.scc \
       inventoryitems.scc \
       actors.scc \
       outside.scc \
       hall_left.scc \
       hall_mid.scc \
       hall_right.scc \
       cutscene.scc \
       end.scc

SCUMMC  ?= $(HOME)/src/scummc
SRCDIR  := $(SCUMMC)
MAK_DIR := $(SCUMMC)/examples
# example.mak assumes the game lives in $(SCUMMC)/examples/$(GAME_NAME)
override GAME_DIR := .

include $(MAK_DIR)/example.mak

### MAXS limits
#
# sld's default max-array is 100 and every string assigned with
# "name[0] = \"...\"" is a dynamically allocated array.  All menus now build
# their strings only when the entry is shown, so nothing leaks; the extra
# slots are headroom for the menus, not a way to hide a leak.

SLD_FLAGS += -max-array 160

### Costumes
#
# tools/mkcost.py writes costumes/<name>.scost; example.mak turns each of them
# into a .cost resource plus a <name>_anim.sch header.  The scripts reference
# both, so the objects must wait for the costumes.

COST_NAMES = tanja renze cavac cvjs annejan
COSTS = $(COST_NAMES:%=%.cost)

costs: $(COSTS)
all: costs
$(OBJS): $(COSTS)

### Install and play

INSTALL_DIR   ?= $(HOME)/games/discordmeet
SCUMVM        ?= scummvm
INSTALL_FILES  = tentacle.000 tentacle.001 monster.sou README.md

install: $(INSTALL_FILES)
	@mkdir -p $(INSTALL_DIR)
	install -m 0644 $^ $(INSTALL_DIR)/
	@echo "Installed to $(INSTALL_DIR)"
	@echo "Play:  $(SCUMVM) --path=$(INSTALL_DIR)"

uninstall:
	@test -n "$(INSTALL_DIR)" || ( echo "INSTALL_DIR is empty" ; false )
	rm -rf $(INSTALL_DIR)

run: install
	$(SCUMVM) --path=$(INSTALL_DIR)

detect: install
	$(SCUMVM) --detect --path=$(INSTALL_DIR)

check: detect check-menus
	@echo "build + detection + menu audit OK"

### Menu index audit
#
# The conversation menus are positional: entries are added in a fixed order and
# read back through the R_*/C_*/V_*/A_* index defines, so a skipped topic is a 0
# entry rather than a removed one.  Drop or reorder an entry and the answers
# shift by one slot silently; tools/menucheck.py compares every entry with the
# switch() case that answers it.

PYTHON ?= python3

check-menus:
	$(PYTHON) tools/menucheck.py -v

assets:
	$(MAKE) -C tools all

### Playtest
#
# Installs, then drives the installed game with tools/xplay and collects
# screenshots; see tools/playtest.sh for STEPS / KEEP / OUT.  ScummVM needs a
# display and a writable config directory, so this runs outside the sandbox.

OUT ?= /tmp/discordmeet-playtest

playtest: install tools/xplay
	./tools/playtest.sh

tools/xplay: tools/xplay.c
	$(MAKE) -C tools xplay-tool

### md5 regression for the installed set

INSTALL_REF = $(GAME_NAME)-install.md5

install-ref: $(INSTALL_FILES)
	@for f in $^ ; do printf "%s: " $$f ; md5sum < $$f | cut -d ' ' -f 1 ; done > $(INSTALL_REF)
	@echo "Reference hash updated: $(INSTALL_REF)"

install-test: $(INSTALL_FILES)
	@[ -f $(INSTALL_REF) ] || ( echo "No reference hash available" ; false )
	@for f in $^ ; do \
	   printf "%s: " $$f ; \
	   md5sum < $$f | cut -d ' ' -f 1 ; \
	done | diff -u $(INSTALL_REF) -

.PHONY: install uninstall run detect check check-menus assets costs playtest install-ref install-test
