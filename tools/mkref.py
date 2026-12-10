#!/usr/bin/env python3
"""Generate docs/scummc-reference.md from the ScummC checkout.

ScummC ships no language documentation, only per-function man pages
(man/functions/*.xml) and the compiler source.  This script extracts the
signatures from those pages and combines them with the language summary that
has been verified against examples/openquest and the compiler itself, so the
game scripts have one file to consult instead of the ScummC sources.

Usage: python3 tools/mkref.py [--scummc PATH] [--out PATH]
"""

import argparse
import os
import re
import sys
import xml.etree.ElementTree as ET

DEFAULT_SCUMMC = os.path.expanduser("~/src/scummc")

# ---------------------------------------------------------------------------
# Hand written part: everything here was verified against the compiler source
# (scc_parse.y / scc_lexer.c) or against examples/openquest.
# ---------------------------------------------------------------------------

LANGUAGE = r'''
## Language

ScummC is C89-ish with SCUMM specific additions.  A `.scc` file is compiled
standalone into a `.roobj`; the linker (`sld`) merges the symbol tables of all
rooms **by name**, so a `class`/`verb`/`actor` declaration block that is
identical everywhere (see `common.sch`) stays consistent across compilation
units.

### Top level

```c
#include <scummVars6.s>       // built-in variables, opcodes, direction macros
#include "common.sch"         // our shared declarations

verb PickUp, LookAt;          // verbs, optional "@ N" pins the verb id
class Openable, Person;       // custom classes (max 16 per game, 16 bit mask)
actor tanja, renze;           // actor ids, 0..14
room Outside;                 // forward declaration, no body
room ResRoom { ... }          // room with a body
int euros;                    // global variable (also allowed in a room body)
bit usedAtm;                  // 1 bit variable
char *sntcPrepo;              // pointer, dim() allocates it
int *actorObject;             // dimInt(actorObject,0x10) allocates 16 ints
nibble *roaming;              // 2-dim arrays: dimNibble2D(a,w,h)
```

Type modifiers on a declaration: nothing (global in the room), `local` (per
room instance), `static` (survives, not saved), plus `@ N` to pin a resource
id (`chset guiCharset @ 1 = "vera.char";`).

### Room body

```c
room Outside {
    image = "graphics/rooms/outside.bmp";     // 320x144 8 bit BMP for v6
    boxd  = "graphics/rooms/outside.box";     // walkboxes from tools/mkbox.py
    trans = 0;                                // transition id, 0 = none
    zplane = { "mask1.bmp", "mask2.bmp" };    // optional z-planes
    cycle = cycleName = { 10, 0, 0, 0 };      // optional room cycle

    sound coinSnd = "coin.soun";              // room local resource
    cost  tanjaCost = "tanja.cost";
    chset textCharset = "vera.char";
    voice coinVoice = { "coin.voc", 0 };

    object doorObj;                           // forward declaration
    int visited;                              // room variable
    bit inited;

    local script entry() { ... }              // runs when the room starts
    script helper(int a) { ... }              // callable as Outside::helper(1)
}
```

### Objects

```c
object atmObj {
    x = 54;  y = 30;  w = 44;  h = 66;       // hit box in room coordinates
    name = "ATM";                             // shown by %n{...} in the sentence
    class = { Openable };                     // adds classes to the object
    states = {                                // state list: xOffset, yOffset, bmp
        { 0, 0, "graphics/rooms/atm_0.bmp" },
        { 0, 0, "graphics/rooms/atm_1.bmp" }
    };
    state = 0;                                // active entry of states
    owner = 0;                                // 0 = in the room, actor id = carried
    hs_x = 8;  hs_y = 80;                     // stand point, OFFSET from x/y
    dir  = NORTH;                             // NORTH/SOUTH/EAST/WEST, which way
                                              // the ego faces when walking to it
    trans = 0xFF;

    verb(int vrb, int objA, int objB) {       // answers verbs for this object
    case LookAt:
        egoSay("A cash machine.");
        return;                               // return ends the verb handler
    case Use:
        ...
        return;
    }
}
```

`hs_x`/`hs_y` are offsets from `x`/`y`; the resulting point must lie inside a
walkbox or `walkActorToObj()` fails.

### Statements

Supported: `if/else`, `switch/case` (fall through allowed, `default:`),
`while(cond){}`, `for(init;cond;step){}`, `do {} while(cond)`, `do {} until(cond)`,
`break`, `continue`, `breakScript()`, `delay(n)`, and blocks:

```c
cutscene(2) { ... }                 // 0 = plain code, 1 = keep verbs, 2 = hide panel
cutscene() { ... }                  // same as cutscene(0)
cutscene(1) {
    try { ... } override { ... }    // override runs on Esc / VAR_OVERRIDE
}
label: while(1) { ... break label; }        // labelled loops, break <label>
```

### Expressions

`+ - * / % << >> & | ^`, comparisons `< <= == != >= > &lt;`, logic `&& || !`
(also `&&& |||`), ternary `?:`, `isAnyOf(v,[ a,b ])`, `isAllOf`, `obj is Class`,
`obj is !Class`, `!!x` (normalise to 0/1), string concatenation with `+`, and
pointer arithmetic.  There is no `#ifndef`, no functions outside a room, and no
structs; `nibble`/`int` arrays are used as structs.

### Strings

Interpolation inside a string literal (from `scc_lexer.c`, `esc = "%ivVnsfc"`):

| Escape | Meaning |
|---|---|
| `%i{expr}` | integer |
| `%v{expr}` | verb name |
| `%n{expr}` | object/actor **name** |
| `%s{expr}` | string (a `char*` variable) |
| `%V{expr}` | voice resource |
| `%f{expr}` | charset/font |
| `%c{0..255}` | switch to a palette colour for the rest of the line |
| `%%` | a literal `%` |

Backslash escapes (`scc_unescape_string`):

| Escape | Result |
|---|---|
| `\n` | line break in a text box |
| `\k` | clear line |
| `\w` | new line, keeps the indent (used to continue a sentence) |
| `\\`, `\"` | literal backslash / quote |
| `\xHH` | any byte, e.g. `\xe2\x82\xac` for a euro sign if the charset has it |

Charsets are 8 bit: stick to ASCII unless `tools/mkchars.py` put the byte in
the charset bitmap.  `™` and `€` are **not** in Latin-1, so scripts write
"TheCloud" and "130 euro" while the baked backdrops may show the real marks.
'''

