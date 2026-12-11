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
|---|---|---|---|---:|---:|---|
| 0 | Toolchain sanity | DONE | 5 | 5 | `make -C . all` + `--detect` |
| 1 | Build skeleton + `make install` | DONE except GUI launch | 7 | 9 | `make install` (verified 2026-12-10) |
| 2 | Fonts, cursor, verbs, sentence line | scripted, UI untested | 7 | 8 | `scummvm` + mouse/keyboard pass |
| 3 | Room art + walkboxes + room travel | scripted, walking untested | 12 | 14 | walk Tanja through all 4 rooms |
| 4 | Ego actor (Tanja) | scripted, animation untested | 5 | 8 | walk + talk animations visible |
| 5 | Inventory, money, item objects | scripted, matrix untested | 8 | 10 | item pick/use matrix |
| 6 | Outside screen (door + vending machine) | scripted, vending art deferred | 7 | 9 | buy both drinks |
| 7 | Hall left (ATM, Renze, App Repository) | scripted, purchase untested | 13 | 15 | Tanmatsu + manual in inventory |
| 8 | Hall middle (Cavac, CVJS, Annejan) | scripted, answers untested | 13 | 14 | 3 NPCs answered |
| 9 | Hall right (TheCloud + cutscene) | scripted, cutscene untested | 9 | 10 | FighterChess in inventory |
| 10 | Publish + end screen | scripted, build stable | 6 | 7 | full playthrough |
| 11 | Sound, music, polish, save/load | partial (5 SFX, no music) | 2 | 10 | playtest notes clean |
| 12 | Release to `~/games/discordmeet` | installed + committed + `make playtest` ready | 4 | 6 | `make install` + playtest |

Progress counters (recompute with the command below, paste the output into the Progress Log):

```sh
grep -c '^- \[x\]' /home/cavac/src/discordmeet/implementation.md   # done
grep -c '^- \[ \]' /home/cavac/src/discordmeet/implementation.md   # open
```

Last recorded (2026-12-10, after the first visual playtest + fixes): **98 done / 27 open**.

**Runtime verification is blocked on a graphical login.**  `make playtest` needs an X display; a
pure SSH session has no X authorization, so ScummVM cannot open a window.  Playtest tasks can only
be ticked from a local session on the machine.
`- [x]` with an italic *note* means "done, but verified by compile/link/inspection (static), not by
playing the game". Items marked **GUI** below need a ScummVM window and cannot be ticked headless.

**How to resume this project in a new session**

1. Read this file, especially the Dashboard and the last 3 Progress Log entries.
2. `make -C /home/cavac/src/discordmeet` (must succeed) and
   `/usr/games/scummvm --detect --path=/home/cavac/src/discordmeet`.
3. Pick the lowest-numbered phase that is not DONE and finish its next unchecked task.

---

## 1. Verified environment facts (2026-12-09, re-verified 2026-12-10 on rosetta)

| Fact | Evidence |
|---|---|
| ScummC checkout + build exist | `~/src/scummc`, build dir `~/src/scummc/build.rosetta/x86_64-gnu-gcc-15.2.0-debug/` (`scc`, `sld`, `cost`, `char`, `soun`, `boxedit`, `costview`, `scvm`, `midi`, `imgsplit`, `imgremap`, `palcat`, `raw2voc`, `zpnn2bmp`) |
| `SCUMMC` env var | exported in `~/.bashrc_cavac` as `export SCUMMC=$HOME/src/scummc`; the repo Makefile also defaults to it |
| Repo started as a stub, now the full game | `lobby.scc` is gone; 11 units: `common verbs dialog inventoryitems actors outside hall_left hall_mid hall_right cutscene end` (.scc) plus 5 costumes, 3 charsets, 5 room backdrops, 4 walkboxes, 5 `.voc` sounds |
| `make` works out of the box, also after `make clean` | 11 `.roobj`, 3 `.char`, 5 `.cost`, 5 `.soun`, `scummc6.000/.001/.sou`, `discordmeet.dep`; no warnings |
| `make tentacle` works for `tentacle.000`/`tentacle.001` | `sld -o tentacle -key 0x69` |
| **Stock ScummVM 2026.1.0 cannot detect `scummc6.*`** | `scummvm --list-games --engine=scumm` has no `scummc6` entry; `--detect` on `scummc6.000` finds nothing |
| **DOTT-masked output IS detected** | after `make tentacle`, `scummvm --detect --path=...` reports `scumm:tentacle  Day of the Tentacle` (3 variants) |
| **`sld` writes `<out>.sou` only when the game declares a `voice`** | `scc_ld.c:1459` gates the sound block on `scc_voice`; plain `sound X = "x.soun";` resources are embedded in `<out>.001` and produce **no** `.sou`. `ResRoom` therefore declares `voice doorVoice = { "sounds/door.voc" };` → `tentacle.sou`/`monster.sou` (7766 B) exist |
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
`backgroundVerb`, `invSlot0..invSlot5`, `invUp`, `invDown` (shipped: 6 slots, see §3.1).
Verb layout: one sentence line at the top of the verb strip + 6 round buttons below it, like the
`openquest` example. Classes: `Openable`, `Pickable`, `Person`.

### 2.6 Inventory (6 visible slots, 2 rows, arrows page through the rest)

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
| `int cvjsFacts` | each CVJS answer (2 topics) | TheCloud gate, `>= 2` — replaces the planned `askedCVJS` bit |
| ~~`bit knowsCloud`~~ | *not shipped* | dropped: the gate needs the three answers, not a hint bit |
| `bit builtEnv` | manual + laptop | laptop → "development environment" |
| `bit hasGame` | TheCloud finished | App Repository |
| `bit published` | game used on bookshelf | end screen |
| `int stockBeer`, `int stockAlm` | vending machine stock (start 1/1) | sold-out state |

**TheCloud gate** as shipped (`ResRoom::infoComplete()`) = `cavacFacts>=3 && cvjsFacts>=2 &&
annejanFacts>=3`, checked in `HallRight::useCloud()` after `builtEnv` and `hasGame`.
(`usedAtm`/`renzeFacts>=3`/`offeredMoney` are enforced earlier, at the Renze purchase: without them
there is no Tanmatsu, so there is no `builtEnv`.) Cavac has 3 topics, Annejan has 3, CVJS has 2.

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
  labels. Generate from a vector font with `char -font ... -obmp` then `char -ochar`.
- **Question menu:** ScummC has no built-in conversation menu. Implement one helper in `ResRoom`:
  `script askMenu(int npc, char* title, char** topics, int count)` that draws numbered lines with
  the small charset and `printAt`, polls `VAR_VIRT_MOUSE_X`/`VAR_VIRT_MOUSE_Y` for hover and
  `VAR_LEFTBTN_HOLD` for click, and accepts number keys via `VAR_KEYPRESS`. Returns the chosen
  index or −1 for "never mind". Only unasked topics are passed in.
