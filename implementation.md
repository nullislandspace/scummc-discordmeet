# discordmeet — implementation plan

A small ScummVM adventure made with **ScummC** (`scc`/`sld`/`cost`/`char`/`soun`/`boxedit`).
Player: **Tanja Greenhorn**, blonde with a ponytail, who wants to develop and release an
open source multiplayer 3D game ("**FighterChess**", BattleChess-like) that plays over LoRa
on the **Tanmatsu**.

This file is the single source of truth for scope and progress. Update the checkboxes and the
Progress Log as work happens; never delete log lines.

---

## 0. Progress tracking

**Legend**

| Mark | Meaning |
|---|---|
| `- [ ]` | not started |
| `- [x]` | done and verified with the phase's *Verify* command |
| `~` in status column | work exists but verification failed or is pending |
| `BLOCKED` | needs a decision from the user or a GUI/root step |

**Dashboard** (update the two number columns whenever a task is ticked)

| Phase | Title | Status | Done | Total | Verify |
|---|---|---|---:|---:|---|
| 0 | Toolchain sanity | DONE | 5 | 5 | `make -C . all` + `--detect` |
| 1 | Build skeleton + `make install` | not started | 0 | 9 | `make install` |
| 2 | Fonts, cursor, verbs, sentence line | not started | 0 | 8 | `make && scummvm` |
| 3 | Room art + walkboxes + room travel | not started | 0 | 14 | walk Tanja through all 4 rooms |
| 4 | Ego actor (Tanja) | not started | 0 | 8 | walk + talk animations visible |
| 5 | Inventory, money, item objects | not started | 0 | 10 | item pick/use matrix |
| 6 | Outside screen (door + vending machine) | not started | 0 | 9 | buy both drinks |
| 7 | Hall left (ATM, Renze, App Repository) | not started | 0 | 15 | Tanmatsu + manual in inventory |
| 8 | Hall middle (Cavac, CVJS, Annejan) | not started | 0 | 14 | 3 NPCs answered |
| 9 | Hall right (TheCloud + cutscene) | not started | 0 | 10 | FighterChess in inventory |
| 10 | Publish + end screen | not started | 0 | 7 | full playthrough |
| 11 | Sound, music, polish, save/load | not started | 0 | 10 | playtest notes clean |
| 12 | Release to `~/games/discordmeet` | not started | 0 | 6 | `make install` + playtest |

Progress counters (recompute with the command below, paste the output into the Progress Log):

```sh
grep -c '^- \[x\]' /home/cavac/src/discordmeet/implementation.md   # done
grep -c '^- \[ \]' /home/cavac/src/discordmeet/implementation.md   # open
```

**How to resume this project in a new session**

1. Read this file, especially the Dashboard and the last 3 Progress Log entries.
2. `make -C /home/cavac/src/discordmeet` (must succeed) and
   `/usr/games/scummvm --detect --path=/home/cavac/src/discordmeet`.
3. Pick the lowest-numbered phase that is not DONE and finish its next unchecked task.

---

## 1. Verified environment facts (checked 2026-12-09 on rosetta)

| Fact | Evidence |
|---|---|
| ScummC checkout + build exist | `~/src/scummc`, build dir `~/src/scummc/build.rosetta/x86_64-gnu-gcc-15.2.0-debug/` (`scc`, `sld`, `cost`, `char`, `soun`, `boxedit`, `costview`, `scvm`, `midi`, `imgsplit`, `imgremap`, `palcat`, `raw2voc`, `zpnn2bmp`) |
| `SCUMMC` env var | exported in `~/.bashrc_cavac` as `export SCUMMC=$HOME/src/scummc`; the repo Makefile also defaults to it |
| Repo already includes a working stub | `Makefile`, `common.sch`, `common.scc`, `lobby.scc`, `fonts/vera.bmp`, `fonts/vera-gui.bmp`, `graphics/rooms/lobby.bmp` (320x144) |
| `make` works out of the box | produced `common.roobj`, `lobby.roobj`, `scummc6.000`, `scummc6.001`, `vera.char`, `vera-gui.char`, `discordmeet.dep` |
| `make tentacle` works for `tentacle.000`/`tentacle.001` | `sld -o tentacle -key 0x69` |
| **Stock ScummVM 2026.1.0 cannot detect `scummc6.*`** | `scummvm --list-games --engine=scumm` has no `scummc6` entry; `--detect` on `scummc6.000` finds nothing |
| **DOTT-masked output IS detected** | after `make tentacle`, `scummvm --detect --path=...` reports `scumm:tentacle  Day of the Tentacle` (3 variants) |
| `make tentacle` currently fails at `monster.sou` | `sld` emits no `tentacle.sou` while the game has zero sound resources → `cp: cannot stat 'tentacle.sou'`. Fix: ship at least one `.soun` (Phase 1) |
| Room geometry for v6 | room `image` is **320x144** 8-bit BMP; virtual screen is 320x200, bottom 56 px are verb/sentence area (`setScreen(0, 144)`) |
| Charset BMPs are grid bitmaps | `fonts/vera.bmp` 800x248, `fonts/vera-gui.bmp` 800x224 (4-bit BMP); `char` can also render from TTF (`-ifont/-obmp/-ochar`) — DejaVu/Noto TTFs are installed |
| Walkboxes are binary `boxd`/`BOXM` files | `graphics/rooms/back01.box` in the example; authored with `boxedit` (GTK), referenced as `boxd = "graphics/rooms/x.box"` |
| Costumes | `.scost` source → `cost` → `.cost` (v6 COST format) + generated `<name>_anim.sch` header with animation id defines |
| Sounds | `.voc` → `soun -voc` → `.soun`; `soun` also accepts `-omid/-ogm` for MIDI music blocks; raw 8-bit unsigned mono → `.voc` via `raw2voc -r <rate>` |
| Resource keywords in `.scc` are only `chset`, `cost`, `sound` | `scc_lexer.c:47,50,68` — music is declared as `sound` and started with `startMusic()` |
| Linker sizing knobs | `sld --max-object/--max-array/--max-flobj/--max-inventory` (defaults in `scc_ld.c:1381-1384`: local 200, array 100, flobj 20, inventory 20) |
| Tanmatsu hardware facts for dialogue | `docs.tanmatsu.cloud/hardware/` + `src/hardware/specifications/index.md` (fetched 2026-12-09); LoRa module confirmed |

