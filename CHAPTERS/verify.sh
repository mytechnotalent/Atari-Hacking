#!/bin/bash

#
# FILE: verify.sh
#
# DESCRIPTION:
# Build verification script for Atari Hacking.
#
# BRIEF:
# Checks the book sources, builds every example hack ROM from the reference
# ROM, and rebuilds the complete hack set in ../hacks/. Each example is
# self-contained in CHAPTERS/examples/chNN/: its Makefile patches
# ../../../roms/SimpleInvaders.bin with the named patch and copies the
# recovered Stella symbol file.
#
# The script stops at the first failure so the failing chapter is obvious.
#
# REQUIREMENTS:
#   python3   the patch engine and book checker
#   make      the build tool
#
# USAGE:
#   ./verify.sh
#
# Exit status: 0 = everything passed. 1 = at least one check failed.
#

set -euo pipefail

cd "$(dirname "$0")"

echo "== book checks"
python3 ../tools/check_book.py

echo "== example ROMs"
for d in examples/ch*/; do
    name=${d%/}
    echo "== $name/"
    ( cd "$name" && make clean >/dev/null && make >/dev/null )
done

echo "== full hack set"
python3 ../tools/patch_rom.py build-all ../roms/SimpleInvaders.bin ../hacks >/dev/null

echo "== final capstone"
( cd final-hacks && make clean >/dev/null && make >/dev/null )

echo "All book checks, example ROMs, and hacks passed."
