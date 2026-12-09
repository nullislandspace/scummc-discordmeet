#!/usr/bin/env python3
"""Generate the discordmeet SFX as Creative Voice files.

The ScummC toolchain consumes .voc files:  sounds/coin.voc -> soun -> coin.soun.
The .voc layout written here is byte-for-byte the one scummc's own raw2voc
produces (see scummc/raw2voc.c), so `soun -voc` accepts it and ScummVM's VOC
decoder plays it.  Everything is synthesised from scratch: no sample from the
ScummC examples is used.

Usage:  python3 tools/mkvoc.py --preset coin --out sounds/coin.voc
        python3 tools/mkvoc.py --all
"""

import argparse
import math
import os
import struct
import wave

DEFAULT_RATE = 22050


def sine(freq, seconds, rate, amp=200.0, decay=0.0, offset=0.0):
    n = int(seconds * rate)
    out = []
    for i in range(n):
        t = i / rate
        env = math.exp(-decay * t)
        value = 128.0 + amp * env * math.sin(2.0 * math.pi * freq * (t + offset))
        out.append(max(0, min(255, int(round(value)))))
    return out


def silence(seconds, rate):
    return [128] * int(seconds * rate)


def concat(*parts):
    data = []
    for part in parts:
        data.extend(part)
    return data


# Presets: name -> (rate, samples).  Kept short, every sample ends in silence
# so the talk box is never blocked by a long sound.
def preset_coin(rate):
    return concat(
        sine(1180.0, 0.055, rate, amp=90.0, decay=26.0),
        sine(1760.0, 0.075, rate, amp=90.0, decay=22.0),
        silence(0.03, rate),
    )


def preset_beep(rate):
    return concat(
        sine(880.0, 0.06, rate, amp=70.0, decay=8.0),
        silence(0.02, rate),
    )


PRESETS = {
    "coin": preset_coin,
    "beep": preset_beep,
}


def write_voc(path, samples, rate):
    """Write an 8 bit unsigned mono VOC in the raw2voc layout."""
    period = int(1000000 / rate)
    if not 1 <= period <= 255:
        raise ValueError("unsupported sample rate %d" % rate)

    header = bytearray(b"Creative Voice File")
    header += bytes([0x1A])          # eof of file name field
    header += bytes([0x1A, 0x00])    # header size (26)
    header += bytes([0x0A, 0x01])    # version 1.0a
    header += bytes([0x29, 0x11])    # magic
    block_len = len(samples) + 2
    header += bytes([0x01])          # block type 1: sound data
    header += block_len.to_bytes(3, "little")
    header += bytes([256 - period, 0x00])

    data = bytes(header) + bytes(samples) + b"\x00"

    with open(path, "wb") as f:
        f.write(data)
    return len(data)


def build(preset, out, rate):
    if preset not in PRESETS:
        raise SystemExit("unknown preset '%s' (have: %s)" % (preset, ", ".join(sorted(PRESETS))))
    samples = PRESETS[preset](rate)
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    size = write_voc(out, samples, rate)
    duration = len(samples) / rate
    print("%s: %d samples @ %d Hz, %.3f s, %d bytes" % (out, len(samples), rate, duration, size))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preset", choices=sorted(PRESETS))
    ap.add_argument("--out")
    ap.add_argument("--rate", type=int, default=DEFAULT_RATE)
    ap.add_argument("--all", action="store_true", help="write every preset into sounds/")
    ap.add_argument("--dump-wav", metavar="PATH", help="also write a WAV copy for auditioning")
    args = ap.parse_args()

    if args.all:
        for preset in sorted(PRESETS):
            build(preset, os.path.join("sounds", preset + ".voc"), args.rate)
        return

    if not args.preset or not args.out:
        raise SystemExit("need --preset and --out, or --all")

    build(args.preset, args.out, args.rate)

    if args.dump_wav:
        samples = PRESETS[args.preset](args.rate)
        with wave.open(args.dump_wav, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(1)
            w.setframerate(args.rate)
            w.writeframes(bytes(samples))
        print("audition copy: %s" % args.dump_wav)


if __name__ == "__main__":
    main()