**Copyright rules for this project (non-negotiable)**

- Drinks are named **AlmZudler** (never the real brand) and beer stays generic.
- All art must be original. Example-game art (`openquest`, licensed to Michael Sheail) is for
  code-idiom reference only — never copy a pixel or a `.voc`.
- Renze is an original character ("bearded hardware vendor in a striped shirt"), not a copy of
  any existing game character. Only the archetype is borrowed.
- The DOTT masking only reuses file names + the `0x69` key so that stock ScummVM detects the
  game. No Day of the Tentacle asset is shipped, and the install README must say so.
- `TheCloud™` and `FighterChess` are invented for this game.

---
## 2. Design bible

### 2.1 Story beats

Tanja arrives outside a conference hall with almost nothing but her laptop. She needs money,
drinks to loosen up three developers, a Tanmatsu, a working development environment, the answers
of three experts, and a cloud build — then she publishes her game and the game ends.

### 2.2 Cast

| Actor | Look | Where | Gate |
|---|---|---|---|
| Tanja Greenhorn (ego) | blonde, ponytail, green jacket | starts outside | — |
| Renze | bearded vendor, striped shirt, table full of boards | Hall left | none |
| Cavac | old man, grey beard, cap | Hall middle, left | must be given **AlmZudler** first |
| CVJS | young man, blonde hair | Hall middle, centre | none |
| Annejan | veteran dev, brown hair, hoodie | Hall middle, right | must be given **beer** first |

### 2.3 Rooms (7, well inside v6 limits)

| Room id | File | Screen | Contents (left → right) |
|---|---|---|---|
| `ResRoom` | `common.scc` | resource room (no image) | charsets, cursor object, global scripts |
| `Outside` | `outside.scc` | screen 0 | vending machine (x≈40-110), hall door (x≈210-280), fence/hedge decor |
| `HallLeft` | `hall_left.scc` | screen 1 | exit door (x≈18-60), ATM (x≈70-120), Renze + table (x≈140-230), bookshelf + "App Repository" sign (x≈250-315) |
| `HallMid` | `hall_mid.scc` | screen 2 | Cavac (x≈45), CVJS (x≈160), Annejan (x≈265), banner "Tanmatsu Dev Room" |
| `HallRight` | `hall_right.scc` | screen 3 | big floating cloud "TheCloud" (x≈120-230, y≈20-70), power cable, desk |
| `CutScene` | `cutscene.scc` | full-screen black card | "Later that day." / "Much, much later..." |
| `EndRoom` | `end.scc` | full-screen card | "I published my game" + thanks + restart prompt |

Room travel: walking Tanja onto the edge hotspot triggers the transition
(`walkActorTo` → `waitForActor` → `startRoomWithEgo`), e.g. reaching the door in `Outside`
enters `HallLeft` at x=70. Screen edges (x<8 or x>312) in `HallLeft/Mid/Right` walk to the
neighbouring hall room.

### 2.4 Objects

| Object | Room | Verb reactions |
|---|---|---|
| `vendingMachine` | Outside | LookAt: "A drink vending machine. One euro a bottle."; Use: buy menu (beer, AlmZudler, "out of stock" states) |
| `hallDoor` | Outside / HallLeft | Use or WalkTo: travel |
| `atm` | HallLeft | Use: €132 once, then refusal; LookAt: "Free money. Suspicious." |
| `renze`, `renzeTable` | HallLeft | TalkTo: question menu; LookAt table: electronics flavour |
| `electronics` | HallLeft | LookAt: several short descriptions (Tanmatsu, dev boards, LoRa antennas) |
| `bookshelf`, `appRepoSign` | HallLeft | LookAt: "App Repository"; Use with `fighterchess`: publish |
| `theCloud` | HallRight | Use with `laptop` → refusal; Use with `devenv` → gate check |
| inventory items | `inventoryitems.scc` | `laptop`, `manual`, `tanmatsu`, `beer`, `almzudler`, `wallet`, `fighterchess` |

Item pairings that must be handled explicitly: `manual`+`laptop` (build environment),
`almzudler`+`cavac`, `beer`+`annejan`, `laptop`/`devenv`+`theCloud`,
`fighterchess`+`bookshelf`, `wallet`+LookAt (money report).

### 2.5 Verbs (18 verb slots, keep it tight)

`WalkTo`, `WalkToXY`, `LookAt`, `TalkTo`, `Use`, `Give`, `PickUp`, `SntcLine` (sentence line),
`backgroundVerb`, `invSlot0..invSlot7`, `invUp`, `invDown`.
Verb layout: one sentence line at the top of the verb strip + 6 round buttons below it, like the
`openquest` example. Classes: `Openable`, `Pickable`, `Person`.

### 2.6 Inventory (8 visible slots, arrows for page 2)

| Item | Name string | States | Notes |
|---|---|---|---|
| `laptop` | "laptop" | 0 closed, 1 open | renamed to "development environment" via `setObjectName` after the manual step |
| `manual` | "First steps manual" | 0 | removed together with `tanmatsu` on use-with-laptop (see open question Q1) |
| `tanmatsu` | "Tanmatsu" | 0 | given by Renze |
| `beer` | "bottle of beer" | 0 | consumed by Annejan |
| `almzudler` | "bottle of AlmZudler" | 0 | consumed by Cavac |
| `wallet` | "wallet" | 0 | LookAt reports `ResRoom::euros` |
| `fighterchess` | "FighterChess" | 0 | produced by TheCloud; needed by the App Repository |

### 2.7 Money model

`ResRoom::euros` (int). €0 at start.

| Event | Δ | Result |
|---|---:|---|
| ATM, first use | +132 | €132 |
| Vending machine (beer) | −1 | €131 |
| Vending machine (AlmZudler) | −1 | €130 |
| "Shut up and take my money!" | −130 | €0 |

The economy is deliberately exact: 132 − 1 − 1 − 130 = 0. Buying both drinks *and* the Tanmatsu
consumes all money, which is what makes Cavac's and Annejan's thirst a real puzzle.
Guard every purchase with `if(euros < price) { egoSay("I have no money."); ... }`.

