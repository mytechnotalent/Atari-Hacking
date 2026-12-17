# Atari Hacking - The Book

A hands-on course in Atari 2600 reverse engineering and ROM hacking. You
start with **SimpleInvaders**, a finished 4,096-byte cartridge with no
labels, recover its code, variables, and data with **Ghidra**, prove the
behavior with **Stella**, and build twelve checked byte patches plus a
Deluxe composite ROM.

> **This is the follow-on book.** *Atari Development* builds
> SimpleInvaders forward from DASM source. This book walks the opposite
> direction: finished binary to recovered design to patched ROM.

> **The book is complete:** 10 preambles, 22 chapters, 11 appendices, 13
> buildable example ROMs, and 13 built hacks in `hacks/`.

---

## Before you start

You need:

- **Ghidra** 11 or 12 with the 6502 processor module
- **Java** 21
- **Stella** 7.0 or later with its debugger
- **Python** 3.10 or later
- **Make**
- A terminal and a text editor

You do **not** need the original source. The companion book is helpful
but not required; the preambles restate the hardware and CPU needed.

---

## How the book is organized

1. **Preambles** - setup, hardware, tools, method, and patching
   discipline.
2. **Chapters 1-9** - recover SimpleInvaders from the binary: entry,
   frame, 28 functions, RAM map, data tables, player/enemy/screen logic,
   and the reproducible analysis exports.
3. **Chapters 10-22** - hack it: twelve single patches, each with its
   finding, edit, build, Stella verification, side effects, and
   exercises, followed by the Deluxe capstone.
4. **Appendices** - Ghidra and Stella references, the recovered function,
   RAM, and data maps, undocumented opcodes, patch reference, opcode
   cheat sheet, glossary, sources, and troubleshooting.

Every chapter ends with a **Checkpoint**, and build/hack chapters end with
**Exercises** and **What you learned**. Every chapter, preamble, and
appendix ends with **Next**.

---

## Preambles - Foundations

| # | Title | What you learn |
|---|-------|----------------|
| 0 | [Setup](preamble-00-setup.md) | Install Ghidra, Java, Stella, Python, Make; verify the ROM hash |
| 1 | [What Is an Atari 2600?](preamble-01-what-is-a-2600.md) | Chips, map, frame, why a 4K ROM is hackable |
| 2 | [The 6507](preamble-02-the-6507.md) | Registers, flags, listing format, encodings, LXA |
| 3 | [The TIA and RIOT](preamble-03-the-tia-and-riot.md) | Register alphabet, aliasing, timing as evidence |
| 4 | [The ROM Image](preamble-04-the-rom-image.md) | Offsets, vectors, hashing, expected bytes |
| 5 | [Ghidra](preamble-05-ghidra.md) | Import raw 6502 at $F000, disassemble, label, headless script |
| 6 | [Stella](preamble-06-stella.md) | Debugger, break/watch/step/frame, symbol file |
| 7 | [The Reverse-Engineering Method](preamble-07-reverse-engineering-method.md) | Evidence ranks, finding cards, side effects |
| 8 | [Patching Discipline](preamble-08-patching-discipline.md) | NOP, immediates, branches, same-length patches |
| 9 | [The Tools of the Book](preamble-09-tools-of-the-book.md) | Repository tour and repeat commands |

---

## Part 1 - Recovering SimpleInvaders

| # | Title | What you learn |
|---|-------|----------------|
| 1 | [First Look at the ROM](chapter-01-first-look.md) | Hash, reset vector, four regions, first import |
| 2 | [The Frame](chapter-02-the-frame.md) | Start, NextFrame, VerticalBlank, VisibleFrame, UpdateGame |
| 3 | [Naming the Routines](chapter-03-naming-the-routines.md) | All 28 functions and the evidence for each name |
| 4 | [The RAM Map](chapter-04-the-ram-map.md) | All 61 variables and arrays in $80-$F4, stack budget |
| 5 | [The Code/Data Boundary](chapter-05-the-code-data-boundary.md) | Tables, 9-byte sprites, 84 enemies, level table, free ROM |
| 6 | [The Player Path](chapter-06-the-player-path.md) | ReadInput, movement, firing, shot, hit test, BCD score |
| 7 | [The Enemy and Game State Path](chapter-07-the-enemy-and-game-state-path.md) | UpdateGame, LFSR, spawn, bomb, HitPlayer, sounds, game over |
| 8 | [The Screen Path](chapter-08-the-screen-path.md) | VerticalBlank, SelectSprites, PrepareHud, SetObjectXPos, kernel |
| 9 | [The Recovered Analysis](chapter-09-the-recovered-analysis.md) | Script, exports, symbol file, completeness checklist |

---

## Part 2 - Hacking SimpleInvaders

