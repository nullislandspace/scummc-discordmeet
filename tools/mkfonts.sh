#!/usr/bin/env bash
# Generate the game charsets (fonts/*.bmp) from the fonts under fonts/src/ with
# ScummC's `char -font` (the build has freetype enabled: HAVE_FT 1).
#
# The Makefile's standard rule
#     %.char: $(FONT_DIR)/%.bmp    ->  char -ochar $@ -ibmp $<
# turns the exported charset grid into the .char resource, so this script only
# produces the grids.
#
# Character-cell height is the only real knob: `char` lays the glyphs out on a
# grid of -cw x -ch pixels, and the height of every glyph cell decides the line
# height of the resulting charset.  Measured cell heights (hdpi/vdpi 96, vspace 2):
#     lucasarts-scumm-outline.otf -ch 768 -> cell 13  (body + talk text)
#     DejaVuSans-Bold             -ch 384 -> cell 11  (verb line)
#     DejaVuSans                  -ch 384 -> cell 12  (GUI charset, pinned at @ 1)
#
# Spoken and body text uses "LucasArts SCUMM - Outline" by "Goatmeal"
# (fonts/src/, CC BY-NC-SA 3.0 - see fonts/src/license.txt): every glyph is a
# hollow 1-pixel outline.  `mkoutline.py` then post-processes the vera grid into
# a two-tone charset: the body of every stroke becomes charset index 1 (the
# colour ScummVM takes from the current text colour) and the contour becomes
# index 2 (a fixed colour set once with setCharsetColors() in common.scc), so
# speech text has a dark outline and a solid core and stays readable over the
# bright room backdrops.  Verb labels and the ScummVM GUI charset stay on
# DejaVu and stay 1 bit per pixel: outlined lowercase glyphs collapse into mush
# below about 8 pixels, and those two charsets are only 11-12 pixels tall.
#
#   tools/mkfonts.sh [--no-two-tone]     keep the plain outline grid instead
set -euo pipefail

CHAR=char
PYTHON=python3
FONT_DIR=/usr/share/fonts/truetype/dejavu
SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)
SCUMM_FONT=$SCRIPT_DIR/../fonts/src/lucasarts-scumm-outline.otf
OUT_DIR=fonts
TWO_TONE=1
HDPI=96
VDPI=96
VSPACE=2
BMP_WIDTH=800
BMP_SPACE=8

TEXT_CH=768
VERB_CH=384
GUI_CH=384

while [ $# -gt 0 ]; do
    case "$1" in
        --char)      CHAR=$2; shift 2 ;;
        --python)    PYTHON=$2; shift 2 ;;
        --font-dir)  FONT_DIR=$2; shift 2 ;;
        --scumm-font) SCUMM_FONT=$2; shift 2 ;;
        --out-dir)   OUT_DIR=$2; shift 2 ;;
        --no-two-tone) TWO_TONE=0; shift ;;
        --hdpi)      HDPI=$2; shift 2 ;;
        --vdpi)      VDPI=$2; shift 2 ;;
        --vspace)    VSPACE=$2; shift 2 ;;
        --bmp-width) BMP_WIDTH=$2; shift 2 ;;
        --bmp-space) BMP_SPACE=$2; shift 2 ;;
        --text-ch)   TEXT_CH=$2; shift 2 ;;
        --verb-ch)   VERB_CH=$2; shift 2 ;;
        --gui-ch)    GUI_CH=$2; shift 2 ;;
        -h|--help)   sed -n '2,20p' "$0"; exit 0 ;;
        *) echo "unknown argument: $1" >&2; exit 2 ;;
    esac
done

mkdir -p "$OUT_DIR"

gen() {
    local name=$1 font=$2 ch=$3
    case $font in
        /*) : ;;
        *) [ -f "$font" ] || font=$FONT_DIR/$font ;;
    esac
    "$CHAR" -font "$font" -ch "$ch" -hdpi "$HDPI" -vdpi "$VDPI" \
        -vspace "$VSPACE" -bmp-width "$BMP_WIDTH" -bmp-space "$BMP_SPACE" \
        -obmp "$OUT_DIR/$name.bmp"
    echo "$OUT_DIR/$name.bmp <- $(basename "$font") -ch $ch"
}

gen vera      "$SCUMM_FONT"       "$TEXT_CH"
gen verbs     DejaVuSans-Bold.ttf "$VERB_CH"
gen vera-gui  DejaVuSans.ttf      "$GUI_CH"

if [ "$TWO_TONE" = 1 ]; then
    "$PYTHON" "$SCRIPT_DIR/mkoutline.py" "$OUT_DIR/vera.bmp"
fi