### 2.8 State flags (all in `ResRoom`, reached as `ResRoom::flag`)

| Flag | Set when | Consumed by |
|---|---|---|
| `bit usedAtm` | ATM used once | ATM refusal, Renze purchase gate |
| `int renzeFacts` | each distinct Renze answer | needs `>= 3` |
| `bit offeredMoney` | "Shut up and take my money!" used | `tanmatsu` + `manual` granted |
| `bit gaveCavac` | AlmZudler given to Cavac | Cavac Q&A unlocked |
| `int cavacFacts` | each Cavac answer | TheCloud gate |
| `bit gaveAnnejan` | beer given to Annejan | Annejan Q&A unlocked |
| `int annejanFacts` | each Annejan answer | TheCloud gate |
| `bit askedCVJS` | both CVJS answers done | TheCloud gate |
| `bit knowsCloud` | Annejan mentions TheCloud | optional hint text only |
| `bit builtEnv` | manual + laptop | laptop → "development environment" |
| `bit hasGame` | TheCloud finished | App Repository |
| `bit published` | game used on bookshelf | end screen |
| `int stockBeer`, `int stockAlm` | vending machine stock (start 1/1) | sold-out state |

**TheCloud gate** = `usedAtm && renzeFacts>=3 && offeredMoney && builtEnv && cavacFacts>=3 &&
annejanFacts>=3 && askedCVJS`. (Cavac has 3 topics, Annejan has 3 topics, CVJS has 2.)

### 2.9 Dialogue: exact text

Ego lines are `egoSay(...)`, NPC lines `actorSay(npc, ...)`. Keep every line ≤ 60 chars so the
talk box never needs manual splitting; split longer answers into several `egoSay`/`actorSay`
calls separated by `waitForMessage()`.

**Renze — Tanmatsu facts** (factual, from `docs.tanmatsu.cloud/hardware/`; menu shows only
unasked topics + the money topic when unlocked)

| Topic | Answer |
|---|---|
| "What processor is in it?" | "An ESP32-P4NRW32. Dual core 32 bit RISC-V, up to 400 MHz, 32 MB RAM." |
| "How much storage?" | "16 MB quad-SPI flash for firmware and apps, plus a micro SD card slot on SDIO 2 and 3." |
| "Tell me about the screen." | "3.97 inch, 480x800, 65536 colors on an ST7701S controller over 2 lane MIPI DSI." |
| "What connectors does it have?" | "USB-C device through a USB hub, USB-A host at 480 Mbit, Qwiic I2C/I3C, CATT, camera, headphones." |
| "Does it have radio?" | "WiFi 6, BLE 5.3 and 802.15.4 mesh on an ESP32-C6 module. And LoRa, of course." |
| "What about LoRa?" | "An E22-900M22S in the 868/915 MHz band, IPEX antenna, SMA on the cased version." |
| "How do I type on it?" | "69 keys plus six colored function keys, with backlight. Very nice typing." |
| "Is there sound?" | "An ES8156 codec, an amplifier and a small 8 ohm speaker. Or headphones." |
| "What else is on the board?" | "A CH32V203 coprocessor for keys, LEDs, clock and power. Six RGB LEDs and an IMU." |
| "How big and heavy is it?" | "12 by 13.5 by 1.8 cm and 215 gram, case and battery included." |
| "How long does the battery last?" | "2500 mAh LiPo. A full day of hacking, easily." |
| "Is it open?" | "Open hardware and open software. Documentation is CC-BY, so you may read it all." |
| **Unlocked topic** | "Shut up and take my money!" → "€130, and you get the manual too." → Tanmatsu + manual appear |

Renze refusals: "That will cost you 130 euro." (before money is withdrawn),
"I'm all talked out. Ask me later." (after purchase), LookAt: "Renze. He sells boards and opinions."

**Cavac** (locked until AlmZudler is given)

Refusal: "*cough* I've been answering questions all day long. *cough* My throat is dry and i can hardy talk *cough* *cough*"
Give AlmZudler: "Ah. That's the stuff. Ask me anything."

| Topic | Answer |
|---|---|
| "What is GraceLoader?" | "It's a pretty nifty loader for your game that provides all the basic runtime environment. It also comes with an emulator you can run on your Linux laptop." |
| "What is SynthEngine3D?" | "A basic 3D game engine that provides graphic rendering, music and SFX playback, in-game menus, remappable keys and support for external USB keyboards and mice." |
| "What is source code management?" | "Oh, that's an easy way to track your changes so you don't loose progress. You can use git. Make sure you also push all changes to github. That way, if your computer breaks, you still got a copy of everything." |

**CVJS**

| Topic | Answer |
|---|---|
| "What is LoRa?" | "It's Long Range radio communication without internet. Make sure you configure it in a way that you comply to your local laws!" |
| "What is Meshcore?" | "It's a protocol to network many devices over LoRa. It allows you to chat with people without using the internet." + "You could probably also send game messages on a dedicated channel, just make sure not bother other people, and keep the traffic low." |

**Annejan** (locked until beer is given)

Refusal: "Sorry. I've been talking since eight in the morning. My throat is killing me."
Give beer: "Ah, much better. What do you want to know?"

| Topic | Answer |
|---|---|
| "How do I develop a game quickly?" | "Just use TheCloud. There is connection point in the next room." (sets `knowsCloud`) |
| "What do I need to develop a game?" | "You need a development environment and you need to know your basics. Make sure to also talk to the other people in the room." |
| "How do I make a good game?" | "Playtest a lot. If you don't like playing your own game, nobody else will." + "Rethink your approach, try different things, then playtest again. Do this until you like it. Then upload to the app repository and ask for feedback." |

**ATM**: first Use "I'll take all the money this machine gives me." (+€132); later "I don't want to withdraw any more money."
**Vending machine**: "One euro a bottle. What will it be?" → sold out: "The machine is empty."
**TheCloud**: with `laptop`: "I need to prepare my laptop first."; with `devenv` but incomplete info: "I don't have enough information to write a good prompt."; success → CutScene → "I think i got it!" + `fighterchess`
**App Repository**: without game: "They will not take an empty shelf."; with game: "I published my game" → EndRoom
**LookAt everywhere**: one short, funny line per object (34 objects max, write them in a table first).

### 2.10 Intended full walkthrough (also the test script, see §7)