- **Cutscenes:** wrap with `try { ... } override { if(VAR_OVERRIDE) { ... } }` like the example,
  so Esc skips them; `VAR_CUTSCENEEXIT_KEY` is already wired in `common.scc`.
- **Save/load:** out of scope for v1 (ScummC save/load is flaky); a 30-second playthrough does not
  need it. Deferred to Phase 11 as optional.

### 3.1 Deviations actually shipped (2026-12-10)

Found while implementing; the plan above stays as the design record, this is what the build really
looks like. Do not re-derive these from the ScummC sources — they are written down in
`docs/scummc-gotchas.md`.

- **No `askMenu()`.** Conversation menus are pseudo-verbs in `dialog.scc`
  (`dialogClear/dialogAdd/dialogRemove/dialogStart/showDialog/dialogHide/dialogEnd`,
  `dialogVerb0`, `DIALOG_X/DIALOG_Y/DIALOG_LH`, `dialogColor/dialogHiColor`, `selectedSentence`).
  A topic list is built with `sentence[0] = "..."; Dialog::dialogAdd(sentence); sentence = 0;`
  (a null pointer means "grey this entry out") and consumed with
  `do breakScript() while(selectedSentence < 0)`. Paging uses `^`/`v` verb buttons; there is no
  number-key selection and no Esc cancel — every menu ends with an explicit "That's all. Thanks."
- **3 charsets, not 4**: `vera` (body + spoken text, rendered from the outlined SCUMM font in
  `fonts/src/`), `vera-gui` pinned `@ 1` (ScummVM GUI), `verbs` (labels); the question menu reuses
  `ResRoom::verbChset`.
- **6 inventory slots** (`invSlot0..5`, `INVENTORY_COL 3`, `INVENTORY_LINE 2`, `INV_X0 196`,
  `INV_Y0 162`, `INV_DX 40`, `INV_DY 18`, `invUp` at 185/161, `invDown` at 185/187) paged by
  `ResRoom::invOffset` — not 8 slots.
- **Cursor**: `cursorOn()/cursorOff()` + a `cursorOn` bit. `setCursorHotspot` and
  `setCursorTransparency` do not exist in ScummC v6.
- **Talk frames live in the `.scost`** (`limb talk_body`, `talking_<dir>NN` picture globs, plus
  `setActorTalkColor`). `setActorTalkFrame`/`setActorTalkPos` do not exist in v6; bubble placement
  comes from `printBegin()/printOverhead()/printEnd()` per talking actor.
- **No `createString`** for money: `ResRoom::showEuros()` is
  `tmp = euros; egoSay("I have %i{tmp} euro in my wallet.")`.
- **`vendObj` has one visual state**; the three-state vending machine (in stock / dispensing / sold
  out) is deliberately deferred (see Phase 6). Stock is tracked by `ResRoom::stockBeer`/`stockAlm`
  and reported in the LookAt text and the buy menu.
- Doors travel on **`Use`** only; `WalkTo` on a door hotspot just walks Tanja to it.
- **Asset directories**: `graphics/chars/<name>/frames/`, `graphics/items/`, `graphics/rooms/`,
  `graphics/verbs/` — not `graphics/inventory_items|background_items|cursor|tanja/frames`. Card
  images are `card_later.bmp` and `card_end.bmp` — not `cloudcard`/`endcard`.
- **Walkboxes are generated** by `tools/mkbox.py` (written from the hotspot table in
  `tools/layout.py`); `boxedit` was never needed. The `*.png` previews it writes are gitignored.
- No `tools/design.md`: the cast design bible is §2.2 of this file.
- Sound resources live in their room: `beepSnd` (Outside), `coinSnd` (HallLeft), `drinkSnd`
  (HallMiddle), `successSnd` (HallRight), `doorSnd` + `doorVoice` (ResRoom). `sounds/door.voc` is
  used twice, as the voice and as the door SFX.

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
  fonts/                    # vera.bmp vera-gui.bmp verbs.bmp  (charset grids, generated)
  fonts/src/                # lucasarts-scumm-outline.otf + license.txt + readme.txt + the .zip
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
  tools/menucheck.py         # menu index audit (make check-menus)
  builds/                    # (optional) out-of-tree build dirs, gitignored