IDIOMS = r'''
## Verified idioms used by this game

- **Room travel** (`openquest/officeroom.scc`):
  `walkActorTo(VAR_EGO,x,y); waitForActor(VAR_EGO); screenEffect(0x0083); startRoom(Target);`
  and the target's `entry()` does `putActorAt(VAR_EGO,ex,ey,Target); walkActorTo(VAR_EGO,gx,gy);`.
  `0x0083` = dissolve, `0x0005` = load screen at boot.
- **Verb dispatch** (`openquest/common.scc`): `sentenceHandler()` walks the ego to
  `objA`/`objB` when `objA <= 0xF || getObjectOwner(objA) == 0xF` — small ids are
  actors, `0xF` as owner means "lying in the current room".  Room objects get ids
  >= 0x10, so an actor id and an object id never collide there.
- **Actors answer through an object**: `actorObject[actor] = HallLeft::renzeObj;`
  lets the sprite and the hotspot share one verb handler.  `dimInt(actorObject,0x10)`.
- **Class on an actor**: `setObjectClass(renze,[ 0x80 + Person, 0x80 + RenzeKind ]);`.
  `0x80` means "add", without it the class is cleared.  Several classes in one call
  work (`scvm_op.c: scvm_op_set_object_class`), but `setObjectClass` does not
  accumulate across calls, so pass everything at once.
- **Inventory**: `pickupObject(InventoryItems::laptop, InventoryItems);`.
  `setObjectOwner(item,0)` removes an item from the inventory **and kills the script
  that called it**, so item removal happens in a room script
  (`InventoryItems::buildEnvironment()`), never inside the item's own `verb()` block.
- **Question menus** (`openquest/actors.scc`): `Dialog::dialogAdd()` once per topic,
  an empty entry for topics already asked (keeps the indexes stable), then
  `Dialog::dialogStart()`; `do breakScript() while(selectedSentence < 0);` waits for
  the click; `Dialog::dialogHide()` before the answers, `Dialog::dialogClear(1)` and
  `Dialog::dialogEnd()` at the end of the loop.
- **Text**: `egoSay()`/`actorSay(a,"...")` + `waitForMessage()`.  One call per
  bubble, keep every line <= 58 characters.  `try {} override {}` around a long
  answer block so Esc can skip it (`actorSay(0xFF,"")` stops talking).
- **Panel**: `saveVerbs(first,last,slot)` / `restoreVerbs(...)` hide/show a
  contiguous verb range; `slot` 2 is the verb block, 3 the inventory block.
  Verb ids must be contiguous for a range, which is why all panel verbs are
  declared in one run in `common.sch`.
- **Cross-room access**: `ResRoom::flag`, `HallMiddle::acceptBeer(item)`.  A room
  script call is a normal call in the *caller's* script slot, so a call that
  removes an inventory item must not be made from the item's own verb handler.
- **Panel charset**: `initCharset(ResRoom::verbChset)` before drawing menu text,
  `initCharset(ResRoom::textCharset)` afterwards.
- **Cards**: `printBegin(); printColor(CARD_COLOR); printCenter(); printAt(x,y);
  print("..."); delay(300); printEnd();` inside `cutscene(2) { try {...} override {} }`.
- Charset 1 is the ScummVM GUI charset: always pin our GUI font there.
- `setScreen(0,144)` must match the backdrop height or the screen scrolls wrongly.
'''