ATM → Renze ×3 facts → "Shut up and take my money!" → machine ×2 (AlmZudler, beer) → manual+laptop →
Hall middle → AlmZudler+Cavac ×3 → CVJS ×2 → beer+Annejan ×3 → TheCloud → cutscene → bookshelf → end.
## 3. Engine decisions

- **Target version:** ScummC v6 (`TARGET_VERSION = 6`, output base name `scummc6`). v6 is the
  well-supported target; v7 (`scummc7`) is only partially supported by ScummC.
- **Shipping format:** because stock ScummVM does not detect `scummc6.*`, ship the DOTT-masked
  build: `sld -o tentacle -key 0x69` → `tentacle.000`, `tentacle.001`, `monster.sou`
  (= copy of `tentacle.sou`). Verified: `--detect` reports `scumm:tentacle`.
  Keep `make` (unmasked `scummc6.*`) for ScummC's own `scvm` VM and for a patched ScummVM.
- **Screen:** `setScreen(0, 144)`; room images 320x144 8-bit BMP; verb strip occupies y=144..199.
- **Palette:** one shared 256-colour room palette per room; actor costumes use the palette window
  they declare with `palette([224-255])` in the `.scost` (as the example does). Decide the palette
  once in Phase 3 and reuse it in every generated asset so `cost`/`char` never remap colours.
- **Charsets:** charset 1 is forced for the ScummVM GUI (`chset guiCharset @ 1 = "vera-gui.char"`),
  a second charset for talk text, a third for the small dialog/question menu, a fourth for verb
  labels. Generate from DejaVu/Noto TTFs with `char -obmp` then `char -ochar`.
- **Question menu:** ScummC has no built-in conversation menu. Implement one helper in `ResRoom`:
  `script askMenu(int npc, char* title, char** topics, int count)` that draws numbered lines with
  the small charset and `printAt`, polls `VAR_VIRT_MOUSE_X`/`VAR_VIRT_MOUSE_Y` for hover and
  `VAR_LEFTBTN_HOLD` for click, and accepts number keys via `VAR_KEYPRESS`. Returns the chosen
  index or −1 for "never mind". Only unasked topics are passed in.
- **Cutscenes:** wrap with `try { ... } override { if(VAR_OVERRIDE) { ... } }` like the example,
  so Esc skips them; `VAR_CUTSCENEEXIT_KEY` is already wired in `common.scc`.
- **Save/load:** out of scope for v1 (ScummC save/load is flaky); a 30-second playthrough does not
  need it. Deferred to Phase 11 as optional.

## 4. Target repository layout

```
discordmeet/
  Makefile                  # includes $(SCUMMC)/examples/example.mak, adds run/install/assets
  implementation.md         # this file
  README.md                 # how to build and play (written in Phase 12)
  common.sch  common.scc    # verbs, classes, actors, flags, ResRoom, askMenu, item ids
  lobby.scc                 # delete once Outside works (keep as title screen stub until Phase 3)
  outside.scc/.sch  hall_left.scc/.sch  hall_mid.scc/.sch  hall_right.scc/.sch
  inventoryitems.scc/.sch   # inventory objects + item verb matrix
  dialog.scc/.sch           # Renze/Cavac/CVJS/Annejan topic tables
  cutscene.scc  end.scc  verbs.scc/.sch  actors.scc/.sch
  fonts/                    # vera.bmp vera-gui.bmp dialog.bmp verbs.bmp  (source bitmaps)
  graphics/rooms/           # outside.bmp hall_left.bmp hall_mid.bmp hall_right.bmp cloudcard.bmp endcard.bmp
  graphics/rooms/*.box      # walkboxes (boxedit)
  graphics/rooms/*_mask1.bmp# optional zplane masks for depth effects
  graphics/tanja/frames/    # stand_*.bmp walk_[EWN S]_NN.bmp talk_*.bmp
  graphics/cavac/frames/  graphics/cvjs/frames/  graphics/annejan/frames/  graphics/renze/frames/
  graphics/background_items/ # vending_machine.bmp atm.bmp table.bmp bookshelf.bmp thecloud.bmp door.bmp
  graphics/inventory_items/  # laptop.bmp laptop_open.bmp manual.bmp tanmatsu.bmp beer.bmp almzudler.bmp wallet.bmp fighterchess.bmp
  graphics/cursor/           # cursor.bmp
  costumes/                  # tanja.scost cavac.scost cvjs.scost annejan.scost renze.scost
  sounds/                    # *.voc sources -> *.soun
  tools/                     # asset generators (Python), see §5
  builds/                    # (optional) out-of-tree build dirs, gitignored
```

`.gitignore` additions: `*.roobj *.char *.cost *.soun *.dep scummc6.* tentacle.* monster.sou
discordmeet.md5 tools/out/` (already partly present).

## 5. Asset generation pipeline

Everything is generated in-repo with scripts so the game is reproducible and 100% original.

- **Fonts** — `tools/mkfonts.sh`:
  `char -obmp fonts/vera.bmp -ifont /usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf -charwidth 800 -charheight 1100 -resx 96 -resy 96 -linespace 2 -force-palette 4 -width 800`
  then `char -ochar vera.char -ibmp fonts/vera.bmp`. Values are tuned in Phase 2 (the example uses
  800x248 for body text, 800x224 for the GUI font, 800x104 for verb labels). Verify by reading the
  talk box in-game; if glyphs clip, raise `-charheight`/`-linespace`.
- **Rooms** — `tools/mkrooms.py` (PIL): draws the 320x144 backdrops from primitives (walls, floor
  perspective, counters, shelf, vending machine, cloud), quantises to the shared 256-colour palette
  and writes 8-bit BMPs. One script per room, deterministic, `--preview` writes a PNG to `tools/out/`
  so the art can be eyeballed with any viewer.
- **Sprites (items, props)** — `tools/mksprites.py` (PIL): each prop drawn on a transparent 8-bit
  grid with a black mask colour, exact `w`/`h` matching the `object` declaration.
- **Character frames** — `tools/mkchars.py` (PIL): 4 standing directions, 4×2 walking frames, 2 talk
  frames per actor, plus a shadow-friendly bottom row. Costume frames are ~40x60 px for the NPCs and
  ~40x64 for Tanja; `position = { -13, -42 }`-style anchor in the `.scost` matches the frame size.
  Six directions are emulated the way the example does it (mirror the E/W frames with `flags = FLIP`).
