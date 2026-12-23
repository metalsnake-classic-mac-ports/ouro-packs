# ouro-packs

The pack library of the Ouro ports: fan packs (mods now, level packs
later) that players install from inside the games. Free of charge;
nothing is sold.

## Submitting a pack

1. Make the pack: a zip with a `pack.toml` and a `preview.png`, and the
   game's files it replaces. [FORMAT.md](FORMAT.md) describes it.
2. Try it in the game: in the game library, "Add from a file..." (or drop
   the zip on the window). The game runs the same checks as this library
   and says what is wrong.
3. [Open a submission](../../issues/new?template=pack.yml) and drag the
   zip into it (up to 25 MB). A larger pack (up to 50 MB): put it in a
   release of your own GitHub repository and give the link to its
   download.
4. The checks answer in the issue within minutes. If they find problems,
   fix the pack and edit the issue with the new zip; they run again.
5. MetalSnake reviews every pack that passed. Once approved, it appears in
   the games' pack library, and the issue is closed. A new version is a
   new submission.

Only the games named in the catalogues below take packs so far: Quagmire
and Sammy the Cyclebot (Ouro-Quagmire).

## A problem with a pack in the library

Open an ordinary issue and name the pack: content that is not the
author's to share, content from the original games, or anything else
that should not be there.

## For the maintainer

- `/approve <12 hex digits>` in a comment on a submission that passed (the
  checks' answer gives the line): the zip is fetched and checked again;
  only the very zip reviewed is taken (its hash). It becomes the release
  `<game>-<id>-<version>` and an entry in `index.json`.
- `/reject <reason>`: the issue is closed with the reason.
- Remove a pack: Actions → remove → Run workflow, with its id and the
  reason. Its releases (all versions) are deleted; it leaves the index.
- The daily digest of the `notify` repository lists submissions that have
  waited longer than a day.

## What is here

- `index.json`: the approved packs, read by the games. Its history is the
  record of what was approved and removed. The packs themselves are
  release files, never in git, so a removed pack is gone.
- `catalogue/`: per game and port version the files a pack may replace and
  the sizes of the pictures (names and numbers only, no content of the
  games). Made by `tools/catalogues.sh` after a port's release; it builds
  the ports next to this repository and asks them (`--catalogue`). The
  `0.1.0` ones come from Quagmire's development state after 0.1.0; the
  released 0.1.0 cannot load these packs, 0.2.0 is the first that can.
- `.github/`: the submission form and the workflows `check` (on every
  submission), `review` (`/approve`, `/reject`) and `remove`; they build
  the checks (`ouro-pack`) from
  [ouro-framework](https://github.com/metalsnake-classic-mac-ports/ouro-framework).
- `tools/submission.py`: what the workflows read from issues and comments
  and the texts they answer with (tests: `python3 -I -m unittest discover
  -s tools`).
- [PLAN.md](PLAN.md): what is still to do, and why the library is built this
  way; [FORMAT.md](FORMAT.md): the pack format.

### Setting up the repository on GitHub

- Public (the games read `index.json` without a token).
- Labels: `pack`, `checked`, `problems`, `approved`, `rejected`.
- No setting for the workflows' rights: each asks for what it needs in
  its `permissions` (the organisation keeps the default at read).
- A run that fails for GitHub's own reasons (an HTTP 500 happened while
  testing) leaves no answer in the issue: comment the command again.
- The account watches the repository, so submissions reach the digest.
