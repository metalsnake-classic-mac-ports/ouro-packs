# Pack format

The format of a fan dataset ("pack") for the Ouro ports, the same for all
of them, and of the library's index (decided 2026-12-10; the library's plan
is in [PLAN.md](PLAN.md)). The crate `ouro-pack` in `ouro-framework` implements
it (manifest, checks, catalogue, index); Quagmire and Harry read packs
with it.

## Where the ports stand (2026-12-20)

"Released" is the last tag; what came after it is on `main`, in no release yet.

| Port | Released | Data pack (`pack.txt`) | Packs |
|---|---|---|---|
| Quagmire + Sammy | 0.2.0 (2026-12-10) | `Quagmire data pack 1` (Sammy: second line `game Sammy the Cyclebot`) | mods, added in the game library or installed from the library ("Get packs online..."), since 0.2.0; high-res mods (scale 2 and 4) after 0.2.0; level packs are refused |
| S.C.Out | 0.2.1 (2026-11-23) | `S.C.Out data pack 1` | none (does not use `ouro-pack` yet) |
| Harry | 0.3.0 (2026-12-09) | `Harry the Handsome Executive data pack 8` | after 0.3.0: world packs (kind `levels`; the original's custom worlds, `Hwld`, converted, 2026-12-16) and graphics mods (kind `mod`; a replaced `Harry Graphics` converted, 2026-12-17), added and switched on on its WORLDS page, also converted by `ouro-harry --convert`; both offered by "Get packs online..." on the WORLDS page (2026-12-20); its catalogue comes with the next release |

The Atari ST ports have a library of their own with the same format
(`metalsnake-classic-atarist-ports/ouro-packs`; `ouro_pack::online::library_of`
says which one a game asks). Ouro Thriller (`thriller`, not released yet) loads
mods, also high-res (scale 2 and 4), and level packs (`levels/001.txt` and on); a mod with files in
`levels/` is refused.

What a mod can replace, by port:

- **Quagmire / Sammy**: `frames/GROUP/NAME.png` (every sprite frame on its
  own), `pictures/`, `patterns/`, `sounds/`; Sammy also `texts/ending.txt`
  and its font; with `graphics.scale` 2 or 4 every picture at that
  multiple of its size (high-res). Planned (Quagmire TODO.md): frames
  facing left, in-between animation steps (`roll-1+1.png`), whole sheets
  cut into frames on loading.
- **S.C.Out**: `graphics/tiles/`, `objects/`, fonts, `box/`, `icons/`,
  `frame/`, `pictures/`, `sounds/`, `music/music.flac`. Its renderer maps
  every colour to the 256-colour game palette: higher resolution and own
  colours need an RGB renderer first (S.C.Out TODO.md).
- **Harry**: `faces/`, `tiles/`, `pictures/`, `icons/`, `world/`,
  `sounds/`, `world_sounds/`, `music/` (with `music/recordings/ID.wav` /
  `.flac` played instead of a tune).

Level packs: S.C.Out's levels are `levels/NNN.txt` (40 × 24, a fixed
size), Harry's `levels/NN.txt` plus `world.txt`, Quagmire's `levels.txt`.
Harry's world packs are the only level packs a port plays so far, each
with its own records, saved games and Continue.

Harry's world packs (2026-12-16, `harry_data::pack::write_world`) are a
whole world: `world.txt`, `levels/`, `tiles.txt` with the tile pictures
not in the data pack, `world/` (story pictures and title cards),
`texts.txt`, `world_sounds/`. A world pack's pictures have the ids of
Episode 1's but other sizes, so Harry's catalogue (`ouro-harry
--catalogue`) lists `world/` without picture sizes.

## The pack

A zip file. In it, at the top:

- `pack.toml`: the manifest (below).
- `preview.png`: the picture shown in the library, at the game's screen
  size or a whole multiple of it.
- Every other file replaces the game's file of the same path (a mod), or
  is a file of the level pack. The paths are the game's data pack paths;
  the ports' `pack.rs` documents them.

Packs made before this format (Quagmire's datasets with `name` and `game`
in a `pack.txt`) are not supported any more (decided 2026-12-10): the
ports load only packs with a `pack.toml`.

## `pack.toml`

```toml
format = 1                    # this manifest format; a port refuses a larger one
id = "smooth-sammy"           # unique in the library: a-z, 0-9 and '-', 3 to 40 characters
name = "Smooth Sammy"
version = "1.0.0"             # SemVer; a new upload needs a larger one
kind = "mod"                  # "mod" or "levels"
authors = ["Jane Doe"]
licence = "CC-BY-4.0"         # SPDX expression
description = """
Sammy with twice as many animation steps.
"""
homepage = "https://..."      # optional

[game]
id = "sammy"                  # quagmire, sammy, scout, harry, thriller
port = ">=0.2"                # SemVer range of the port's version it works with

[graphics]                    # optional
scale = 2                     # high-res: pictures at 2 or 4 times the original's size (default 1)

[limits]                      # optional, level packs: what they raise (names per game)
platforms = 20
enemies = 12
```

Rules:

- **No list of what it replaces**: the files themselves say it, and the
  library shows it from them. Rule 8 of the ports names "what it
  replaces" as a field; a second list could only disagree with the files
  (decided 2026-12-10).
