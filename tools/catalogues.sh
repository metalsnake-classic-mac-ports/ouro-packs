#!/bin/sh
# Write the catalogues of the ports that load packs into catalogue/:
# <game>-<port version>.txt, the files and picture sizes a pack for that
# port version is checked against (FORMAT.md, "Checks"). Each port prints
# its own (--catalogue), from the data it has built in, so the library
# checks exactly what the game checks when a pack is installed.
#
# Run after a port's release, from its released source: builds the port
# next to this repository (../Ouro-Quagmire) and asks it.
set -eu
here=$(cd "$(dirname "$0")/.." && pwd)
ports=$(dirname "$here")

# port folder, binary, games it plays
write() {
    folder=$1 binary=$2
    shift 2
    (cd "$ports/$folder" && cargo build --quiet --release)
    program="$ports/$folder/target/release/$binary"
    version=$("$program" --version | awk '{print $2}')
    for game in "$@"; do
        "$program" --catalogue "$game" > "$here/catalogue/$game-$version.txt"
        echo "catalogue/$game-$version.txt"
    done
}

write Ouro-Quagmire ouro-quagmire quagmire sammy
# Harry loads packs after 0.3.0: run once a release has them
write "Ouro-Harry the Handsome Executive" ouro-harry harry
# S.C.Out: once it loads packs (its TODO.md)