- **Walkboxes** — primary: `boxedit` (GTK GUI, run by the user or with an escalated launch),
  `boxedit -i graphics/rooms/hall_left.bmp` then save as `graphics/rooms/hall_left.box`.
  Fallback: `tools/mkbox.py` writes the `boxd`/`BOXM` block directly (format reverse-documented in
  Phase 3 from `graphics/rooms/back01.box` and `scc_box.c`) so walkboxes can be scripted.
- **Sounds** — `tools/mkvoc.py` synthesises 8-bit unsigned mono `.raw` (beeps, coins, door, bottle,
  purchase jingle, cloud hum), then `raw2voc -r 11025 -o sounds/coin.voc sounds/coin.raw`.
- **Music** — `tools/mkmidi.py` writes a minimal General-MIDI file (no external dependency) →
  `soun -omid sounds/title.mid -o sounds/title.soun`; declared as `sound titleMusic = "title.soun";`
  and started with `startMusic(titleMusic)`. Verify in Phase 11 that the block lands in
  `tentacle.sou` and plays; if `soun -omid` misbehaves, fall back to a VOC loop.
- **`make assets`** runs all generators; `make` alone must never regenerate art.

## 6. Build system

Keep `Makefile` as an `example.mak` wrapper and add the targets below. `example.mak` already
provides `all`, `clean`, `distclean`, `deps`, `test`, `test-ref`, `tentacle`.

```make
INSTALL_DIR ?= $(HOME)/games/discordmeet
OUT      = tentacle.000 tentacle.001 monster.sou

install: tentacle monster.sou README.md
	install -d $(INSTALL_DIR)
	install -m 0644 $(OUT) README.md $(INSTALL_DIR)/
	@echo "Installed to $(INSTALL_DIR)"
	@echo "Play:  scummvm --path=$(INSTALL_DIR)"

uninstall:
	rm -rf $(INSTALL_DIR)

run: install
	scummvm --path=$(INSTALL_DIR)

detect: install
	scummvm --detect --path=$(INSTALL_DIR)

assets:
	$(MAKE) -C tools all

check: all detect
	@echo "build + detection OK"
```

Known build gotchas to encode in the Makefile:

- `monster.sou` only exists if the linker emitted `tentacle.sou`, which requires **at least one
  `sound` resource in the game**. Phase 1 therefore adds `sounds/coin.voc` + a `coin` sound
  declaration. (Verified failure 2026-12-09: `cp: cannot stat 'tentacle.sou'`.)
- `%.cost` generates `<name>_anim.sch` as a side effect; those generated headers must be
  `#include`d by the room that uses the costume (as the example does with `zob_anim.sch`) and
  gitignored.
- If the linker reports MAXS exhaustion, raise `SLD_FLAGS += --max-object 40 --max-array 40`
  rather than deleting features.
- `SCUMMC ?= $(HOME)/src/scummc` must stay overridable, and `override GAME_DIR := .` must stay
  so the game can live outside `$(SCUMMC)/examples/`.
---

## 7. Phases

### Phase 0 — Toolchain sanity (DONE, 5/5)

- [x] Locate ScummC checkout and build directory (`~/src/scummc`, `build.rosetta/x86_64-gnu-gcc-15.2.0-debug`)
- [x] Confirm the existing stub compiles: `make -C /home/cavac/src/discordmeet` → `scummc6.000`, `scummc6.001`, `*.char`, `*.roobj`
- [x] Confirm masked link: `make tentacle` → `tentacle.000`, `tentacle.001` (link step OK; `monster.sou` missing, tracked in Phase 1)
- [x] Confirm detection: `scummvm --detect --path=/home/cavac/src/discordmeet` → `scumm:tentacle` ×3; `scummc6.*` alone is **not** detected
- [x] Collect factual Tanmatsu specs from `docs.tanmatsu.cloud/hardware/` for the Renze dialogue (§2.9)

**Evidence note:** the stub build wrote `common.roobj`, `lobby.roobj`, `discordmeet.dep`,
`scummc6.000`, `scummc6.001`, `tentacle.000`, `tentacle.001` — all gitignored build output.

### Phase 1 — Build skeleton + `make install` (0/9)

Goal: the repo builds a *playable stub* end to end and installs it, so every later phase has a
fast loop.

Files: `Makefile`, `README.md`, `sounds/coin.voc`, `tools/mkvoc.py`, `common.sch`, `common.scc`

- [ ] Replace `lobby.scc` with `outside.scc` (placeholder art allowed) and drop the `Lobby` room from `common.sch`
- [ ] Add `sounds/` + `tools/mkvoc.py` and generate `coin.voc`; declare `sound coinSnd = "coin.soun";` in `ResRoom` so `tentacle.sou`/`monster.sou` are produced
- [ ] Add `install`, `uninstall`, `run`, `detect`, `assets`, `check` targets exactly as in §6
- [ ] `make -C /home/cavac/src/discordmeet install` creates `~/games/discordmeet` with `tentacle.000 tentacle.001 monster.sou`
- [ ] `scummvm --detect --path=$HOME/games/discordmeet` lists `scumm:tentacle`
- [ ] `scummvm --path=$HOME/games/discordmeet` starts and shows the placeholder room (GUI launch: ask for approval)
- [ ] `make -C ... test-ref` then `make test` records md5s of the three shipped files in `discordmeet.md5`
- [ ] `.gitignore` extended per §4
- [ ] Progress Log entry: stub runs, all three output files present

**Acceptance:** a clean `make clean && make install` works from scratch and ScummVM auto-detects
the installed game.

### Phase 2 — Fonts, cursor, verbs, sentence line (0/8)

Goal: the whole UI shell exists and reacts, with no gameplay yet.

Files: `fonts/*.bmp`, `tools/mkfonts.sh`, `verbs.scc`, `verbs.sch`, `graphics/cursor/cursor.bmp`, `common.scc`

