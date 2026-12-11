#!/usr/bin/env python3
"""Audit the positional question menus of the game.

Every conversation menu is positional: the entries are added in a fixed order and
the switch() below reads them back through the R_*/C_*/V_*/A_* index defines, so
an already answered topic is hidden with a 0 entry instead of being taken out of
the list.  Nothing in ScummC enforces that contract - drop or reorder one entry
and every answer below it shifts by one slot.  That is how "That's all. Thanks."
once played Cavac's source code management answer and never left the menu.

For each menu this script

  * reads the entries between dialogClear() and dialogStart() (all of them: a
    menu loop clears the list again at the end, and both regions must agree),
  * pairs every entry with the switch() case that answers it, using the
    ResRoom::asked* flag the entry hides and the case sets,
  * compares the position of the entry with the value of the index define the
    case is labeled with.

Anything that does not line up is printed and turns the exit code red.

    make -C /home/cavac/src/discordmeet check-menus
"""

import argparse
import re
import sys

MENU_SCRIPTS = ("talkRenze", "talkCavac", "talkCvjs", "talkAnnejan", "buyDrink")

DEFINE_RE = re.compile(r"^\s*#define\s+([A-Z][A-Z0-9_]*)\s+(\d+)\s*$")
SCRIPT_RE = re.compile(r"^\s*script\s+(\w+)\s*\(")
ENTRY_RE = re.compile(r'sentence\[0\] = "(.*?)";')
ADD_RE = re.compile(r"^\s*Dialog::dialogAdd\(")
CASE_RE = re.compile(r"^\s*case\s+([A-Z][A-Z0-9_]*)\s*:")
STATE_RE = re.compile(r"ResRoom::(\w+)")
SETONE_RE = re.compile(r"ResRoom::(\w+)\s*=\s*1\s*;")


def menu_regions(lines):
    """[[ (position, text, flags) ], ...] - one list per dialogClear()/dialogStart() pair."""
    regions, entries, chunk = [], [], []
    inside = False
    for line in lines:
        if "Dialog::dialogClear(1)" in line:
            inside, entries, chunk = True, [], []
            continue
        if not inside:
            continue
        if "Dialog::dialogStart" in line:
            if entries:
                regions.append(entries)
            entries, chunk, inside = [], [], False
            continue
        if ENTRY_RE.search(line) or re.match(r"^\s*(unless|if)\s*\(", line):
            chunk.append(line)
            continue
        if ADD_RE.match(line):
            flags = set()
            text = None
            for piece in chunk:
                found = ENTRY_RE.search(piece)
                if found:
                    text = found.group(1)
                flags |= set(STATE_RE.findall(piece))
            entries.append((len(entries), text, flags))
            chunk = []
    if entries:
        regions.append(entries)
    return regions


def switch_cases(lines):
    """[(define, flags the case sets, ends the menu)] for the menu's switch()."""
    cases, name, flags, done = [], None, set(), False
    has_default = False
    for line in lines:
        case = CASE_RE.match(line)
        if case:
            if name:
                cases.append((name, flags, done))
            name, flags, done = case.group(1), set(), False
            continue
        if re.match(r"^\s*default\s*:", line):
            has_default = True
        if name:
            flags |= set(SETONE_RE.findall(line))
            if re.match(r"^\s*done\s*=\s*1\s*;", line):
                done = True
            if re.match(r"^\s*break\s*;", line):
                cases.append((name, flags, done))
                name, flags, done = None, set(), False
    if name:
        cases.append((name, flags, done))
    return cases, has_default


def scripts(text):
    """{name: lines} for the menu scripts we care about."""
    out, name, buf = {}, None, []
    for line in text.split("\n"):
        found = SCRIPT_RE.match(line)
        if found:
            if name:
                out[name] = buf
            name, buf = found.group(1), []
        if name:
            buf.append(line)
    if name:
        out[name] = buf
    return {k: v for k, v in out.items() if k in MENU_SCRIPTS}


def index_defines(defines, body, cases):
    """The index defines of this menu: every define sharing its case-label prefix.

    The prefix comes from the case labels, the members from the whole file: the
    closing entry is answered by "default:", so its *_BYE define never appears
    in the body and would otherwise go missing.
    """
    prefixes = {}
    for case in cases:
        name = case[0]
        if "_" in name:
            prefixes.setdefault(name.split("_")[0], 0)
            prefixes[name.split("_")[0]] += 1
    if not prefixes:
        return {}
    prefix = max(prefixes, key=prefixes.get)
    return {name: value for name, value in defines.items()
            if name.startswith(prefix) and not name.endswith("_TOPICS")}