| # | Title | Patch | What you build |
|---|-------|-------|----------------|
| 10 | [Hack 01: Infinite Lives](chapter-10-hack-01-infinite-lives.md) | `infinite-lives` | NOP DEC Lives; game over unreachable |
| 11 | [Hack 02: Invincible](chapter-11-hack-02-invincible.md) | `invincible` | NOP JSR HitPlayer; bombs pass through |
| 12 | [Hack 03: One-Life Run](chapter-12-hack-03-one-life-run.md) | `one-life` | Starting lives 3 -> 1 |
| 13 | [Hack 04: Auto-Fire](chapter-13-hack-04-auto-fire.md) | `auto-fire` | Fire-button branch NOPed |
| 14 | [Hack 05: Laser Shield](chapter-14-hack-05-laser-shield.md) | `laser-shield` | Both fire gates NOPed; pinned shot |
| 15 | [Hack 06: Hyper Shot](chapter-15-hack-06-hyper-shot.md) | `hyper-shot` | Shot step and guard 3 -> 8 |
| 16 | [Hack 07: Sniper Shot](chapter-16-hack-07-sniper-shot.md) | `sniper-shot` | Horizontal tolerance 10 -> 255 |
| 17 | [Hack 08: Score x10](chapter-17-hack-08-score-x10.md) | `score-x10` | BCD add 1 -> 10 |
| 18 | [Hack 09: Frozen Enemies](chapter-18-hack-09-frozen-enemies.md) | `frozen-enemies` | NOP JSR UpdateEnemies |
| 19 | [Hack 10: No Bombs](chapter-19-hack-10-no-bombs.md) | `no-bombs` | Skip bomb spawn and drop sound |
| 20 | [Hack 11: Blue Ship](chapter-20-hack-11-blue-ship.md) | `blue-ship` | PlayerShip color $1E -> $8E |
| 21 | [Hack 12: Neon Arena](chapter-21-hack-12-neon-arena.md) | `neon-arena` | New 22-byte PlayfieldData table |
| 22 | [Capstone: The Deluxe Edition](chapter-22-capstone-deluxe.md) | `deluxe` | Six patches composed; full verification |

Every hack chapter has a complete example in `examples/ch10` through
`examples/ch22`. The examples build a `SimpleInvaders.bin` from the
reference ROM with `make`, and copy `SimpleInvaders.sym` beside it.

---

## The appendices

| Appendix | Content |
|---------:|---------|
| 01 | Ghidra import, headless command, GUI operations |
| 02 | Stella commands, symbols, verification sessions |
| 03 | The 28-function map and call tree |
| 04 | The complete RAM map and reader/writer index |
| 05 | The complete data map and table formats |
| 06 | Undocumented opcodes and the LXA in CLEAN_START |
| 07 | Every patch, side effect, and built ROM hash |
| 08 | 6502 opcode, branch, BCD, and offset cheat sheet |
| 09 | Glossary |
| 10 | Sources and further reading |
| 11 | Troubleshooting |

---

## Conventions

- Code and bytes are 6502 for the Atari 2600.
- Addresses are hexadecimal with `$`; file offsets are hexadecimal with
  `0x` or `$`; the mapping is `offset = address - $F000`.
- Ghidra listings show immediates as `#0xNN`; the book's tables show
  bytes and DASM-style `#nn`.
- Commands are shown in `sh` blocks.
- Every hardware claim cites a source: see [`sources.md`](sources.md).
- Every hack is a checked byte patch in `tools/patch_rom.py`.
- Every example is built by `verify.sh`.
- ASCII only: no em dashes, en dashes, or curly quotes.
- No heredocs in any file.

---

## Companion material

- [`roms/SimpleInvaders.bin`](../roms/SimpleInvaders.bin) - the reference ROM
- [`roms/SimpleInvaders.sym`](../roms/SimpleInvaders.sym) - symbols for Stella
- [`ghidra/`](../ghidra/) - recovery script, label map, analysis exports
- [`tools/patch_rom.py`](../tools/patch_rom.py) - named, checked patches
- [`examples/`](examples/) - one buildable hack per hack chapter
- [`final-hacks/`](final-hacks/) - the Deluxe capstone and hack table
- [`../hacks/`](../hacks/) - built patched ROMs and symbol files
- [`verify.sh`](verify.sh) - full verification
- [`sources.md`](sources.md) - citation mapping
- [`research-notes.md`](research-notes.md) - verified facts used to write
- [`syllabus.md`](syllabus.md) - the full topic plan

---

## Start here

1. [Preamble 0 - Setup](preamble-00-setup.md)
2. [Preamble 1 - What Is an Atari 2600?](preamble-01-what-is-a-2600.md)
3. [Chapter 1 - First Look at the ROM](chapter-01-first-look.md)