- [ ] Generate 4 charsets (body, GUI, dialog-small, verb labels) and read them in-game
- [ ] Cursor object + `setCursorHotspot`/`setCursorTransparency`, shown/hidden by `mouseWatch`
- [ ] Verb buttons `WalkTo LookAt TalkTo Use Give PickUp` laid out at y≥150, keys `w l t u g p`
- [ ] `SntcLine` sentence line at (160,147) with `%v %n` formatting
- [ ] Inventory slots `invSlot0..7` + `invUp`/`invDown`, `INVENTORY_COL/LINE` defines
- [ ] `defaultAction(verb,objA,objB)` fallback that says "I can't do that."
- [ ] `askMenu()` helper in `ResRoom` (hover highlight, click select, number keys, Esc cancels)
- [ ] Acceptance: cursor tracks objects, verbs highlight, menu selectable with mouse **and** keyboard

### Phase 3 — Room art, walkboxes, room travel (0/14)

Goal: 4 walkable rooms + 2 cards, Tanja can move and cross all edges.

Files: `tools/mkrooms.py`, `tools/mkbox.py`, `graphics/rooms/*`, `outside.scc`, `hall_left.scc`, `hall_mid.scc`, `hall_right.scc`, `cutscene.scc`, `end.scc`

- [ ] Fix the shared 256-colour palette in `tools/palette.py` and reuse it everywhere
- [ ] Generate `outside.bmp`, `hall_left.bmp`, `hall_mid.bmp`, `hall_right.bmp` (320x144, 8-bit)
- [ ] Generate `cloudcard.bmp` and `endcard.bmp` for the cut/end cards
- [ ] Draw the "App Repository" sign and the "Tanmatsu Dev Room" banner **in** the room images
- [ ] Author `outside.box`, `hall_left.box`, `hall_mid.box`, `hall_right.box` with `boxedit` (or `mkbox.py`)
- [ ] Declare `image`, `boxd`, `trans = 0` in every room; add `zplane` only where depth matters
- [ ] Ego starts in `Outside` at (60,120) via `startRoomWithEgo`/`putActorAt`
- [ ] Door transitions `Outside <-> HallLeft`; hall edges `HallLeft <-> HallMid <-> HallRight`
- [ ] `HallMid` and `HallRight` show placeholder stand-in props for NPCs/TheCloud
- [ ] Walk test: 12 clicks around each room, no illegal positions, no sprite popping through floors
- [ ] `CutScene` card: `fadeOut()`, room change, `printCenter` "Later that day." → "Much, much later...", `fadeIn()`
- [ ] `EndRoom` card: title, "Thanks for playing", `restartGame()` prompt
- [ ] Acceptance: a full loop Outside → HallLeft → HallMid → HallRight → CutScene → EndRoom on foot
- [ ] Progress Log entry with the walkbox authoring method actually used

### Phase 4 — Ego actor Tanja (0/8)

Files: `tools/mkchars.py`, `graphics/tanja/frames/`, `costumes/tanja.scost`, `actors.scc`, `actors.sch`

- [ ] Design sheet for Tanja in `tools/design.md` (blonde ponytail, green jacket, dark trousers) before drawing
- [ ] Frames: `stand_[E,W,N,S].bmp`, `walk_[E,W,N,S]_00..01.bmp`, `talk_[E,W,N,S].bmp`
- [ ] `costumes/tanja.scost` with `palette([224-255])`, `flags = FLIP`, `position = {-w/2, -h}` anchors
- [ ] `actor tanja;` in `common.sch`; `initActor` + `setActorCostume` + `setActorName("Tanja")` + `setActorWalkSpeed(2,1)` in `Actors::setupActors`
- [ ] `VAR_EGO = tanja` so `egoSay/egoPrint` work
- [ ] Talk frames wired with `setActorTalkFrame(start, stop)`
- [ ] `setActorTalkPos` so the talk bubble sits over her head in every room
- [ ] Acceptance: Tanja walks in all 4 rooms, turns to face the target, and her mouth animates while talking

### Phase 5 — Inventory, money, item objects (0/10)

Files: `tools/mksprites.py`, `graphics/inventory_items/`, `inventoryitems.scc`, `inventoryitems.sch`

- [ ] Draw 8 item icons (~40x16 to 40x40 px, matching the `object` `w`/`h`)
- [ ] Declare the 8 objects with `states` and `Icon` verb cases (example pattern from `inventoryitems.scc`)
- [ ] Give/pick-up helpers: `giveItem(item, actor)` and `takeItem(item)` wrappers around `pickupObject`/`enqueueObject`
- [ ] `ResRoom::euros` + `wallet` LookAt line built with `createString`/`%d` formatting
- [ ] Item→item and item→actor verb matrix stubs returning "I can't combine that." for everything unimplemented
- [ ] `laptop` rename path implemented (`setObjectName(laptop, "development environment")`) with `state = 1` open-laptop art
- [ ] `manual`/`tanmatsu` removal on use
- [ ] Inventory scroll works with more than 8 items collected
- [ ] Acceptance: every item can be examined; every unimplemented combination gives a sane message
- [ ] Progress Log entry listing the final item dimensions

### Phase 6 — Outside screen: door + vending machine (0/9)

Files: `outside.scc`, `dialog.scc`

- [ ] `vendingMachine` object with 3 visual states (in stock / sold out / dispensing)
- [ ] Buy flow: `askMenu` for "bottle of beer" / "bottle of AlmZudler" / "never mind", price €1, `coinSnd`
- [ ] Stock counters `stockBeer`/`stockAlm` (1 each), sold-out message and state change
- [ ] No-money path: "I have no money." and no item granted
- [ ] `hallDoor` object: Use/WalkTo transitions both directions with a door sound
- [ ] LookAt lines for machine, door, building, sky (one line each)
- [ ] Ego entrance framing: arriving from `HallLeft` puts Tanja at (70,120) facing left
- [ ] Acceptance: exact purchase sequence (1 beer + 1 AlmZudler, €2 total) reachable and repeat-safe
- [ ] Progress Log entry
### Phase 7 — Hall left: ATM, Renze, App Repository (0/15)

Files: `hall_left.scc`, `dialog.scc`, `graphics/background_items/{atm,vending_machine,table,bookshelf}.bmp`

