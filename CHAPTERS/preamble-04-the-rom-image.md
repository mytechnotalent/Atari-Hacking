# Preamble 4 - The ROM Image

> **Before you start:** [Preamble 3 - The TIA and RIOT](preamble-03-the-tia-and-riot.md)
>
> **Goal:** treat a `.bin` file as an address space, not a mystery, and
> never patch the wrong byte.

## The file and the address space

`SimpleInvaders.bin` is 4,096 raw bytes. There is no header: byte 0 is the
first byte of the cartridge window. The mapping is fixed:

```text
file offset = address - $F000
address     = file offset + $F000
```

So:

| Address | File offset | Meaning in SimpleInvaders |
|---------|-------------|---------------------------|
| `$F000` | `$0000` | `Start` |
| `$F62F` | `$062F` | `DEC Lives` |
| `$FB00` | `$0B00` | `PlayfieldData` |
| `$FFFC` | `$0FFC` | reset vector low byte |

A patch tool should accept the ROM address for humans and compute the file
offset for the file. Both are shown in every patch table in this book.

## The vectors

The last four bytes of the 4K image are the 6507's vectors:

```text
FFFC  00 F0    reset vector -> $F000
FFFE  00 F0    IRQ/BRK vector -> $F000
```

Both point at `Start`. The CPU reads `$FFFC` and `$FFFD` at power-on and
begins executing at `$F000`. Finding a pointer to `$F000` at offset
`$0FFC` is the first confirmation that the file is a standard 4K
cartridge and that its code starts at the base of the window. `[6502 Card]`

## Inspect the bytes

Use any hex viewer:

```sh
xxd -l 64 roms/SimpleInvaders.bin
xxd -s 0x62f -l 16 roms/SimpleInvaders.bin
xxd -s 0x0b00 -l 32 roms/SimpleInvaders.bin
```

The first command shows the reset setup and the start of `Start`. The
second shows `HitPlayer`'s life decrement: `c6 82`. The third shows the
level table's header byte and band records.

## Hash first, patch second

The book's reference binary has this identity:

```text
size:   4096 bytes
sha256: 8e9f65276e591cc68570c9be9507d5fc94c0f302c03bdcaf842aa7331eb8f4ce
```

Every address in this book is valid only for that hash. ROM hacks are
often distributed with multiple revisions, translations, or bad dumps. A
patch built for one revision can corrupt another. `tools/patch_rom.py`
refuses to touch a file whose size or SHA-256 does not match.

A lesson from the companion repository: a build folder may contain a
`.lst` or `.sym` file from an earlier source revision while the shipped
`.bin` has moved on. A listing whose addresses do not match the exact
binary in your hands is worse than no listing. Always regenerate the
listing from the binary you are patching, or hash the binary you are
reading against the book's hash.

## What a patch is

A patch is a set of edits. Each edit is:

```text
address   file offset   expected old bytes   replacement bytes
$F62F     $062F         c6 82                ea ea
```

The expected bytes are part of the patch, not paperwork. Before writing,
the patcher reads the old bytes and refuses to continue if they differ.
That one rule prevents almost every "my hack crashed and I don't know
why" accident.

## Reproducible patches

The book's patcher is `tools/patch_rom.py`. It stores every hack as data
and can list, explain, apply, and compose patches:

```sh
python3 tools/patch_rom.py list
python3 tools/patch_rom.py info infinite-lives
python3 tools/patch_rom.py apply infinite-lives roms/SimpleInvaders.bin /tmp/lives.bin
```

The output includes the new SHA-256 and every changed offset. A hack that
cannot be reproduced from the reference hash and the patch list is not a
finished hack.

## Checkpoint

1. What is the file offset of `$F000`? Of `$F62F`? Of `$FB00`?
2. What two words live at `$FFFC` and `$FFFE`?
3. Why does the patcher check expected bytes?
4. Why should you not trust an old `.lst` file?
5. What is the SHA-256 of the reference ROM?

## Exercises

1. Use `xxd` to confirm that offset `$0FFC` holds `00 f0 00 f0`.
2. Run `python3 tools/patch_rom.py info one-life` and convert its file
   offsets to ROM addresses by hand.
3. Change one byte of a copy of the ROM and try `patch_rom.py apply`; what
   error does it print?

## Next

[Preamble 5 - Ghidra](preamble-05-ghidra.md)
