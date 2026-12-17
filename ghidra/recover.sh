#!/bin/bash

#
# FILE: recover.sh
#
# DESCRIPTION:
# Rebuild the Ghidra project and export the recovered analysis files.
#
# BRIEF:
# Runs analyzeHeadless on roms/SimpleInvaders.bin, imports it as a raw
# 6502 binary at $F000, and runs Atari2600Recover.java to disassemble the
# reachable code, create the 28 functions, apply the recovered labels,
# and write ghidra/analysis/*.txt.
#
# REQUIREMENTS:
#   Ghidra 12.x with support/analyzeHeadless
#   Java 21
#
# USAGE:
#   ./ghidra/recover.sh
#   GHIDRA_HOME=/path/to/ghidra ./ghidra/recover.sh
#

set -euo pipefail

cd "$(dirname "$0")/.."

ANALYZE=${GHIDRA_ANALYZE:-}

if [ -z "$ANALYZE" ] && [ -n "${GHIDRA_HOME:-}" ]; then
    ANALYZE="$GHIDRA_HOME/support/analyzeHeadless"
fi

if [ -z "$ANALYZE" ] || [ ! -x "$ANALYZE" ]; then
    for candidate in /Applications/ghidra_*/support/analyzeHeadless "$HOME"/ghidra_*/support/analyzeHeadless /opt/ghidra*/support/analyzeHeadless; do
        if [ -x "$candidate" ]; then
            ANALYZE="$candidate"
        fi
    done
fi

if [ -z "$ANALYZE" ] || [ ! -x "$ANALYZE" ]; then
    echo "Could not find analyzeHeadless. Set GHIDRA_HOME or GHIDRA_ANALYZE."
    exit 1
fi

PROJECT_DIR=${GHIDRA_PROJECT_DIR:-ghidra/project}
mkdir -p "$PROJECT_DIR"

echo "== analyzeHeadless: $ANALYZE"
echo "== project: $PROJECT_DIR/AtariHacking.gpr"

"$ANALYZE" "$PROJECT_DIR" AtariHacking \
    -import roms/SimpleInvaders.bin \
    -loader BinaryLoader \
    -loader-baseAddr 0xf000 \
    -processor 6502:LE:16:default \
    -scriptPath ghidra/scripts \
    -postScript Atari2600Recover.java ghidra/symbols/SimpleInvaders.labels.txt ghidra/analysis \
    -overwrite

echo "== analysis written to ghidra/analysis/"