- [ ] `atm` object + first-use withdrawal (+€132, `usedAtm = 1`) and the exact refusal on later uses
- [ ] `renze` actor + `renzeTable`/`electronics` props with LookAt lines
- [ ] Topic menu from `dialog.scc` listing only unasked Renze topics (12 topics, see §2.9)
- [ ] `renzeFacts` counter incremented once per distinct topic
- [ ] "Shut up and take my money!" appears in the menu only when `renzeFacts >= 3 && usedAtm`
- [ ] Purchase: `euros -= 130`, grant `tanmatsu` + `manual`, purchase jingle, Renze switches to "talked out" answers
- [ ] Refusal before money: "That will cost you 130 euro."
- [ ] Renze walks behind his table when the player approaches (walk boxes + `walkActorTo` + `waitForActor`), then `actorFace(renze, VAR_EGO)`
- [ ] `bookshelf` + `appRepoSign` LookAt lines; Use without the game → "They will not take an empty shelf."
- [ ] Publishing branch implemented as a stub that only accepts `fighterchess` (wired for real in Phase 10)
- [ ] Sanity check: it is impossible to reach €0 without both drinks and the Tanmatsu
- [ ] Regression: Renze topics cannot be repeated to inflate `renzeFacts`
- [ ] Acceptance: scripted test path reaches `tanmatsu` + `manual` + €0 in inventory order
- [ ] Acceptance: `usedAtm` alone never unlocks the money topic
- [ ] Progress Log entry

### Phase 8 — Hall middle: Cavac, CVJS, Annejan (0/14)

Files: `hall_mid.scc`, `costumes/{cavac,cvjs,annejan}.scost`, `graphics/{cavac,cvjs,annejan}/frames/`, `dialog.scc`

- [ ] Draw + costume-compile the three NPCs (`tools/mkchars.py` per actor; Cavac old + grey beard + cap, CVJS young + blonde, Annejan brown hair + hoodie)
- [ ] Place them at x≈45 / 160 / 265 with correct elevation and `setActorWidth`
- [ ] Cavac gating: `Give almzudler cavac` consumes the bottle, plays a swallow animation + sound, sets `gaveCavac = 1`; any `TalkTo` while `!gaveCavac` prints the exact *cough* refusal
- [ ] Cavac topic menu (3 topics), `cavacFacts` counter, no repeats
- [ ] CVJS topic menu (2 topics), `askedCVJS = 1` after both are answered
- [ ] Annejan gating: beer, exact refusal line, exact "much better" acceptance line
- [ ] Annejan topic menu (3 topics), `annejanFacts` counter, `knowsCloud` set by the "quickly" answer
- [ ] Long answers split across `waitForMessage()` boundaries (GraceLoader/SynthEngine3D/Meshcore answers are >60 chars)
- [ ] Give-item rejection paths: `Give beer cavac` → "That's not what he needs."; `Give almzudler annejan` likewise
- [ ] Consumed-drink protection: giving the same bottle twice is impossible (item is removed)
- [ ] Acceptance: softlock check — if the player spends both drinks wrongly, is the game still completable? (No → add a "the vendors are out of stock, you cannot undo that" warning? Decide with the user, see Q3)
- [ ] Acceptance: menu lists only remaining topics; last topic answered closes the menu
- [ ] Acceptance: TheCloud gate reports which condition is missing in a debug build (`dbgPrint`)
- [ ] Progress Log entry

### Phase 9 — Hall right: TheCloud + cutscene + FighterChess (0/10)

Files: `hall_right.scc`, `cutscene.scc`, `graphics/background_items/thecloud.bmp`

- [ ] `theCloud` object: hovering shows "TheCloud" (`setObjectName` + sentence line), floating animation via `animateActor`/object state cycling
- [ ] `Use devenv theCloud` → gate check; missing-info refusal line
- [ ] Bare `laptop` → "I need to prepare my laptop first."
- [ ] Success: `fadeOut()` → `CutScene` room → "Later that day." → delay → "Much, much later..." → delay → `fadeIn()` back into `HallRight`
- [ ] `egoSay("I think i got it!")` then grant `fighterchess`, `hasGame = 1`, chime sound
- [ ] Cutscene is skippable (`VAR_CUTSCENEEXIT_KEY`, `try/override`) and idempotent when skipped
- [ ] TheCloud cannot be used twice (`hasGame` guard → "It is already done.")
- [ ] Acceptance: gate table verified for all 3 missing-info cases
- [ ] Acceptance: skip-cutscene path leaves inventory and flags identical to the unskipped path
- [ ] Progress Log entry

### Phase 10 — Publish + end screen (0/7)

Files: `hall_left.scc`, `end.scc`

- [ ] `Use fighterchess bookshelf` → `egoSay("I published my game")` → `published = 1`
- [ ] End sequence: fade out → `EndRoom` card → "FighterChess" title → thanks + open-source credit line → `restartGame()`
- [ ] Ending reachable only with `hasGame`
- [ ] End card art generated (`tools/mkrooms.py --card end`)
- [ ] Full playthrough from boot to end card, no dead ends
- [ ] Acceptance: `make test` md5 stable across two consecutive builds
- [ ] Progress Log entry

### Phase 11 — Sound, music, polish (0/10)

- [ ] SFX set: coin, vend, bottle, door open/close, ATM, purchase jingle, cloud hum, publish chime (all `tools/mkvoc.py`-generated)
- [ ] Hook every SFX to its event; `startSound` inside the cutscenes must not block text (use `startSound` + no `waitForSound`)
- [ ] Title/hall music via `soun -omid` + `startMusic`; verify it is inside `tentacle.sou`
- [ ] `pauseGame` + quit/restart confirmations already in `common.scc`: verify keys actually work in ScummVM
- [ ] Keyboard play pass: `w/l/t/u/g/p` verbs + number-key topic selection + Esc
- [ ] Talk-speed / text skip (`VAR_TALKSTOP_KEY`) verified
- [ ] Text pass: read every line, fix typos, keep lines ≤60 chars
- [ ] Visual pass: sprite anchoring on walkboxes, no palette clashes, shadows on/off decision (`setActorShadowMode`)
- [ ] Optional: save/load via `saveLoadThing` — only if it works without hacks
- [ ] Progress Log entry

### Phase 12 — Release (0/6)

