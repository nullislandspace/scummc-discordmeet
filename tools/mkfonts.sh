#!/usr/bin/env bash
# Generate the game charsets (fonts/*.bmp) straight from the DejaVu TTFs with
# ScummC's `char -font` (the build has freetype enabled: HAVE_FT 1).
#
# The Makefile's standard rule
#     %.char: $(FONT_DIR)/%.bmp    ->  char -ochar $@ -ibmp $<
# turns the exported charset grid into the .char resource, so this script only
# produces the grids.
#
# Character-cell height is the only real knob: `char` lays the glyphs out on a
# grid of -cw x -ch pixels and reports the resulting font height.  Measured on
# DejaVu (hdpi/vdpi 96, vspace 2):
#     DejaVuSans      -ch 448 -> height 11   (body + talk text)
#     DejaVuSans-Bold -ch 384 -> height 10   (verb line)
#     DejaVuSans      -ch 384 -> height 10   (GUI charset, pinned at @ 1)
set -euo pipefail

CHAR=char
FONT_DIR=/usr/share/fonts/truetype/dejavu
OUT_DIR=fonts
HDPI=96
VDPI=96
VSPACE=2
BMP_WIDTH=800
BMP_SPACE=8

while [ $# -gt 0 ]; do
    case "$1" in
        --char)      CHAR=$2; shift 2 ;;
        --font-dir)  FONT_DIR=$2; shift 2 ;;
        --out-dir)   OUT_DIR=$2; shift 2 ;;
        --hdpi)      HDPI=$2; shift 2 ;;
        --vdpi)      VDPI=$2; shift 2 ;;
        --vspace)    VSPACE=$2; shift 2 ;;
        --bmp-width) BMP_WIDTH=$2; shift 2 ;;
        --bmp-space) BMP_SPACE=$2; shift 2 ;;
        -h|--help)   sed -n '2,20p' "$0"; exit 0 ;;
        *) echo "unknown argument: $1" >&2; exit 2 ;;
    esac
done

mkdir -p "$OUT_DIR"

gen() {
    local name=$1 font=$2 ch=$3
    "$CHAR" -font "$FONT_DIR/$font" -ch "$ch" -hdpi "$HDPI" -vdpi "$VDPI" \
        -vspace "$VSPACE" -bmp-width "$BMP_WIDTH" -bmp-space "$BMP_SPACE" \
        -obmp "$OUT_DIR/$name.bmp"
    echo "$OUT_DIR/$name.bmp <- $font -ch $ch"
}

gen vera      DejaVuSans.ttf     448
gen verbs     DejaVuSans-Bold.ttf 384
gen vera-gui  DejaVuSans.ttf     384
