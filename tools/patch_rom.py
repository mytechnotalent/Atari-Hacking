#!/usr/bin/env python3
"""
patch_rom.py - apply reproducible byte patches to SimpleInvaders.bin.

Every hack in Atari Hacking is a named list of byte edits. Each edit records
the ROM address, the file offset, the original bytes it expects to find, and
the replacement bytes it writes. The expected bytes are checked before the
write, so a patch can never silently land on the wrong byte.

Usage:
    python3 tools/patch_rom.py list
    python3 tools/patch_rom.py info infinite-lives
    python3 tools/patch_rom.py apply infinite-lives roms/SimpleInvaders.bin out.bin
    python3 tools/patch_rom.py apply infinite-lives,hyper-shot roms/SimpleInvaders.bin out.bin
    python3 tools/patch_rom.py build-all roms/SimpleInvaders.bin hacks
"""

import hashlib
import os
import shutil
import sys

ROM_BASE = 0xF000
ROM_SIZE = 4096
ROM_SHA256 = "8e9f65276e591cc68570c9be9507d5fc94c0f302c03bdcaf842aa7331eb8f4ce"


def edit(address, expected_hex, replacement_hex, note):
    """Build one byte edit from ROM address and hex strings."""
    expected = bytes.fromhex(expected_hex)
    replacement = bytes.fromhex(replacement_hex)
    if len(expected) != len(replacement):
        raise ValueError("expected/replacement length mismatch at %04X" % address)
    return {
        "address": address,
        "offset": address - ROM_BASE,
        "expected": expected,
        "replacement": replacement,
        "note": note,
    }


PATCHES = {
    "infinite-lives": {
        "title": "Infinite Lives",
        "blurb": "NOP the DEC Lives in HitPlayer; the ship still explodes and respawns, but lives never drop.",
        "edits": [
            edit(0xF62F, "c6 82", "ea ea", "DEC Lives -> NOP / NOP"),
        ],
    },
    "invincible": {
        "title": "Invincible",
        "blurb": "NOP the JSR HitPlayer in UpdateBomb; bombs pass through the ship harmlessly.",
        "edits": [
            edit(0xF616, "20 23 f6", "ea ea ea", "JSR HitPlayer -> NOP / NOP / NOP"),
        ],
    },
    "one-life": {
        "title": "One-Life Run",
        "blurb": "Start the game with one life instead of three.",
        "edits": [
            edit(0xF03B, "03", "01", "Initialize: LDA #3 -> LDA #1"),
        ],
    },
    "auto-fire": {
        "title": "Auto-Fire",
        "blurb": "NOP the BEQ that tests the fire button in UpdateFire; the ship fires whenever the shot slot is free.",
        "edits": [
            edit(0xF541, "f0 14", "ea ea", "BEQ UpdateFire_Done -> NOP / NOP"),
        ],
    },
    "laser-shield": {
        "title": "Laser Shield",
        "blurb": "Auto-fire plus an ignored busy check; the shot is pinned near the ship, hitting enemies that descend into it.",
        "edits": [
            edit(0xF541, "f0 14", "ea ea", "BEQ UpdateFire_Done -> NOP / NOP"),
            edit(0xF547, "d0 0e", "ea ea", "BNE UpdateFire_Done -> NOP / NOP"),
        ],
    },
    "hyper-shot": {
        "title": "Hyper Shot",
        "blurb": "Move the shot 8 rows per frame instead of 3 (and match the top-row guard to 8).",
        "edits": [
            edit(0xF574, "03", "08", "UpdateShot: CMP #3 -> CMP #8"),
            edit(0xF579, "03", "08", "UpdateShot: SBC #3 -> SBC #8"),
        ],
    },
    "sniper-shot": {
        "title": "Sniper Shot",
        "blurb": "Widen the horizontal hit test from 10 pixels to 255 pixels; only the vertical window matters.",
        "edits": [
            edit(0xF59E, "0a", "ff", "CheckEnemyHit: CMP #10 -> CMP #255"),
        ],
    },
    "score-x10": {
        "title": "Score x10",
        "blurb": "Add 0x10 (ten in BCD) per kill instead of 0x01.",
        "edits": [
            edit(0xF5B7, "01", "10", "CheckEnemyHit: ADC #1 -> ADC #$10"),
        ],
    },
    "frozen-enemies": {
        "title": "Frozen Enemies",
        "blurb": "NOP the JSR UpdateEnemies call in UpdateGame; enemies stay where they spawn.",
        "edits": [
            edit(0xF478, "20 4c f6", "ea ea ea", "JSR UpdateEnemies -> NOP / NOP / NOP"),
        ],
    },
    "no-bombs": {
        "title": "No Bombs",
        "blurb": "NOP the STA BombY and the bomb sound call in UpdateEnemies_DropBomb; enemies never release a bomb.",
        "edits": [
            edit(0xF6AB, "85 e7", "ea ea", "STA BombY -> NOP / NOP"),
            edit(0xF6AD, "20 b5 f6", "ea ea ea", "JSR PlayEnemyShotSound -> NOP / NOP / NOP"),
        ],
    },
    "blue-ship": {
        "title": "Blue Ship",
        "blurb": "Change the player ship color byte from gold ($1E) to bright blue ($8E).",
        "edits": [
            edit(0xF76B, "1e", "8e", "PlayerShip color byte: $1E -> $8E"),
        ],
    },
    "neon-arena": {
        "title": "Neon Arena",
        "blurb": "Replace the 22-byte PlayfieldData level table with a blue background, cyan line, green grid, and orange ground.",
        "edits": [
            edit(
                0xFB00,
                "00 49 00 00 00 00 02 00 18 24 32 02 f0 ff ff c8 04 f0 ff ff 00 00",
                "86 37 00 00 00 00 02 00 ff ff 9e 14 f0 81 81 c8 04 f0 ff ff 3e 00",
                "PlayfieldData: replace level header and four band records",
            ),
        ],
    },
}