- [ ] `README.md`: build steps, `make install`, how to start in ScummVM (launcher "Add Game..." pointing at `~/games/discordmeet`, game shows up as "Day of the Tentacle" — rename it to `discordmeet`), explicit note that no DOTT content is shipped
- [ ] `make clean && make install` from a clean tree produces exactly `tentacle.000 tentacle.001 monster.sou README.md` in `~/games/discordmeet`
- [ ] `make test` reference md5s committed (`discordmeet.md5`)
- [ ] Playtest checklist run and results written into the Progress Log
- [ ] Dashboard updated to all DONE, progress counters recorded
- [ ] Commit (only with the user's go-ahead, one plain `git -C /home/cavac/src/discordmeet add -A` then `git -C ... commit -m ...`)

---

## 8. Verification playbook

Commands (all plain, no `cd &&` chains; `make` runs outside the sandbox through the approval rules):

```sh
make -C /home/cavac/src/discordmeet check      # build + link + detection
make -C /home/cavac/src/discordmeet install    # -> ~/games/discordmeet
make -C /home/cavac/src/discordmeet test       # md5 regression
/usr/games/scummvm --detect --path=$HOME/games/discordmeet
/usr/games/scummvm --path=$HOME/games/discordmeet        # GUI: needs approval
/home/cavac/src/scummc/build.rosetta/x86_64-gnu-gcc-15.2.0-debug/scvm \
    -d /home/cavac/src/discordmeet                        # unmasked build + debugger
grep -c '^- \[x\]' /home/cavac/src/discordmeet/implementation.md
```

**Scripted playtest (run after Phases 6, 7, 8, 9, 10 and again at Phase 12)**

1. Start game → Tanja visible outside, inventory holds laptop only, money €0.
2. Walk to the door → enter HallLeft.
3. ATM → Use → €132. ATM → Use again → exact refusal.
4. Renze → TalkTo → ask 3 distinct facts → 4th menu shows "Shut up and take my money!" → Tanmatsu + manual + €0.
5. Outside → machine → buy AlmZudler → buy beer → machine sold out.
6. manual + laptop → laptop becomes "development environment", manual and Tanmatsu gone.
7. Hall middle → TalkTo Cavac → exact *cough* refusal → Give AlmZudler → ask 3 topics.
8. CVJS → ask LoRa and Meshcore.
9. TalkTo Annejan → exact refusal → Give beer → ask 3 topics.
10. Hall right → Use laptop+cloud → exact refusal → Use dev env+cloud → cutscene → "I think i got it!" → FighterChess.
11. Hall left → Use FighterChess+bookshelf → "I published my game" → end card.
12. Restart → flags reset.

Each step must pass with mouse only; then repeat with keyboard only.

---

## 9. Risks and gotchas

| Risk | Mitigation |
|---|---|
| `monster.sou` missing because no sound resource exists | Phase 1 adds a real sound; never ship a zero-sound build |
| ScummVM treats the game as real DOTT and applies game-specific hacks | Keep the unmasked `scummc6.*` build around; if a hack ever bites, patch ScummVM with `~/src/scummc/patches/scummvm-1.7.0.patch` as a reference for a modern equivalent |
| Costume frame count/anchor mistakes make actors float | Copy the anchor convention from `costumes/zob.scost`, verify with `costview` before wiring scripts |
| `askMenu` fights with the `mouseWatch` script (both poll the mouse) | `mouseWatch` already yields while a sentence script runs; make `askMenu` grab the cursor (`grabCursor`) and kill `mouseWatch` for its duration, restore after |
| Text overflow in the talk box | Enforce the 60-char rule at authoring time; split with `waitForMessage()` |
| MAXS limits (local 200 / array 100 / flobj 20 / inventory 20) | Watch the linker output; raise `SLD_FLAGS` explicitly rather than letting defaults bite |
| Palette drift between rooms and costumes | Single `tools/palette.py` source of truth, checked by `tools/checkpalette.py` (Phase 3) |
| `boxedit` is GTK and needs a display (GUI launch) | Generate `.box` with `tools/mkbox.py` in automated runs; keep `boxedit` for manual fixing |
| Softlock: only 2 drinks exist, both required | Verified by design (€132 = 2 drinks + Tanmatsu); Phase 8 acceptance test forces the "wasted drink" case to be reported to the user for a decision (Q3) |
| Music via `soun -omid` is under-documented | Phase 11 smoke test; fallback is a VOC-based ambience loop |

---

## 10. Progress log (append-only)

- **2026-12-09** — Plan written. Toolchain verified end to end: `make` builds the stub
  (`scummc6.000/.001`), `make tentacle` links `tentacle.000/.001`, stock ScummVM 2026.1.0 detects
  the masked build as `scumm:tentacle` but not `scummc6.*`. Discovered that `monster.sou` needs a
  sound resource (Phase 1). Renamed the drink to **AlmZudler** for copyright reasons. Collected
  real Tanmatsu hardware specs from `docs.tanmatsu.cloud/hardware/` for the Renze dialogue
  (ESP32-P4NRW32 dual-core RISC-V up to 400 MHz / 32 MB RAM / 16 MB QSPI flash, 480x800 3.97"
  ST7701S MIPI DSI panel, micro SD on SDIO 2/3, ESP32-C6-WROOM-1-N8 radio, E22-900M22S LoRa,
  69-key keyboard, ES8156 audio, 2500 mAh LiPo, CH32V203 coprocessor, 12×13.5×1.8 cm / 215 g).
  Progress: 5/125 tasks (Phase 0 complete).

---

## 11. Open questions for the user

- **Q1 — Manual + laptop step.** The brief says the manual *and the Tanmatsu* disappear and the
  laptop becomes "Development environment". Following it literally means the device is gone from
  the inventory. Confirm literal, or should the Tanmatsu stay (only the manual disappears)?
- **Q2 — "Developent environment".** Read as "Development environment" (typo in the brief) and
  "rething" as "rethink". Confirm the corrected spellings are wanted.
- **Q3 — Wasted drinks.** The economy has exactly one beer and one AlmZudler and both are needed.
  If the player gives the AlmZudler to Annejan, the game becomes unwinnable. Add a undo
  (vendors restock for €1 later), a hard refusal ("That's not what he needs"), or accept the
  softlock with a restart hint?
- **Q4 — Save/load.** Needed, or is a ~30 minute single-session game fine?
- **Q5 — Language.** English only, or should the dialogue also be shipped in German?