FA = {
    "SCC_FA_VAL": 0,
    "SCC_FA_LIST": 1,
    "SCC_FA_STR": 0x402,
    "SCC_FA_ARRAY": 0x203,
    "SCC_FA_SELF_OFF": 4,
    "SCC_FA_OP": 5,
    "SCC_FA_DEFAULT": 0x10000,
    "SCC_FA_REF": 0xF00,
    "SCC_FA_BREF": 0x100,
    "SCC_FA_WREF": 0x200,
    "SCC_FA_SREF": 0x400,
}

KIND_NAME = {
    0: "value",
    1: "[values]",
    0x402: "string",
    0x203: "array",
    4: "<self offset>",
    5: "[op, values]",
}

# (suffix, last opcode nibble, argc, arg macro) as expanded by PRINT/PRINT2/PRINT3
PRINT_SUFFIX = [
    ("At", "41", 2, "SCC_FA_VAL"),
    ("Color", "42", 1, "SCC_FA_VAL"),
    ("Clipped", "43", 1, "SCC_FA_VAL"),
    ("Center", "45", 0, ""),
    ("Left", "47", 0, ""),
    ("Overhead", "48", 0, ""),
    ("Mumble", "4A", 0, ""),
    ("", "4B", 1, "SCC_FA_STR"),
    ("Begin", "FE", 0, ""),
    ("End", "FF", 0, ""),
]

ENTRY_RE = re.compile(
    r'"([A-Za-z_][A-Za-z0-9_]*)"\s*,\s*(0x[0-9A-Fa-f]+)\s*,\s*(\d+)\s*,\s*'
    r'(\d+)\s*,\s*(\d+)\s*,\s*\{([^{}]*)\}')
PRINT_RE = re.compile(r'\bPRINT([23]?)\("([A-Za-z_]+)",([0-9A-Fa-f]+)\),')
SECTION_RE = re.compile(r"static scc_func_t (scc_func_v6_v7|scc_func_v6_only|scc_func_v7_only)\[\]\s*=\s*\{")
IF0_RE = re.compile(r"#if 0.*?#endif", re.S)