```

`.gitignore` additions: `*.roobj *.char *.cost *.soun *.dep scummc6.* tentacle.* monster.sou
discordmeet.md5 tools/out/` (already partly present).

## 5. Asset generation pipeline

Everything is generated in-repo with scripts so the game is reproducible and 100% original.

- **Fonts** — `tools/mkfonts.sh`:
  `char -font <font> -ch <N> -hdpi 96 -vdpi 96 -vspace 2 -bmp-width 800 -bmp-space 8 -obmp fonts/<name>.bmp`
  and then the example.mak rule `char -ochar vera.char -ibmp fonts/vera.bmp`.  `-ch` is the only
  real knob: it fixes the glyph cell height, which is the line height of the charset.  Shipped
  values (measured cell heights in parentheses): `vera` = lucasarts-scumm-outline.otf `-ch 768`
  (13 px), `verbs` = DejaVuSans-Bold `-ch 384` (11 px), `vera-gui` = DejaVuSans `-ch 384` (12 px).
  `mkfonts.sh` then post-processes `fonts/vera.bmp` with `tools/mkoutline.py`, which re-indexes the
  grid into a two-tone charset (1 = stroke body, 2 = contour, 3 = cell frame).  `--no-two-tone`
  keeps the plain outline grid; `--variant solid` fills counters as well.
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
check-menus:
	$(PYTHON) tools/menucheck.py -v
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

### Phase 1 — Build skeleton + `make install` (7/9)

Goal: the repo builds a *playable stub* end to end and installs it, so every later phase has a
fast loop.

Files: `Makefile`, `README.md`, `sounds/coin.voc`, `tools/mkvoc.py`, `common.sch`, `common.scc`

- [x] Replace `lobby.scc` with `outside.scc` (placeholder art allowed) and drop the `Lobby` room from `common.sch` *static: `outside.scc/.sch` exist, `lobby.*` is gone*
- [x] Add `sounds/` + `tools/mkvoc.py` and generate `coin.voc`; declare `sound coinSnd = "coin.soun";` in `ResRoom` so `tentacle.sou`/`monster.sou` are produced *static, corrected rule: `sld` needs a `voice` (see §1) — `ResRoom::doorVoice` supplies it, `tentacle.sou`/`monster.sou` = 7766 B*
- [x] Add `install`, `uninstall`, `run`, `detect`, `assets`, `check` targets exactly as in §6 *all present and used*
- [x] `make -C /home/cavac/src/discordmeet install` creates `~/games/discordmeet` with `tentacle.000 tentacle.001 monster.sou` *runtime 2026-12-10: 702 B / 149891 B / 7766 B + README.md*
- [x] `scummvm --detect --path=$HOME/games/discordmeet` lists `scumm:tentacle` *runtime 2026-12-10, on the installed directory*
- [ ] `scummvm --path=$HOME/games/discordmeet` starts and shows the placeholder room (GUI launch: ask for approval)
- [x] `make -C ... test-ref` then `make test` records md5s of the three shipped files in `discordmeet.md5` *runtime: `make test-ref`+`make test` and `make install-ref`+`make install-test` both pass*
- [x] `.gitignore` extended per §4 *note: `discordmeet.md5` stays tracked on purpose*
- [ ] Progress Log entry: stub runs, all three output files present

**Acceptance:** a clean `make clean && make install` works from scratch and ScummVM auto-detects
the installed game.

### Phase 2 — Fonts, cursor, verbs, sentence line (6/8)

Goal: the whole UI shell exists and reacts, with no gameplay yet.

Files: `fonts/*.bmp`, `tools/mkfonts.sh`, `verbs.scc`, `verbs.sch`, `graphics/cursor/cursor.bmp`, `common.scc`

- [x] Generate 4 charsets (body, GUI, dialog-small, verb labels) and read them in-game *3 charsets shipped: `vera`, `vera-gui @ 1`, `verbs`; the menu reuses `verbChset` (§3.1)*
- [x] Cursor object + `setCursorHotspot`/`setCursorTransparency`, shown/hidden by `mouseWatch` *static: `cursorOn()/cursorOff()`, the hotspot APIs do not exist in v6*
- [x] Verb buttons `WalkTo LookAt TalkTo Use Give PickUp` laid out at y≥150, keys `w l t u g p` *static: rows at y 161/174, `setVerbKey('w l t u g p')` in `verbs.scc`*
- [x] `SntcLine` sentence line at (160,147) with `%v %n` formatting *static: `SENTENCE_X 160`/`SENTENCE_Y 147`, `%v %n %s` format*
- [x] Inventory slots `invSlot0..7` + `invUp`/`invDown`, `INVENTORY_COL/LINE` defines *static: 6 slots + `invOffset` paging (§3.1)*
- [x] `defaultAction(verb,objA,objB)` fallback that says "I can't do that." *static: per-verb fallback lines in `ResRoom::defaultAction`*
- [x] `askMenu()` helper in `ResRoom` (hover highlight, click select, number keys, Esc cancels) *superseded by the own menu in `dialog.scc`: `dialogEntry()` maps a clicked slot to a list index, `dialogKey()` handles `1..4`, `-`/`=` paging and Esc (= pick the last entry, every menu's `default:` says goodbye); no hover highlight in v6*
- [ ] Acceptance: cursor tracks objects, verbs highlight, menu selectable with mouse **and** keyboard

### Phase 3 — Room art + walkboxes + room travel (11/14)

Goal: 4 walkable rooms + 2 cards, Tanja can move and cross all edges.

Files: `tools/mkrooms.py`, `tools/mkbox.py`, `graphics/rooms/*`, `outside.scc`, `hall_left.scc`, `hall_mid.scc`, `hall_right.scc`, `cutscene.scc`, `end.scc`

- [x] Fix the shared 256-colour palette in `tools/palette.py` and reuse it everywhere *single palette module used by every generator*
- [x] Generate `outside.bmp`, `hall_left.bmp`, `hall_mid.bmp`, `hall_right.bmp` (320x144, 8-bit) *all four 320x144 8-bit via `tools/mkrooms.py`*
- [x] Generate `cloudcard.bmp` and `endcard.bmp` for the cut/end cards *shipped as `card_later.bmp` and `card_end.bmp`*
- [x] Draw the "App Repository" sign and the "Tanmatsu Dev Room" banner **in** the room images *static: `tools/mkrooms.py` draws "App Repository", "TANMATSU", "connection point", "EXIT", "HALL"*
- [x] Author `outside.box`, `hall_left.box`, `hall_mid.box`, `hall_right.box` with `boxedit` (or `mkbox.py`) *generated by `tools/mkbox.py` from the layout table, `boxedit` unused*
- [x] Declare `image`, `boxd`, `trans = 0` in every room; add `zplane` only where depth matters *`image`+`boxd` in all 4 playable rooms; `trans`/`zplane` left at the v6 defaults*
- [x] Ego starts in `Outside` at (60,120) via `startRoomWithEgo`/`putActorAt` *static: `outside.scc entry()` calls `putActorAt(VAR_EGO,OUTSIDE_EGO_X,OUTSIDE_EGO_Y,Outside)` (96,126) on first boot — `Actors::setupActors()` only places the NPCs, so Tanja was invisible at startup*
- [x] Door transitions `Outside <-> HallLeft`; hall edges `HallLeft <-> HallMid <-> HallRight` *plus `HallLeft <-> HallMiddle <-> HallRight`, all via `travelSetup()` + `screenEffect(0x0083)`*
- [x] `HallMid` and `HallRight` show placeholder stand-in props for NPCs/TheCloud *superseded: real hotspots (`renzeObj cavacObj cvjsObj annejanObj cloudObj`) with names and verbs*
- [ ] Walk test: 12 clicks around each room, no illegal positions, no sprite popping through floors
- [x] `CutScene` card: `fadeOut()`, room change, `printCenter` "Later that day." → "Much, much later...", `fadeIn()` *static: `cutscene.scc` prints "Later that day." / "Much, much later..." on `card_later.bmp`*
- [x] `EndRoom` card: title, "Thanks for playing", `restartGame()` prompt *static: `end.scc` prints the FighterChess credits, then `restartGame()`*
- [ ] Acceptance: a full loop Outside → HallLeft → HallMid → HallRight → CutScene → EndRoom on foot
- [x] Progress Log entry with the walkbox authoring method actually used *see the 2026-12-10 log line: `tools/mkbox.py`, no `boxedit`*

### Phase 4 — Ego actor Tanja (5/8)

Files: `tools/mkchars.py`, `graphics/tanja/frames/`, `costumes/tanja.scost`, `actors.scc`, `actors.sch`

- [ ] Design sheet for Tanja in `tools/design.md` (blonde ponytail, green jacket, dark trousers) before drawing
- [x] Frames: `stand_[E,W,N,S].bmp`, `walk_[E,W,N,S]_00..01.bmp`, `talk_[E,W,N,S].bmp` *static: `graphics/chars/tanja/frames/` = 4 stand + 4x4 walk + 4x3 talk frames*
- [x] `costumes/tanja.scost` with `palette([224-255])`, `flags = FLIP`, `position = {-w/2, -h}` anchors *static: 5 `.scost` files compile into 5 `.cost` without warnings*
- [x] `actor tanja;` in `common.sch`; `initActor` + `setActorCostume` + `setActorName("Tanja")` + `setActorWalkSpeed(2,1)` in `Actors::setupActors` *static: `Actors::setupActors()` sets costume, name, talk colour, walk speed (2,1), width*
- [x] `VAR_EGO = tanja` so `egoSay/egoPrint` work *static: `actors.scc:86`*
- [x] Talk frames wired with `setActorTalkFrame(start, stop)` *static: via the `.scost` (`limb talk_body` + `talking_*` globs), `setActorTalkFrame` does not exist in v6*
- [ ] `setActorTalkPos` so the talk bubble sits over her head in every room
- [ ] Acceptance: Tanja walks in all 4 rooms, turns to face the target, and her mouth animates while talking

### Phase 5 — Inventory, money, item objects (7/10)

Files: `tools/mksprites.py`, `graphics/inventory_items/`, `inventoryitems.scc`, `inventoryitems.sch`

- [x] Draw 8 item icons (~40x16 to 40x40 px, matching the `object` `w`/`h`) *7 icons in `graphics/items/` (laptop, laptop_dev, manual, tanmatsu, beer, almzudler, wallet, fighterchess art = 8 bitmaps, 7 objects)*
- [x] Declare the 8 objects with `states` and `Icon` verb cases (example pattern from `inventoryitems.scc`) *all 8 declared, every state image is exactly 32x16 so the declared `w`/`h` matches the bitmap (ScummC rejects a size mismatch per state)*
- [ ] Give/pick-up helpers: `giveItem(item, actor)` and `takeItem(item)` wrappers around `pickupObject`/`enqueueObject` *(not needed as planned: the scripts call `pickupObject()` in the granting room and `setObjectOwner(item,0)` in the consuming room; a wrapper would hide the "killing the caller script" trap)*
- [x] `ResRoom::euros` + `wallet` LookAt line built with `createString`/`%d` formatting *static: `ResRoom::showEuros()` uses `%i{tmp}`, `createString` is not in v6*
- [x] Item→item and item→actor verb matrix stubs returning "I can't combine that." for everything unimplemented *static: `ResRoom::defaultAction` answers every unimplemented combination*
- [x] `laptop` rename path implemented (`setObjectName(laptop, "development environment")`) with `state = 1` open-laptop art *static: `setObjectName(laptop,"development environment")` + `state = 1` open art*
- [x] `manual`/`tanmatsu` removal on use *static: `setObjectOwner(x,0)` as the last statement (the caller would be killed otherwise)*
- [x] Inventory scroll works with more than 8 items collected *static: `invOffset` paging clamped to `invOffsetMax`; 6 slots*
- [ ] Acceptance: every item can be examined; every unimplemented combination gives a sane message
- [x] Progress Log entry listing the final item dimensions *see 2026-12-10 log: laptop 32x16, manual 24x16, tanmatsu 32x16, drinks 16x16, wallet 24x16, fighterchess 32x16*

### Phase 6 — Outside screen: door + vending machine (7/9)

Files: `outside.scc`, `dialog.scc`

- [ ] `vendingMachine` object with 3 visual states (in stock / sold out / dispensing)
- [x] Buy flow: `askMenu` for "bottle of beer" / "bottle of AlmZudler" / "never mind", price €1, `coinSnd` *static: menu (beer / AlmZudler / never mind), €1, `beepSnd` on the machine, `coinSnd` on the purchase*
- [x] Stock counters `stockBeer`/`stockAlm` (1 each), sold-out message and state change *state change deferred with the 3-state machine (see next item)*
- [x] No-money path: "I have no money." and no item granted *static: "One euro per bottle, and I have none." + "I need money first." style guards, nothing granted*
- [x] `hallDoor` object: Use/WalkTo transitions both directions with a door sound *static 2026-12-10: `Use` travels both ways with `startSound(ResRoom::doorSnd)`; `WalkTo` only walks to the hotspot*
- [x] LookAt lines for machine, door, building, sky (one line each) *static: one line each in `outside.scc`*
- [x] Ego entrance framing: arriving from `HallLeft` puts Tanja at (70,120) facing left *static: `travelSetup(HALLLEFT_...)` puts arriving Tanja at the door side and walks her in*
- [ ] Acceptance: exact purchase sequence (1 beer + 1 AlmZudler, €2 total) reachable and repeat-safe
- [x] Progress Log entry *logged in §10 (2026-12-10 entry)*
### Phase 7 — Hall left: ATM, Renze, App Repository (13/15)

Files: `hall_left.scc`, `dialog.scc`, `graphics/background_items/{atm,vending_machine,table,bookshelf}.bmp`

- [x] `atm` object + first-use withdrawal (+€132, `usedAtm = 1`) and the exact refusal on later uses *static: +132, `usedAtm = 1`, wallet picked up, exact refusal line on later uses*
- [x] `renze` actor + `renzeTable`/`electronics` props with LookAt lines *static: `tableObj`, `renzeObj`, `atmObj`, `appRepoObj` hotspots with LookAt lines*
- [x] Topic menu from `dialog.scc` listing only unasked Renze topics (12 topics, see §2.9) *static: `R_TOPICS 14` = 12 questions + money + goodbye, asked topics grey out*
- [x] `renzeFacts` counter incremented once per distinct topic *static*
- [x] "Shut up and take my money!" appears in the menu only when `renzeFacts >= 3 && usedAtm` *static: hidden unless `renzeFacts >= 3 && usedAtm`*
- [x] Purchase: `euros -= 130`, grant `tanmatsu` + `manual`, purchase jingle, Renze switches to "talked out" answers *static: `spendEuros(130)`, two `pickupObject`s, `coinSnd`, Renze switches to talked-out answers*
- [x] Refusal before money: "That will cost you 130 euro." *static: "That will cost you 130 euro."*
- [ ] Renze walks behind his table when the player approaches (walk boxes + `walkActorTo` + `waitForActor`), then `actorFace(renze, VAR_EGO)`
- [x] `bookshelf` + `appRepoSign` LookAt lines; Use without the game → "They will not take an empty shelf." *static: "The App Repository." + Use without the game refuses*
- [x] Publishing branch implemented as a stub that only accepts `fighterchess` (wired for real in Phase 10) *superseded: fully implemented (Phase 10), not a stub*
- [x] Sanity check: it is impossible to reach €0 without both drinks and the Tanmatsu *static: 132 − 1 − 1 − 130 = 0 and only those three spends exist*
- [x] Regression: Renze topics cannot be repeated to inflate `renzeFacts` *static: answered topics are removed from the menu*
- [ ] Acceptance: scripted test path reaches `tanmatsu` + `manual` + €0 in inventory order
- [x] Acceptance: `usedAtm` alone never unlocks the money topic *static: `hall_left.scc:329` also requires `renzeFacts >= 3`*
- [x] Progress Log entry *logged in §10 (2026-12-10 entry)*

### Phase 8 — Hall middle: Cavac, CVJS, Annejan (13/14)

Files: `hall_mid.scc`, `costumes/{cavac,cvjs,annejan}.scost`, `graphics/{cavac,cvjs,annejan}/frames/`, `dialog.scc`

- [x] Draw + costume-compile the three NPCs (`tools/mkchars.py` per actor; Cavac old + grey beard + cap, CVJS young + blonde, Annejan brown hair + hoodie) *static: `cavac.cost cvjs.cost annejan.cost` from `tools/mkchars.py` + `tools/mkcost.py`*
- [x] Place them at x≈45 / 160 / 265 with correct elevation and `setActorWidth` *static: `CAVAC_AT_X 44`, `CVJS_AT_X 162`, `ANNEJAN_AT_X 266`, widths 24/22/24*
- [ ] Cavac gating: `Give almzudler cavac` consumes the bottle, plays a swallow animation + sound, sets `gaveCavac = 1`; any `TalkTo` while `!gaveCavac` prints the exact *cough* refusal
- [x] Cavac topic menu (3 topics), `cavacFacts` counter, no repeats *static: `C_TOPICS 3` + goodbye entry*
- [x] CVJS topic menu (2 topics), `askedCVJS = 1` after both are answered *static: `V_TOPICS 2`; counted with `cvjsFacts` instead of the planned `askedCVJS` bit*
- [x] Annejan gating: beer, exact refusal line, exact "much better" acceptance line *static: exact texts shipped in `hall_mid.scc`*
- [x] Annejan topic menu (3 topics), `annejanFacts` counter, `knowsCloud` set by the "quickly" answer *static: `A_TOPICS 3`; the gate uses `annejanFacts`, the `knowsCloud` bit was dropped as unnecessary*
- [x] Long answers split across `waitForMessage()` boundaries (GraceLoader/SynthEngine3D/Meshcore answers are >60 chars) *static: every answer is 2-3 `actorSay` lines of ≤ 60 chars*
- [x] Give-item rejection paths: `Give beer cavac` → "That's not what he needs."; `Give almzudler annejan` likewise *static: "Cavac only drinks something without alcohol." / "Annejan wants something with alcohol in it." / "They don't want my …"*
- [x] Consumed-drink protection: giving the same bottle twice is impossible (item is removed) *static: `setObjectOwner(item,0)` is the last statement of `acceptBeer`/`acceptAlmZudler`*
- [x] Acceptance: softlock check — if the player spends both drinks wrongly, is the game still completable? (No → add a "the vendors are out of stock, you cannot undo that" warning? Decide with the user, see Q3) *resolved statically: a wrong recipient is refused, so the two drinks can never be wasted; re-check in the playtest*
- [x] Acceptance: menu lists only remaining topics; last topic answered closes the menu *static: greyed-out entries are skipped by `showDialog()`; the goodbye entry closes the loop*
- [x] Acceptance: TheCloud gate reports which condition is missing in a debug build (`dbgPrint`) *static (no `dbgPrint` needed): `useCloud()` names the person whose answers are missing*
- [x] Progress Log entry *logged in §10 (2026-12-10 entry)*

### Phase 9 — Hall right: TheCloud + cutscene + FighterChess (9/10)

Files: `hall_right.scc`, `cutscene.scc`, `graphics/background_items/thecloud.bmp`

- [ ] `theCloud` object: hovering shows "TheCloud" (`setObjectName` + sentence line), floating animation via `animateActor`/object state cycling
- [x] `Use devenv theCloud` → gate check; missing-info refusal line *static: `ResRoom::infoComplete()` = cavac≥3 && cvjs≥2 && annejan≥3*
- [x] Bare `laptop` → "I need to prepare my laptop first." *static: `unless(ResRoom::builtEnv)` in `useCloud()`*
- [x] Success: `fadeOut()` → `CutScene` room → "Later that day." → delay → "Much, much later..." → delay → `fadeIn()` back into `HallRight` *static: `screenEffect(0x0083)` + `startRoom(CutScene)`, `justBuilt` flag carries the state back*
- [x] `egoSay("I think i got it!")` then grant `fighterchess`, `hasGame = 1`, chime sound *static: in `HallRight::entry()` with `startSound(successSnd)`, no `waitForSound`*
- [x] Cutscene is skippable (`VAR_CUTSCENEEXIT_KEY`, `try/override`) and idempotent when skipped *static: `cutscene(2)` + `try/override` + `VAR_CUTSCENEEXIT_KEY = 27` (Esc)*
- [x] TheCloud cannot be used twice (`hasGame` guard → "It is already done.") *static: `if(ResRoom::hasGame)` → "FighterChess is already in my bag."*
- [x] Acceptance: gate table verified for all 3 missing-info cases *static: three separate `if` branches in `useCloud()`*
- [x] Acceptance: skip-cutscene path leaves inventory and flags identical to the unskipped path *static: the grant happens in `HallRight::entry()` regardless of how the card ended*
- [x] Progress Log entry *logged in §10 (2026-12-10 entry)*

### Phase 10 — Publish + end screen (6/7)

Files: `hall_left.scc`, `end.scc`

- [x] `Use fighterchess bookshelf` → `egoSay("I published my game")` → `published = 1` *static: `published = 1` + "I published my game"*
- [x] End sequence: fade out → `EndRoom` card → "FighterChess" title → thanks + open-source credit line → `restartGame()` *static: title, thanks, open-source credit, `restartGame()`*
- [x] Ending reachable only with `hasGame` *static: `unless(ResRoom::hasGame)` in `publishGame()`*
- [x] End card art generated (`tools/mkrooms.py --card end`) *`card_end.bmp` from `tools/mkrooms.py --card`*
- [ ] Full playthrough from boot to end card, no dead ends
- [x] Acceptance: `make test` md5 stable across two consecutive builds *runtime 2026-12-10: `make clean` + full rebuild → `make test` and `make install-test` both pass*
- [x] Progress Log entry *logged in §10 (2026-12-10 entry)*

### Phase 11 — Sound, music, polish (2/10)

- [ ] SFX set: coin, vend, bottle, door open/close, ATM, purchase jingle, cloud hum, publish chime (all `tools/mkvoc.py`-generated)
- [x] Hook every SFX to its event; `startSound` inside the cutscenes must not block text (use `startSound` + no `waitForSound`) *all five shipped SFX are hooked (beep/coin/drink/success/door); `startSound` is never paired with `waitForMessage`/`waitForSound` inside a cutscene*
- [ ] Title/hall music via `soun -omid` + `startMusic`; verify it is inside `tentacle.sou`
- [ ] `pauseGame` + quit/restart confirmations already in `common.scc`: verify keys actually work in ScummVM
- [ ] Keyboard play pass: `w/l/t/u/g/p` verbs + number-key topic selection + Esc
- [ ] Talk-speed / text skip (`VAR_TALKSTOP_KEY`) verified
- [ ] Text pass: read every line, fix typos, keep lines ≤60 chars
- [ ] Visual pass: sprite anchoring on walkboxes, no palette clashes, shadows on/off decision (`setActorShadowMode`)
- [ ] Optional: save/load via `saveLoadThing` — only if it works without hacks
- [x] Progress Log entry *logged in §10 (2026-12-10 entry)*

### Phase 12 — Release to `~/games/discordmeet` (4/6)

- [x] `README.md`: build steps, `make install`, how to start in ScummVM (launcher "Add Game..." pointing at `~/games/discordmeet`, game shows up as "Day of the Tentacle" — rename it to `discordmeet`), explicit note that no DOTT content is shipped *README rewritten 2026-12-10, also explains `monster.sou`*
- [x] `make clean && make install` from a clean tree produces exactly `tentacle.000 tentacle.001 monster.sou README.md` in `~/games/discordmeet` *runtime 2026-12-10: `make clean && make tentacle && make install`*
- [x] `make test` reference md5s committed (`discordmeet.md5`) *plus `discordmeet-install.md5`, both refreshed 2026-12-10*
- [ ] Playtest checklist run and results written into the Progress Log
- [ ] Dashboard updated to all DONE, progress counters recorded
- [x] Commit (only with the user's go-ahead, one plain `git -C /home/cavac/src/discordmeet add -A` then `git -C ... commit -m ...`) *user asked for commit + push; remote `git@github.com:nullislandspace/scummc-discordmeet.git`*

---

## 8. Verification playbook

Commands (all plain, no `cd &&` chains; `make` runs outside the sandbox through the approval rules):

```sh
make -C /home/cavac/src/discordmeet check      # build + link + detection
make -C /home/cavac/src/discordmeet check-menus # every menu entry vs. its switch() case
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
| `monster.sou` missing / stale | Solved 2026-12-10: only a `voice` resource makes `sld` write `<out>.sou`. `ResRoom::doorVoice` is that voice; never ship a build without one, and never trust a leftover `monster.sou` |
| ScummVM treats the game as real DOTT and applies game-specific hacks | Keep the unmasked `scummc6.*` build around; if a hack ever bites, patch ScummVM with `~/src/scummc/patches/scummvm-1.7.0.patch` as a reference for a modern equivalent |
| Costume frame count/anchor mistakes make actors float | Copy the anchor convention from `costumes/zob.scost`, verify with `costview` before wiring scripts |
| Conversation menus fight with `mouseWatch` (both poll the mouse) | Solved by design: no `askMenu`. Menus are pseudo-verbs (`Dialog::dialogVerb0..`, `MAX_DIALOG_LINES`) handled by the normal `inputHandler` path, with `Verbs::showVerbs(0/1)` swapping the panel. No second mouse poller exists |
| Text overflow in the talk box | Enforce the 60-char rule at authoring time; split with `waitForMessage()` |
| MAXS limits (local 200 / array 100 / flobj 20 / inventory 20) | Watch the linker output; raise `SLD_FLAGS` explicitly rather than letting defaults bite |
| Palette drift between rooms and costumes | Single `tools/palette.py` source of truth, checked by `tools/checkpalette.py` (Phase 3) |
| `boxedit` is GTK and needs a display (GUI launch) | Generate `.box` with `tools/mkbox.py` in automated runs; keep `boxedit` for manual fixing |
| Softlock: only 2 drinks exist, both required | Implemented 2026-12-10: a wasted drink is impossible — `beer`/`almzudler` refuse every wrong recipient ("Cavac only drinks something without alcohol.") and the item stays in the inventory. Confirm in the playtest; Q3 stays open only as a polish question |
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

- **2026-12-10** — **The whole game is scripted, it builds from scratch and it installs.**
  `make` compiles all 11 units (`common verbs dialog inventoryitems actors outside hall_left
  hall_mid hall_right cutscene end`), 3 charsets, 5 costumes, 5 `.soun`; `sld` links both the
  unmasked `scummc6.000/.001/.sou` and the DOTT-masked `tentacle.*`. `make clean && make tentacle`
  was re-verified from a clean tree and both md5 suites (`make test`, `make install-test`) pass, so
  the build is byte-reproducible. `make install` now really writes `~/games/discordmeet`
  (`tentacle.000` 702 B, `tentacle.001` 149891 B, `monster.sou` 7766 B, `README.md`) and
  `scummvm --detect --path=$HOME/games/discordmeet` reports `scumm:tentacle` ×3.
  Sound packaging root-caused: `sld` writes `<out>.sou` only if the game declares a **`voice`**
  (`scc_ld.c:1459 if(scc_voice)`); plain `sound X = "x.soun";` resources are embedded in
  `<out>.001` and produce no `.sou`. `ResRoom` therefore declares
  `voice doorVoice = { "sounds/door.voc" };`, which fixed the `cp tentacle.sou monster.sou` step
  and replaced the stale 3575-byte `monster.sou` from 2026-12-09. Door SFX
  (`ResRoom::doorSnd`, cross-room reference) hooked on both door transitions.
  Docs: `docs/scummc-gotchas.md` (hand-written syntax + packaging lessons) and
  `docs/scummc-reference.md` (generated, `make -C tools ref`) — the ScummC sources do not need to
  be re-read again. §3.1 now records every deviation actually shipped (no `askMenu`, 3 charsets,
  6 inventory slots, `.scost`-based talk frames, `mkbox.py` walkboxes, `card_later/card_end` names).
  Item dimensions: laptop 32x16, manual 24x16, tanmatsu 32x16, beer 16x16, AlmZudler 16x16,
  wallet 24x16, FighterChess 32x16.
  **Still open (30 tasks): nothing has been *played*.** `make run` has never been executed — every
  remaining task is a runtime/playtest task, which is why all new ticks say *static*. First launch
  watch-list: `cut` decls in room `Actors`, `setObjectOwner(item,0)` as the last statement of the
  drink handlers, `HallRight::entry()` returning early on first boot, the `0x0083` wipe before
  `startRoom(EndRoom)`, and whether ScummVM's DOTT path plays ScummC `sound` resources at all.
  Progress: 95/125 tasks.


- **2026-12-10 (later) — first visual playtest, three bugs found and fixed, build+install verified.**
  Screenshots were taken from a real ScummVM run (`tools/playtest.sh` + a new `tools/xplay.c`
  XTEST click/key/screenshot driver, driven by `make playtest`).  Found and fixed:
  (1) **pink laptop background** — object/prop state images are always opaque in ScummC
  (`scc_roobj.c` passes `transparentColor = -1`), so the magenta "transparent" fill showed as a
  pink box.  `tools/mkitems.py` now paints the verb-well colour (`mkverbs.WELL_FACE`) behind every
  icon.  (2) **icons misaligned in the inventory wells** — inventory icons are drawn through the
  verb-slot mechanism anchored top-left at `setVerbXY()`, so every icon is now emitted as exactly
  32x16 (art centred inside the slot canvas) and every `object` in `inventoryitems.scc` declares
  `w = 32; h = 16;` (a state smaller than the declaration aborted the compile with
  "Image size doesn't match the previously defined size").  `mkverbs.py` exports
  `INV_ICON_INSET = (4,1)`, which `mkscenes` turns into `INV_X0 198`/`INV_Y0 160` so a 32x16 icon
  is centred in the 40x19 well.  (3) **unreadable building text** — `mkart.text()` relied on
  `FreeTypeFont.getoffset()`, which does not exist in Pillow 12.1.1 (it also broke `make assets`);
  it now uses `font.getmask(s, mode="1")` + `font.getbbox(s)[:2]`, so (x,y) is the *ink* box.  The
  vending sign band became two crisp centred lines, "DRINKS" (8 px) and "1 EUR" (7 px).
  Also: Tanja was missing on first boot (`Actors::setupActors()` only places NPCs) —
  `outside.scc entry()` now does `putActorAt(VAR_EGO,OUTSIDE_EGO_X,OUTSIDE_EGO_Y,Outside)`.
  Dialog menus became keyboard-operable: `dialogEntry()` (clicked slot -> list index),
  `dialogLast()`, `dialogKey()` for `1..4`, `-`/`=` paging and Escape; keyboard events arrive in the
  verb script as `(area = 4, cmd = ASCII code)`.
  New harness: `make playtest` (install, launch ScummVM at native 320x200 with `--auto-detect`,
  drive it with `STEPS="click ...; shot name; quit"`, screenshots in `OUT`, `KEEP=1` keeps the
  window up).  **Caveat found the hard way:** it needs a real X session.  From an SSH-only login
  ScummVM dies with "Authorization required, but no authorization protocol specified"; the script
  now preflights with `xdpyinfo` and explains that instead of timing out.
  Resolution decision (user): keep 320x200 native — 640x480 is impossible for a ScummC v6/DOTT
  build; ScummVM may scale the window.
  Progress: 98/125 tasks.  Everything still open is a runtime/playtest task and needs a graphical
  login.

- **2026-12-10 (round 27) — Readable spoken text.**  User report: the text *above* the characters
  (ego + NPC speech) was unreadable because light-yellow glyph pixels landed on the bright room
  backdrops; the panel/verb text at the bottom was fine and stayed untouched.  One change cycle:
  (1) every `setActorTalkColor()` in `actors.scc` now uses `TEXT_SHADOW_COLOR` (60,66,78), so
  spoken text is dark, and (2) the body/spoken charset `vera` is rendered from
  **"LucasArts SCUMM - Outline"** by "Goatmeal" (`fonts/src/`, CC BY-NC-SA 3.0: attribution,
  non-commercial, share-alike — the game is free and credits the font in README.md).  Its glyphs
  are hollow 1-pixel outlines, so glyph interiors stay transparent: dark outlined text reads on
  the bright walls, light outlined text still reads on the dark cutscene cards.
  `-ch 768` reproduces the old 13 px cell exactly, so nothing in the layout moved.  `verbs`
  (11 px cell) and `vera-gui` (12 px) deliberately stay on DejaVu: outlined lowercase collapses
  into mush below ~8 px and those two charsets are too short for the outline style.
  Verified headlessly from the charset grid instead of by screenshot: cell 32 (space) is empty,
  every printable ASCII cell 33..126 carries ink, and `A`/`B`/`a` land on their own codes.
  `vera.char` 4879 -> 6655 bytes, `scummc6.001` 146532 -> 148308.  Both md5 references refreshed
  (`make test-ref`, `make install-ref`); `make test` and `make install-test` pass.  Installed into
  `~/games/discordmeet` for the user to judge whether the outline look is wanted everywhere.

- **2026-12-11 (round 28) — Two-tone charset: outline *and* fill.**  Follow-up to round 27: the
  hollow outline glyphs were legible but thin.  A CHAR resource is not restricted to one colour —
  ScummVM maps every glyph pixel through `_charsetColorMap[]`: index 0 transparent, index 1 replaced
  by the current text colour, indices 2..15 set by `setCharsetColors()` (16 values, op 0x6B9D).  A
  2 bpp charset can therefore paint body and outline in one pass.  New `tools/mkoutline.py`
  re-indexes the grid rendered by `char -font`: stroke body → index 1, contour → index 2, cell frame
  → index 3 (index `ncol-1`, what `char -ibmp` expects for a 4-colour palette).  Empty areas are
  measured with a 0-1 BFS over the whole grid (crossing ink costs 1, crossing a frame costs 0)
  instead of per cell, because `char` own cell scan cuts glyph rectangles one column short of their
  frame.  Result on `fonts/vera.bmp` (800x243): 8769 contour px, 4223 body px, 10320 frame px;
  `vera.char` stays 6655 bytes / 2 bpp / 254 glyphs, and a `char -ochar` → `char -obmp` round trip
  is identical to the grid except the frame reappearing at index 4 (`1 << bpp`).
  Wiring: `ResRoom::talkCharset()` in `common.scc` does `initCharset(textCharset)` plus
  `setCharsetColors([0, TALK_COLOR, TEXT_SHADOW_COLOR, 0 x13])` — `initCharset()` re-seeds the colour
  map, so `main()`, `Dialog::showDialog()` and `Verbs::showVerbs()` all call it after swapping back
  from the verb charset.  `actors.scc` went back to `setActorTalkColor(TALK_COLOR)`, so speech is a
  bright solid letter with a dark 1 px contour, while the cutscene/end cards keep their bright
  `printColor()` fills on the near-black background.  Fill colour is still chosen per speaker: index
  1 follows the active text colour, only the contour is fixed by the charset.
  User confirmed on a real run that the dialog text is readable now.  `verbs` and `vera-gui` stay
  1 bpp DejaVu.  Format rules recorded under "Charsets" in `docs/scummc-gotchas.md`, charset
  paragraph in `README.md` rewritten, `mkoutline.py` part of `make assets`.  Progress counters
  unchanged (98/125): this was a polish round, not a checklist task.

- **2026-12-11 (round 29) — Array leak and the F5 crash.**  Two runtime bugs from the user's
  playthrough: `ERROR: (5:12:0x146): Out of array pointers, 100 max!` after Renze -> CVJS ->
  Annejan, and `readArray: invalid array 110 (0)!` when pressing F5.  Both diagnosed in the
  ScummVM sources (`engines/scumm/script_v6.cpp`, `engines/scumm/gfx_gui.cpp`), not guessed.
  (1) `name[0] = "literal"` compiles to op 0xA4/0xCD (`SO_ASSIGN_STRING`), which calls
  `defineArray(...)` - it allocates a fresh array on every run.  The openquest idiom used in every
  question menu allocated the string first and *dropped* it whenever the topic was already asked
  (`if(asked) sentence = 0;`), so each rebuilt menu burned one of the 100 MAXS array slots; Renze's
  13-entry menu alone burned 78.  All menus now build a string only for entries they actually show
  (`sentence = 0; unless(ResRoom::askedX) sentence[0] = "..."; Dialog::dialogAdd(sentence);`) in
  `hall_left.scc` (13 entries), `hall_mid.scc` (Cavac, CVJS, Annejan) and `outside.scc` (drink
  menu); the dead `char* nothing` placeholder variables are gone, `switch()` indexes are unchanged
  because a `0` entry still occupies its slot.  `Dialog::dialogClear()`/`dialogRemove()` copy the
  entry into a local before `undim()` - `undim()` needs the variable holding the array id, and
  `undim(dialogList[i])` reads an array member as a variable number.  (2) v6
  `getBannerColor(i)` is `readArray(110, 0, i)` and ScummVM asks for indices up to 49 for the
  pause banner, F5 main menu and the quit/restart boxes; `ResRoom::main()` now dims 56 entries of
  `VAR_GUI_COLORS` (var 110) with the light `VERB_COLOR` in the text slots (2, 32, 25 + 6*b) and
  `VERB_BACK_COLOR` for fills and frame lines.  `SLD_FLAGS += -max-array 160` adds headroom only
  (MAXS block verified: `a0 00` at offset 9+12 of `scummc6.000`); it is not the fix.
  ScummC has no `%` operator and no `+=` - the colour loop steps with `i = i + 6`.  The earlier
  advice in `docs/scummc-gotchas.md` ("this is the real openquest idiom, do not fix it") was wrong
  and is replaced by a new "Arrays and strings" section.  `make all` + `make tentacle` clean; md5
  references refreshed.  Progress counters unchanged (98/125): crash fixes, no checklist item ticked.

- **2026-12-11 (round 30) — Cavac's menu was one entry short.**  Reported by the user: after a few
  answers were hidden, the clicked question played a different answer, and *"That's all. Thanks."*
  played the source code management answer without leaving the menu.  Cause: the menus are
  **positional** - entries are added in a fixed order and read back through `C_GRACE 0`,
  `C_SYNTH 1`, `C_SCM 2`, `C_BYE 3` (`hall_mid.scc`), and an answered topic only becomes a `0`
  entry.  The round 29 leak rewrite had dropped the *"What is SynthEngine3D?"* entry, so the menu
  had three entries while the switch still expected four: slot 2 held the exit text but hit
  `case C_SCM`.  Restored the entry (`hall_mid.scc:197`) and audited every menu by hand - Renze 14
  entries vs. `R_CPU 0 … R_MONEY 12`/`R_BYE 13`, Cavac 4, CVJS 3, Annejan 4, drink menu 3 with
  literal `choice` numbers and no defines - all correct, fact counters (`i < *_TOPICS`, Renze also
  excludes `R_MONEY`/`R_BYE`) unaffected.  To stop this class of bug from hiding again: new
  `tools/menucheck.py` (`make check-menus`, part of `make check`) parses the `#define`s, splits the
  menu scripts, pairs each entry with the `switch()` case *by position* and proves the pairing with
  the `ResRoom::asked*` flag the entry hides and the case sets; it also requires every rebuild of a
  menu loop to add the same list and the top slot to be a `*_BYE`.  Current output: Renze 14, Cavac
  4, CVJS 3, Annejan 4 ok, drink menu skipped, exit 0.  Contract recorded under "Arrays and
  strings" in `docs/scummc-gotchas.md`, command added to §8.  `make all` + `tentacle` clean, both
  md5 references refreshed (only `scummc6.000/.001` and `tentacle.000/.001` changed), installed to
  `~/games/discordmeet`.  Progress counters unchanged (98/125): bug fix, no checklist item ticked.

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

---

## 12. Next session, in order

1. Log in graphically on the machine (SSH alone has no X authorization).  Then
   `make -C /home/cavac/src/discordmeet playtest STEPS="..."` which installs, launches ScummVM at
   native 320x200, clicks through `STEPS` with `tools/xplay` and writes `OUT/NAME.png` +
   `OUT/NAME_big.png`; `KEEP=1` leaves the window open for hand testing.
2. First screenshot review (already scripted in the harness): inventory icons centred in their
   verb wells with the panel-coloured background (not pink), readable "TANMATSU CONGRESS",
   "DRINKS", "1 EUR" and "App Repository" signs, Tanja visible at startup.
3. Walk the §2.10 walkthrough end to end and tick the Phase 2–10 acceptance items. Anything that
   looks wrong is a *polish* task, not a blocker: the plan is to reach a playable state first
   (vending-machine art explicitly deferred).
4. Regression-test the round 29 crash fixes: talk through every topic of Renze, Cavac, CVJS and
   Annejan (ask everything twice where possible), buy both drinks, then press F5 and use the
   pause/quit boxes.  No `Out of array pointers` and no `readArray: invalid array 110` may appear.
4. Headless checks that always work: `make -C /home/cavac/src/discordmeet all` and
   `make -C /home/cavac/src/discordmeet detect`.
5. Then Phase 11 (music, text pass, visual pass) and Phase 12 (playtest checklist, all-DONE
   dashboard).
5. Open questions in §11 (Q1–Q5) still need answers before the release notes are final.