# Composite hacks are applied in the order listed.
PATCHES["deluxe"] = {
    "title": "Deluxe Edition",
    "blurb": "Infinite Lives + Auto-Fire + Hyper Shot + Sniper Shot + Blue Ship + Neon Arena.",
    "compose": [
        "infinite-lives",
        "auto-fire",
        "hyper-shot",
        "sniper-shot",
        "blue-ship",
        "neon-arena",
    ],
}


def expand(name):
    """Return the list of leaf patch names for a patch or composite."""
    if name not in PATCHES:
        raise KeyError("unknown patch: %s" % name)
    spec = PATCHES[name]
    if "compose" in spec:
        names = []
        for child in spec["compose"]:
            names.extend(expand(child))
        return names
    return [name]


def all_edits(name):
    """Return every edit for a patch, including composite members."""
    edits = []
    for leaf in expand(name):
        edits.extend(PATCHES[leaf]["edits"])
    return edits


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def check_original(data, path):
    if len(data) != ROM_SIZE:
        raise ValueError("%s is %d bytes; expected %d" % (path, len(data), ROM_SIZE))
    if sha256(data) != ROM_SHA256:
        raise ValueError("%s is not the reference SimpleInvaders.bin (sha256 %s)" % (path, sha256(data)))


def apply_patch(data, name):
    """Apply a named patch (or comma-separated names) to a copy of data."""
    out = bytearray(data)
    names = []
    for part in name.split(","):
        part = part.strip()
        if part:
            names.append(part)
    for part in names:
        for e in all_edits(part):
            off = e["offset"]
            current = bytes(out[off:off + len(e["replacement"])])
            if current == e["replacement"]:
                continue
            if current != e["expected"]:
                raise ValueError(
                    "%s at %04X: found %s, expected %s" %
                    (part, e["address"], current.hex(" "), e["expected"].hex(" "))
                )
            out[off:off + len(e["replacement"])] = e["replacement"]
    return bytes(out)


def describe_changes(before, after):
    changes = []
    i = 0
    while i < len(before):
        if before[i] != after[i]:
            start = i
            while i < len(before) and before[i] != after[i]:
                i += 1
            changes.append((start, before[start:i], after[start:i]))
        else:
            i += 1
    return changes


def cmd_list():
    print("SimpleInvaders hacks")
    print("====================")
    for name, spec in PATCHES.items():
        kind = "composite" if "compose" in spec else "patch"
        n = len(all_edits(name))
        print("%-16s %-9s %2d edit(s)  %s" % (name, kind, n, spec["title"]))
        print("                 %s" % spec["blurb"])


def cmd_info(name):
    if name not in PATCHES:
        print("Unknown patch: %s" % name)
        return 1
    spec = PATCHES[name]
    print("%s - %s" % (name, spec["title"]))
    print(spec["blurb"])
    if "compose" in spec:
        print("Composed of: %s" % ", ".join(expand(name)))
    print()
    for e in all_edits(name):
        print("  %04X  file %04X  %-12s -> %-12s  %s" % (
            e["address"], e["offset"],
            e["expected"].hex(" "), e["replacement"].hex(" "), e["note"]))
    return 0


def read_rom(path):
    with open(path, "rb") as f:
        return f.read()


def write_rom(path, data):
    parent = os.path.dirname(os.path.abspath(path))
    if parent and not os.path.isdir(parent):
        os.makedirs(parent)
    with open(path, "wb") as f:
        f.write(data)


def cmd_apply(name, input_path, output_path):
    data = read_rom(input_path)
    check_original(data, input_path)
    patched = apply_patch(data, name)
    write_rom(output_path, patched)
    print("Applied %s -> %s" % (name, output_path))
    print("  size:   %d bytes" % len(patched))
    print("  sha256: %s" % sha256(patched))
    for start, before, after in describe_changes(data, patched):
        print("  offset %04X: %s -> %s" % (start, before.hex(" "), after.hex(" ")))
    return 0


def cmd_build_all(input_path, out_dir):
    data = read_rom(input_path)
    check_original(data, input_path)
    names = [n for n in PATCHES.keys()]
    for name in names:
        patched = apply_patch(data, name)
        out_path = os.path.join(out_dir, "SimpleInvaders-%s.bin" % name)
        write_rom(out_path, patched)
        print("%-16s %s  %s" % (name, sha256(patched)[:16], out_path))
    # Copy the recovered symbol file next to the ROMs when it exists.
    sym_src = os.path.join(os.path.dirname(os.path.abspath(input_path)), "SimpleInvaders.sym")
    if os.path.isfile(sym_src):
        for name in names:
            shutil.copyfile(
                sym_src,
                os.path.join(out_dir, "SimpleInvaders-%s.sym" % name),
            )
    return 0


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 1
    cmd = argv[1]
    if cmd == "list":
        cmd_list()
        return 0
    if cmd == "info" and len(argv) == 3:
        return cmd_info(argv[2])
    if cmd == "apply" and len(argv) == 5:
        return cmd_apply(argv[2], argv[3], argv[4])
    if cmd == "build-all" and len(argv) == 4:
        return cmd_build_all(argv[2], argv[3])
    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