def arg_kinds(body):
    """Turn one "{ SCC_FA_VAL, SCC_FA_OPC(0x0006) }" list into readable names."""
    tokens = []
    depth = 0
    token = ""
    for ch in body:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        if ch == "," and depth == 0:
            tokens.append(token)
            token = ""
        else:
            token += ch
    if token.strip():
        tokens.append(token)

    readable = []
    for tok in tokens:
        tok = tok.split("//")[0].strip()
        if not tok:
            continue
        op = re.match(r"SCC_FA_OPC\((0x[0-9A-Fa-f]+)\)", tok)
        if op:
            readable.append("[op %s]" % op.group(1))
            continue
        value = 0
        for part in tok.split("|"):
            part = part.strip()
            if part not in FA:
                raise ValueError("unknown argument kind %r" % tok)
            value |= FA[part]
        kind = value & ~FA["SCC_FA_DEFAULT"]
        name = KIND_NAME.get(kind, "kind 0x%x" % kind)
        if value & FA["SCC_FA_DEFAULT"]:
            name += " (optional)"
        readable.append(name)
    return readable


def expand_prints(body):
    """Replace PRINT(name,op) with the entries the C macro expands to."""
    def sub(match):
        variant, name, op = match.group(1), match.group(2), match.group(3)
        lines = []
        for suffix, tail, argc, macro in PRINT_SUFFIX:
            if suffix == "Begin":
                if variant == "3":
                    continue
                if variant == "2":
                    argc, macro = 1, "SCC_FA_VAL"
            args = ", ".join([macro] * argc)
            lines.append('    "%s%s", 0x%s%s, 0, %d, 0, { %s }'
                         % (name, suffix, op, tail, argc, args))
        return ",\n".join(lines)
    return PRINT_RE.sub(sub, body)


def funcs_from_table(scummc):
    """Authoritative list: scc_func.h is the table scc resolves identifiers in."""
    path = os.path.join(scummc, "scc_func.h")
    if not os.path.isfile(path):
        return []
    raw = IF0_RE.sub("", open(path, encoding="utf-8", errors="replace").read())
    scope = {"scc_func_v6_v7": "v6+v7", "scc_func_v6_only": "v6 only",
             "scc_func_v7_only": "v7 only, do not use"}
    out = []
    for match in SECTION_RE.finditer(raw):
        start = match.end()
        body = expand_prints(raw[start:raw.find("};", start)])
        for entry in ENTRY_RE.finditer(body):
            out.append({
                "name": entry.group(1),
                "opcode": entry.group(2),
                "ret": int(entry.group(3)),
                "argc": int(entry.group(4)),
                "hidden": int(entry.group(5)),
                "kinds": arg_kinds(entry.group(6)),
                "scope": scope[match.group(1)],
            })
    return out


def read_man(path):
    """Pull name, purpose, arguments and description out of one man page.

    The pages are sloppy XML (raw ampersands, inline <cmd> tags), so take the
    pieces with regular expressions instead of a parser.
    """
    raw = open(path, encoding="utf-8", errors="replace").read()
    head = re.search(r"<man\b[^>]*>", raw)
    if not head:
        return None
    name = re.search(r'name="([^"]*)"', head.group(0))
    long = re.search(r'long-name="([^"]*)"', head.group(0))

    cmd = re.search(r"<command\b.*?</command>", raw, re.S)
    args = []
    if cmd:
        args = re.findall(r'<(?:file|param)\s+name="([^"]*)"', cmd.group(0))
        seen = set()
        args = [a for a in args if not (a in seen or seen.add(a))]

    desc = re.search(r"<description>(.*?)</description>", raw, re.S)
    text = ""
    if desc:
        text = re.sub(r"<[^>]+>", " ", desc.group(1))
        text = " ".join(text.replace("&amp;", "&").split())

    long_text = " ".join((long.group(1) if long else "").replace("&amp;", "&").split())
    return {
        "name": name.group(1) if name else os.path.basename(path),
        "long": long_text,
        "args": args,
        "desc": text,
    }


def man_pages(scummc):
    out = {}
    directory = os.path.join(scummc, "man", "functions")
    for fn in sorted(os.listdir(directory)):
        if not fn.endswith(".xml"):
            continue
        entry = read_man(os.path.join(directory, fn))
        if entry:
            out[entry["name"]] = entry
    return out