- `game.port`: the uploader states what they tried. The index offers a
  pack only to ports in its range, and the game hides the others.
- `limits`: each port knows its names and its largest values; a pack over
  them, or with a name the port does not know, needs a newer port and
  does not load (the library says so).
- `graphics.scale`: 1, 2 or 4 (high-res graphics), the same for every
  picture of the pack. Whole multiples keep the game's positions, masks
  and collision rectangles exact; a factor like 1.5 would need rounding
  everywhere. Each allowed scale is a multiple of the smaller ones, so
  packs of different scales can be on together: the game draws at the
  largest and enlarges the others pixel for pixel. 4 is the most a game
  draws in software (2048 x 1456 for Quagmire).
- Text in UTF-8. Sizes: the manifest at most 16 KB, the description at
  most 2000 characters.

## Checks (crate `ouro-pack`)

Run by the library's Actions on every submission and by the game on every
install:

- the zip: at most 50 MB; unpacked at most 150 MB; no file over 1 MB
  packed more than 20 times smaller than it is (zip bombs; a small level
  file of zeros may pack well); at most 4 times as many files as the
  game's data pack has (below); its sizes as the zip gives them;
- paths: relative, `/` between the parts, no part empty, `.` or `..`, no
  `\` or `:`, no links; no two files whose names differ only in upper and
  lower case (one file on macOS and Windows);
- what zip tools add (`__MACOSX/`, `.DS_Store`, `Thumbs.db`,
  `desktop.ini`) is left out without a word;
- types by extension (lower case) and by content: `.png` decoded whole (at
  most 8192 pixels a side and 16 million pixels: a small file may claim a
  huge picture), `.wav`, `.flac`, `.ogg` decoded whole (at most 20
  minutes), `.txt`, `.gpl` (S.C.Out's palette) and `.toml` UTF-8; nothing
  else;
- the manifest: all fields present and valid, `kind` and `game.id` known;
- the manifest's game is the catalogue's, its port range holds the
  catalogue's port version;
- for a mod: every file is a file of the game's data pack; pictures at
  `scale` times the original's size. Extra files a port may load beyond
  its data pack (in-between steps, facing left) come into the catalogue
  once a port loads them;
- for a level pack: new files only in the game's folders; its files that
  replace the game's at `scale`, its new pictures at any size.

Without a readable manifest the checks that need its kind and scale are
left out, so the report is not full of follow-ups.

The last check needs to know the game's files without the game's data
(the originals' content must not be in the public repository). So each
port that loads packs prints a **catalogue** of each of its games
(`--catalogue GAME`): per file of its built-in data pack the path and, for
pictures, the size. No content, only names and numbers. The port checks a
pack against the same catalogue when it is installed, so the library and
the game cannot disagree. The library keeps one per game and port version
(`catalogue/<game>-<port version>.txt`), written by
`tools/catalogues.sh` after a port's release:

```text
Ouro pack catalogue 1
game sammy
port 0.1.0
screen 640x480
picture 32x32 frames/robot/roll-1.png
file sounds/128.wav
```

A picture's size comes before its path, so a path may hold spaces. The
data pack's own `pack.txt` is not in it. `ouro-pack catalogue` writes one
from a data pack too, for a port that does not print its own yet.

### How the limits were chosen

The ports' data packs (2026-12-10):

| Data pack | Files | Zip | Unpacked | Factor |
|---|---|---|---|---|
| Quagmire | 417 | 1.0 MB | 1.9 MB | 2.0 |
| Sammy | 724 | 1.9 MB | 3.3 MB | 1.9 |
| S.C.Out | 781 | 3.6 MB | 4.8 MB | 1.4 |
| Harry | 1402 | 8.3 MB | 18.5 MB | 2.3 |

The packs shrink to about half in the zip: the extract tools write PNGs
with weak compression and the WAVs and texts compress. Fan PNGs saved
with strong compression will shrink less. 150 MB unpacked is three times
the 50 MB zip.

The number of files depends on the game: a mod that replaces every
picture and adds in-between animation steps has several files per frame
of the original. Four times the data pack's files (Quagmire 1668, Harry
5608) is a first guess; to be checked against the first real mods with
animation steps, then fixed.

## The index

`index.json` in the library's repository, changed when a pack is approved or
removed. The games read it from
`https://raw.githubusercontent.com/metalsnake-classic-mac-ports/ouro-packs/main/index.json`:

```json
{
  "format": 1,
  "packs": [
    {
      "id": "smooth-sammy",
      "name": "Smooth Sammy",
      "kind": "mod",
      "authors": ["Jane Doe"],
      "licence": "CC-BY-4.0",
      "description": "...",
      "game": "sammy",
      "versions": [
        {
          "version": "1.0.0",
          "port": ">=0.2",
          "size": 1234567,
          "sha256": "...",
          "zip": "https://github.com/.../releases/download/sammy-smooth-sammy-1.0.0/smooth-sammy-1.0.0.zip",
          "preview": "https://.../preview.png",
          "approved": "2026-12-10"
        }
      ]
    }
  ]
}
```

The game takes the newest version whose `port` range holds its own
version.

## Installed

The game keeps an installed pack as `packs/<id>-<version>.zip` in its pref
folder (Quagmire today: the file's own name), and the library's id with
it, so it can show updates and "no longer in the library".
