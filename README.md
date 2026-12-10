# ouro-packs

The pack library of the Ouro ports: fan datasets (mods and, later, level
packs) that players install from inside the game. Free of charge; nothing
is sold.

The plan is in [PLAN.md](PLAN.md), the pack format in
[FORMAT.md](FORMAT.md); the checks are the crate `ouro-pack` in
ouro-framework. Not built yet: the submissions, the Actions, the index.

- `catalogue/`: per game and port version the files a pack may replace
  and the sizes of the pictures (names and numbers only, no content of
  the games). Made by `tools/catalogues.sh` after a port's release; it
  builds the ports next to this repository and asks them
  (`--catalogue`). Quagmire and Sammy so far; S.C.Out and Harry once
  they load packs. The `0.1.0` ones come from Quagmire's development
  state after 0.1.0 (which could not load these packs yet) and are
  replaced at its next release.
