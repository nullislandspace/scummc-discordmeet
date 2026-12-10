# discordmeet

A small ScummC adventure for ScummVM. Tanja Greenhorn arrives at a conference
with nothing but her laptop and leaves with her own open source game,
**FighterChess**, published to the App Repository.

Status: all seven screens, the whole cast, the inventory and every dialogue are
scripted, and `make` links the game without errors. What is left is the playtest and
polish pass. Scope and progress are tracked in [implementation.md](implementation.md).

## Build

Requires a [ScummC](https://github.com/cavac/scummc) checkout:

```sh
make -C . check      # build, install, let ScummVM detect the game
make -C . install    # -> ~/games/discordmeet
make -C . run        # start it
```

Stock ScummVM does not know the `scummc6.*` file names, so the installed build
is linked with `sld -key 0x69` and therefore shows up as *Day of the Tentacle*.
Only the file names and that detection key are reused: **no Day of the Tentacle
graphics, sound or script data is shipped**. Rename the detected game to
`discordmeet` in the ScummVM launcher.

## Play

`~/games/discordmeet` holds `tentacle.000`, `tentacle.001`, `monster.sou` and this
README.  `monster.sou` is ScummC's sound container: the linker only writes it when the
game declares at least one voice, and it is named `monster.sou` purely because the
build masquerades as Day of the Tentacle. Its content is our own generated
`sounds/door.voc`.
Point ScummVM at that directory (SCUMM engine, "Add Game...").