def name_of(indexes, value):
    """Human readable name for an index value, used in error messages."""
    for key, num in indexes.items():
        if num == value:
            return key
    return f"index {value}"


def audit(path, defines_by_file, verbose):
    text = open(path).read()
    defines = defines_by_file[path]
    problems = 0

    for name, body in scripts(text).items():
        regions = menu_regions(body)
        if not regions:
            print(f"{path} {name}: WRONG - no dialogClear()/dialogStart() menu found")
            return problems + 1

        cases, has_default = switch_cases(body)
        indexes = index_defines(defines, body, cases)
        if not indexes:
            print(f"{path} {name}: {len(regions[0])} entries, no index defines "
                  f"(literal choice numbers) - nothing to check")
            continue

        top = max(indexes.values())
        values = sorted(indexes.values())
        if values != list(range(top + 1)):
            print(f"{path} {name}: WRONG - index defines are {values}, expected 0..{top}")
            problems += 1

        # A menu loop clears the list more than once; every region must be equal.
        for n, region in enumerate(regions[1:], 1):
            if [(t, f) for _, t, f in region] != [(t, f) for _, t, f in regions[0]]:
                print(f"{path} {name}: WRONG - menu rebuild #{n} adds a different list")
                problems += 1

        entries = regions[0]
        print(f"{path} {name}: {len(entries)} entries, indexes 0..{top}, "
              f"{len(regions)} rebuild(s)")
        if len(entries) != top + 1:
            print(f"  WRONG: {len(entries)} entries for indexes 0..{top}")
            problems += 1

        # Pair by position (that *is* the contract) and let the ResRoom::asked* flags
        # prove that the pairing is the intended one.
        by_value = {indexes[c[0]]: [c[1], c[2], c[0]] for c in cases if c[0] in indexes}
        for name, value in indexes.items():
            if name.endswith("_BYE") and value not in by_value:
                # Answered by the default: branch instead of its own case.
                by_value[value] = [set(), True, name]
        for value in range(top + 1):
            if value not in by_value:
                print(f"  WRONG: index {value} ({name_of(indexes, value)}) has no switch case")
                problems += 1
                by_value[value] = [set(), False, name_of(indexes, value)]

        for pos, text_entry, flags in entries:
            if pos > top:
                print(f"  {pos}: {text_entry!r} -> WRONG - no index define for slot {pos}")
                problems += 1
                continue
            cflags, done, label = by_value[pos]
            mark = "ok"
            if flags and cflags and not (flags & cflags):
                elsewhere = [by_value[v][2] for v in range(top + 1) if flags & by_value[v][0]]
                mark = "WRONG"
                print(f"  {pos}: {text_entry!r} -> {label} = {pos} but its flag is answered by "
                      f"{elsewhere or 'no case'}")
            elif flags and not cflags:
                elsewhere = [by_value[v][2] for v in range(top + 1)
                             if v != pos and flags & by_value[v][0]]
                if elsewhere:
                    mark = "WRONG"
                    print(f"  {pos}: {text_entry!r} -> {label} = {pos} but its flag belongs to "
                          f"{elsewhere}")
            if mark == "WRONG":
                problems += 1
            if verbose or mark == "WRONG":
                print(f"  {pos}: {text_entry!r} -> {label} = {pos} {mark}")

        if has_default and not name_of(indexes, top).endswith("_BYE"):
            print(f"  WRONG: menu ends with default: but slot {top} is "
                  f"{name_of(indexes, top)}, not a *_BYE exit entry")
            problems += 1

    return problems


def main():
    ap = argparse.ArgumentParser(description="audit the positional question menus")
    ap.add_argument("files", nargs="*", help=".scc files (default: the three that have menus)")
    ap.add_argument("-v", "--verbose", action="store_true")
    args = ap.parse_args()

    files = args.files or ["hall_left.scc", "hall_mid.scc", "outside.scc"]
    defines_by_file = {}
    for f in files:
        defines_by_file[f] = {}
        for line in open(f):
            d = DEFINE_RE.match(line)
            if d:
                defines_by_file[f][d.group(1)] = int(d.group(2))

    problems = 0
    for f in files:
        problems += audit(f, defines_by_file, args.verbose)

    if problems:
        print(f"\n{problems} menu index problem(s): an answer would play for the wrong question.")
        return 1
    print("\nall menus match their index defines.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
