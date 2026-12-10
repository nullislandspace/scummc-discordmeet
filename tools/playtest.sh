#!/bin/sh
# discordmeet: scripted playtest against the installed game.
#
# Starts ~/games/discordmeet in a windowed ScummVM at the game's native 320x200
# (one game pixel = one window pixel, so the coordinates in tools/layout.py are
# also the click coordinates), drives it with tools/xplay and writes PNGs into
# OUT.  ScummVM needs a display and its own writable config directory, so this
# runs outside the sandbox through `make playtest`.
#
#   make playtest
#   make playtest STEPS="click 176 70; wait 1000; shot hall; key Escape"
#
# STEPS is a ';' separated list.  Every chunk goes to `xplay act` unchanged,
# except `shot NAME`, which captures the window as OUT/NAME.png (plus a 3x
# point-scaled copy NAME_big.png for looking at it).

set -e

ROOT=$(cd "$(dirname "$0")/.." && pwd)
INSTALL_DIR=${INSTALL_DIR:-$HOME/games/discordmeet}
SCUMVM=${SCUMVM:-scummvm}
XPLAY="$ROOT/tools/xplay"
OUT=${OUT:-/tmp/discordmeet-playtest}
WIN=${WIN:-ScummVM}
STEPS=${STEPS:-}
SHOT_WAIT=${SHOT_WAIT:-1000}
KEEP=${KEEP:-0}

export DISPLAY=${DISPLAY:-:0}
export SDL_AUDIODRIVER=${SDL_AUDIODRIVER:-dummy}

mkdir -p "$OUT"
test -x "$XPLAY" || make -C "$ROOT/tools" xplay-tool

PID=0
cleanup() {
    test "$PID" -gt 0 && kill "$PID" 2>/dev/null || true
}
trap cleanup EXIT INT TERM

# Preflight: ScummVM needs a real X session.  A pure SSH login has no X
# authorization for :0, and then ScummVM dies with
# "Authorization required, but no authorization protocol specified" instead of
# opening a window.  Fail loudly instead of polling for 30 seconds.
if ! xdpyinfo >/dev/null 2>&1; then
    echo "playtest: no usable X display (DISPLAY=${DISPLAY:-unset})." >&2
    echo "  ScummVM has to open a window, so this target only works from a" >&2
    echo "  graphical login on this machine; a pure SSH session has no X" >&2
    echo "  authorization.  Either log in locally and re-run 'make playtest'," >&2
    echo "  or play by hand: $SCUMVM --auto-detect --path=$INSTALL_DIR" >&2
    exit 1
fi

# "$WIN" is a substring of the window title/class; ScummVM also sets its WM
# class, so this survives a renamed title.
find_win() {
    $XPLAY find "$WIN" 2>/dev/null || true
}

shot() {
    name=$1
    set -- $(find_win)
    id=$1
    if test -z "$id"; then
        echo "playtest: no window matching '$WIN', skipping shot $name" >&2
        return 1
    fi
    if ! import -window "$id" "$OUT/$name.png" 2>/dev/null; then
        import -window "$WIN" "$OUT/$name.png"
    fi
    convert -filter point -resize 300% "$OUT/$name.png" "$OUT/${name}_big.png"
    echo "playtest: $OUT/$name.png"
}

# --auto-detect is required: without it ScummVM opens its launcher instead of
# the game, and no game window ever shows up.
# --auto-detect is required: without it ScummVM opens its launcher instead of
# the game, and no game window ever shows up.  stdin comes from /dev/null so
# ScummVM never waits for an interactive answer (it picks the first candidate
# when several game variants match).
"$SCUMVM" --auto-detect --path="$INSTALL_DIR" --no-aspect-ratio \
         --scale-factor=1 --config="$OUT/scummvm.ini" \
         </dev/null >"$OUT/scummvm.log" 2>&1 &
PID=$!

# The boot cutscene is ~4 s, so the first shot waits a little longer.
i=0
while test "$i" -lt 60; do
    if test -n "$(find_win)"; then
        break
    fi
    sleep 0.5
    i=$((i + 1))
    if ! kill -0 "$PID" 2>/dev/null; then
        echo "playtest: ScummVM (pid $PID) exited while waiting for its window" >&2
        cat "$OUT/scummvm.log" >&2
        PID=0
        exit 1
    fi
done
if test "$i" -ge 60; then
    echo "playtest: ScummVM window never appeared, see $OUT/scummvm.log" >&2
    cat "$OUT/scummvm.log" >&2
    exit 1
fi

echo "playtest: window $(find_win)"
$XPLAY act "$WIN" focus wait 6000
shot boot

OLD_IFS=$IFS
IFS=';'
for chunk in $STEPS; do
    IFS=$OLD_IFS
    set -- $chunk
    if test "$1" = shot; then
        shot "$2"
    elif test "$1" = quit; then
        cleanup
        PID=0
    else
        $XPLAY act "$WIN" "$@"
        sleep 0.2
    fi
    IFS=';'
done
IFS=$OLD_IFS

if test "$KEEP" = 1; then
    # Leave the window up so the game can be played by hand.
    echo "playtest: ScummVM (pid $PID) is left running; screenshots in $OUT"
else
    PID=0
    echo "playtest: done, screenshots in $OUT"
fi
