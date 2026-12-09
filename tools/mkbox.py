#!/usr/bin/env python3
"""Write the walkbox files (graphics/rooms/<room>.box) from tools/layout.py.

File layout (as produced by ScummC's boxedit, see boxedit.c:scc_boxedit_save):

  'boxd' <len:be32>            len counts the header, entries only
     entry* : u8 namelen, name, 8 * int16le (ulx,uly,urx,ury,lrx,lry,llx,lly),
              u8 mask, u8 flags, int16le scale
  'BOXM' <len:be32>            run length encoded itinerary matrix
     num+1 rows, each terminated by 0xff, plus one trailing 0xff.
     run = (startCol, endCol, value); 255 means "no route".
  'SCAL' <40>                  4 scale slots of 4 int16le (unused, all zero)

`scc` reads this and *prepends* the unreachable box 0, so the room resource
ends up with num+1 boxes and the matrix must already cover box 0.
"""

import argparse
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import layout

INVISIBLE = 0x80


def _pts(box):
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = box
    return [(x0, y0), (x1, y1), (x2, y2), (x3, y3)]


def are_neighbors(a, b):
    """Same test as scc_box.c:scc_box_are_neighbors: shared axis aligned edge."""
    pa, pb = _pts(a), _pts(b)
    for n in range(4):
        m = (n + 1) % 4
        if pa[n][0] == pa[m][0]:                       # vertical side of a
            for i in range(4):
                j = (i + 1) % 4
                if pb[i][0] != pa[n][0] or pb[j][0] != pa[n][0]:
                    continue
                f, l = (n, m) if pa[n][1] < pa[m][1] else (m, n)
                f2, l2 = (i, j) if pb[i][1] < pb[j][1] else (j, i)
                if pa[l][1] < pb[f2][1] or pa[f][1] > pb[l2][1]:
                    continue
                return True
        if pa[n][1] == pa[m][1]:                       # horizontal side of a
            for i in range(4):
                j = (i + 1) % 4
                if pb[i][1] != pa[n][1] or pb[j][1] != pa[n][1]:
                    continue
                f, l = (n, m) if pa[n][0] < pa[m][0] else (m, n)
                f2, l2 = (i, j) if pb[i][0] < pb[j][0] else (j, i)
                if pa[l][0] < pb[f2][0] or pa[f][0] > pb[l2][0]:
                    continue
                return True
    return False


def itinerary_matrix(boxes):
    """All pairs next hop, Kleene's algorithm (scc_box.c:scc_box_get_matrix)."""
    num = len(boxes) + 1               # box 0 is the synthetic unreachable box
    adj = [[255] * num for _ in range(num)]
    itin = [[255] * num for _ in range(num)]
    for i in range(num):
        for j in range(num):
            if i == j:
                adj[i][j] = 0
                itin[i][j] = j
            elif i and j and not (boxes[i - 1][0][0] is None):
                if are_neighbors(boxes[i - 1], boxes[j - 1]):
                    adj[i][j] = 1
                    itin[i][j] = j
    for k in range(num):
        for i in range(num):
            for j in range(num):
                if i == j:
                    continue
                if adj[i][j] > adj[i][k] + adj[k][j]:
                    adj[i][j] = adj[i][k] + adj[k][j]
                    itin[i][j] = itin[i][k]
    return itin


def encode_matrix(itin):
    """Run length encode: 0xff terminated rows, each run is (start,end,value)."""
    out = bytearray()
    for row in itin:
        out.append(0xFF)
        j = 0
        n = len(row)
        while j < n:
            v = row[j]
            if v == 255:
                j += 1
                continue
            end = j
            while end + 1 < n and row[end + 1] == v:
                end += 1
            out += bytes((j, end, v))
            j = end + 1
    out.append(0xFF)
    return bytes(out)


def write_box(path, boxes, mask=layout.BOX_MASK, scale=layout.BOX_SCALE):
    entries = bytearray()
    for box in boxes:
        pts = _pts(box)
        entries += b"\x00"                       # unnamed box
        for (x, y) in pts:
            entries += struct.pack("<h", x) + struct.pack("<h", y)
        entries += bytes((mask, 0)) + struct.pack("<H", scale)

    matrix = encode_matrix(itinerary_matrix(boxes))
    scal = b"\x00" * 32                          # 4 scale slots * 4 int16le

    with open(path, "wb") as f:
        f.write(b"boxd" + struct.pack(">I", 8 + len(entries)))
        f.write(entries)
        f.write(b"BOXM" + struct.pack(">I", 8 + len(matrix)))
        f.write(matrix)
        f.write(b"SCAL" + struct.pack(">I", 8 + len(scal)))
        f.write(scal)
    print("%s: %d walkboxes, %d bytes" % (path, len(boxes), os.path.getsize(path)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--room", default="all")
    ap.add_argument("--out-dir", default="graphics/rooms")
    ap.add_argument("--check", action="store_true", help="print the neighbour matrix")
    args = ap.parse_args()

    for name, data in layout.ROOMS.items():
        if not data["boxes"]:
            continue
        if args.room not in ("all", name):
            continue
        if args.check:
            itin = itinerary_matrix(data["boxes"])
            print("%s matrix:" % name)
            for row in itin:
                print("  ", row)
        write_box(os.path.join(args.out_dir, data["image"] + ".box"),
                  data["boxes"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