def vars_from_headers(scummc):
    """#define list of include/scummVars6.s, grouped into variables and opcodes."""
    path = os.path.join(scummc, "include", "scummVars6.s")
    if not os.path.isfile(path):
        return {}
    groups = {}
    for line in open(path, encoding="utf-8", errors="replace"):
        m = re.match(r"\s*#define\s+(\w+)(?:\s+(\S+))?", line)
        if not m:
            continue
        name, value = m.group(1), (m.group(2) or "")
        if name.startswith(("VAR_", "var_")):
            key = "Variables (VAR_*)"
        elif name.startswith(("OP_", "SCUMM_")):
            continue
        elif name.isupper() and re.match(r"0x[0-9A-Fa-f]+$", value):
            key = "Opcodes / numbers"
        elif name in ("NORTH", "SOUTH", "EAST", "WEST", "FRONT", "BEHIND",
                      "OVER", "UNDER", "TOUCH", "FRONT/UNDER", "NORTH/UNDER"):
            key = "Directions"
        else:
            key = "Other defines"
        groups.setdefault(key, []).append((name, value))
    return groups


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scummc", default=DEFAULT_SCUMMC)
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.dirname(
        os.path.abspath(__file__))), "docs", "scummc-reference.md"))
    args = ap.parse_args()

    if not os.path.isdir(args.scummc):
        sys.exit("ScummC checkout not found: %s" % args.scummc)

    table = funcs_from_table(args.scummc)
    docs = man_pages(args.scummc)
    groups = vars_from_headers(args.scummc)
    if not table:
        sys.exit("no functions found in %s/scc_func.h" % args.scummc)

    rows = []
    for entry in table:
        doc = docs.get(entry["name"])
        names = doc["args"] if doc and len(doc["args"]) == len(entry["kinds"]) else []
        params = []
        for i, kind in enumerate(entry["kinds"]):
            if i < len(names):
                params.append("%s %s" % (kind, names[i]))
            else:
                params.append(kind)
        sig = "%s(%s)" % (entry["name"], ", ".join(params))
        if entry["hidden"]:
            sig += ", +%d hidden" % entry["hidden"]
        rows.append((entry, doc, sig))

    out = ["# ScummC syntax reference",
           "",
           "Generated by `tools/mkref.py` from the ScummC checkout at `%s`." % args.scummc,
           "Regenerate with `make -C tools ref`.  Do not edit the generated sections by",
           "hand; the language summary and the idiom list are maintained in `tools/mkref.py`.",
           "",
           "The function list is parsed from `scc_func.h`, the table `scc` itself resolves",
           "identifiers in: **anything not listed here does not exist**.  Descriptions come",
           "from `man/functions/*.xml`.  This game targets v6, so `v7 only` entries appear",
           "only as a warning.",
           "", LANGUAGE, IDIOMS,
           "## Built-in functions (%d)" % len(rows), ""]
    described = 0
    for entry, doc, sig in rows:
        line = "- `%s`" % sig
        if doc and doc["long"]:
            line += " — %s" % doc["long"]
            described += 1
        line += "  ·  %s, op %s%s" % (entry["scope"], entry["opcode"],
                                      ", returns a value" if entry["ret"] else "")
        out.append(line)
        if doc and doc["desc"] and doc["desc"].lower() != doc["long"].lower():
            out.append("  %s" % doc["desc"])
    out.append("")

    undocumented = sorted(e["name"] for e, doc, _ in rows if not doc)
    out += ["%d of %d functions have a man page.  The rest:" % (described, len(rows)), ""]
    for i in range(0, len(undocumented), 6):
        out.append("- " + ", ".join("`%s`" % n for n in undocumented[i:i + 6]))
    out.append("")

    out.append("## Built-in variables and defines (`include/scummVars6.s`)")
    for key in sorted(groups):
        out += ["", "### %s" % key, ""]
        for name, value in groups[key]:
            out.append("- `%s`%s" % (name, (" = `%s`" % value) if value else ""))
    out.append("")

    with open(args.out, "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    print("wrote %s (%d functions, %d documented, %d lines)"
          % (args.out, len(rows), described, len(out)))


if __name__ == "__main__":
    main()
