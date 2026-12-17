![image](Atari-Hacking.png)

<br>

## FREE Reverse Engineering Self-Study Course [HERE](https://github.com/mytechnotalent/Reverse-Engineering)

<br>

# Atari Hacking
A FREE comprehensive step-by-step Atari 2600 reverse engineering and ROM hacking course. Starting from the finished 4K SimpleInvaders cartridge and zero labels, you recover the code with Ghidra, prove the behavior with Stella's debugger, and build twelve checked byte patches plus a Deluxe composite ROM.

This is the follow-on book to [Atari Development](https://github.com/mytechnotalent/Atari-Development), which builds SimpleInvaders forward from DASM source. This book walks the opposite direction: binary to design to hack.

<br>

# FREE Book [Read Online](CHAPTERS/README.md)

<br>

# Required Skills
Students should have a working understanding of the following items:

- **Command Line Interface (CLI):** navigating directories and running `python3`, `make`, `shasum`/`sha256sum`, and `stella`.
  - Training Link [HERE](https://www.freecodecamp.org/news/command-line-commands-cli-tutorial)
- **Binary and Hexadecimal:** bits, bytes, two's complement, and file offsets.
- **Atari 2600 basics or Atari Development:** the 6507, 6532 RIOT, TIA, DASM, and Stella. The book restates what you need, but the companion book is the natural prerequisite.

<br>

# Hardware
No hardware is required. A real 2600 and a flash cart are optional; every hack runs in Stella.

### Required
- **macOS, Linux, or Windows (WSL2)** with a terminal
- **Ghidra** 11 or 12 (developed with 12.1.4 PUBLIC)
- **Java** 21 (for Ghidra)
- **Stella** 7.0 or later (emulator and debugger)
- **Python** 3.10 or later
- **Make** (runs the example Makefiles)

### Optional
- **DASM** - only to rebuild the original source; not needed to hack the ROM
- **VS Code** - recommended editor

<br>

# Development Environment Setup
Everything installs natively. No VM is required.

### macOS
```bash
brew install --cask stella
brew install openjdk python make
```

Install Ghidra from [ghidra-sre.org](https://ghidra-sre.org/) or point
`GHIDRA_HOME` at your unpacked Ghidra directory.

1. Install [VS Code](https://code.visualstudio.com/).
2. Verify the tools:

```bash
stella --help
java -version
python3 --version
make --version
```

Full setup instructions: [Preamble 0 - Setup](CHAPTERS/preamble-00-setup.md).

<br>

# The reference ROM
Every chapter is tied to one 4,096-byte binary:

```text
roms/SimpleInvaders.bin
size:   4096 bytes
sha256: 8e9f65276e591cc68570c9be9507d5fc94c0f302c03bdcaf842aa7331eb8f4ce
```

`tools/patch_rom.py` refuses to patch any other file. The recovered symbol
file `roms/SimpleInvaders.sym` gives Stella's debugger the book's names.

<br>

# Datasheets & References

The companion Atari Development repository includes the core references
needed for 2600 work in `ATARI Manuals & Notes/`:

- **Stella Programmer's Guide** (Steve Wright, 1979; reconstructed 1993)
- **2600 TIA Manual (Confidential)**
- **TIA Hardware Notes** (Andrew Towers, 2003)
- **6502 (65xx) Microprocessor Instant Reference Card**
- **6502 Assembly Language Programming** (Lance A. Leventhal, 1979)
- **Atari 2600/2600A Field Service Manual** (1983)
- **The Impact of Determinism on Learning Atari 2600 Games** (Hausknecht & Stone)

Ghidra: https://ghidra-sre.org/ - Stella: https://stella-emu.github.io/

The book's citation mapping is in [CHAPTERS/sources.md](CHAPTERS/sources.md).

<br>

# Syllabus

## Preambles - Hacking Foundations

### Setup - Install Ghidra, Stella, and Python
Installs and verifies Ghidra, Java, Stella, Python, and Make, confirms the reference ROM hash, and runs the first verification.

-> Click [HERE](CHAPTERS/preamble-00-setup.md) to read the preamble.

### Preamble 1 - What Is an Atari 2600?
Reviews the three chips, the 8K address space, the 262-line frame, and why a 4K 2600 ROM is a tractable reverse-engineering target.

-> Click [HERE](CHAPTERS/preamble-01-what-is-a-2600.md) to read the preamble.

### Preamble 2 - The 6507
Reads 6502 machine code as a disassembler presents it: registers, flags, relocatable instruction fields, the stack, and the undocumented LXA in CLEAN_START.

-> Click [HERE](CHAPTERS/preamble-02-the-6507.md) to read the preamble.

### Preamble 3 - The TIA and RIOT
Maps the hardware registers that appear in SimpleInvaders' disassembly and explains the read/write aliasing at $0C and $0D.

-> Click [HERE](CHAPTERS/preamble-03-the-tia-and-riot.md) to read the preamble.

### Preamble 4 - The ROM Image
Treats the 4K file as an address space: file offsets, reset vectors, hashing, expected bytes, and reproducible patches.

-> Click [HERE](CHAPTERS/preamble-04-the-rom-image.md) to read the preamble.

### Preamble 5 - Ghidra
Imports the raw binary as 6502 at $F000, creates memory blocks, disassembles from the reset vector, names routines and variables, and runs the headless recovery.

-> Click [HERE](CHAPTERS/preamble-05-ghidra.md) to read the preamble.

### Preamble 6 - Stella
Uses the debugger's breakpoints, watchpoints, stepping, and recovered symbols to test static claims against the live machine.

-> Click [HERE](CHAPTERS/preamble-06-stella.md) to read the preamble.

### Preamble 7 - The Reverse-Engineering Method
Turns hypotheses into recorded evidence: static evidence ranks, dynamic proof, finding cards, and the rule of side effects.

-> Click [HERE](CHAPTERS/preamble-07-reverse-engineering-method.md) to read the preamble.

### Preamble 8 - Patching Discipline
Covers NOP erasure, immediate changes, branch neutralization, same-length edits, expected-byte checks, and patch distribution.

-> Click [HERE](CHAPTERS/preamble-08-patching-discipline.md) to read the preamble.

### Preamble 9 - The Tools of the Book
Tours the repository, the Ghidra exports, the patch engine, the examples, and the verification script.

-> Click [HERE](CHAPTERS/preamble-09-tools-of-the-book.md) to read the preamble.

<br>

## Part 1 - Recovering SimpleInvaders

### Chapter 1 - First Look at the ROM
Hashes the image, reads the reset vector at $FFFC, divides the 4K into code, data, free space, and vectors, and imports it into Ghidra.

-> Click [HERE](CHAPTERS/chapter-01-first-look.md) to read the chapter.

### Chapter 2 - The Frame
Recovers Start, NextFrame, VerticalBlank, VisibleFrame, and UpdateGame from the reset vector and the frame's timer and sync patterns.

-> Click [HERE](CHAPTERS/chapter-02-the-frame.md) to read the chapter.

### Chapter 3 - Naming the Routines
Turns JSR targets into all 28 functions and earns each name from register access, constants, data destinations, and call structure.

-> Click [HERE](CHAPTERS/chapter-03-naming-the-routines.md) to read the chapter.

### Chapter 4 - The RAM Map
Maps every variable in $80-$F4 by its readers and writers, proves the absent PrevX variable, and checks the stack budget at $F5-$FF.

-> Click [HERE](CHAPTERS/chapter-04-the-ram-map.md) to read the chapter.

### Chapter 5 - The Code/Data Boundary
Separates code from data at $F6FC and identifies Digits, sprites, the 84 enemy records, EnemyDXTable, the level table, padding, and free ROM.

-> Click [HERE](CHAPTERS/chapter-05-the-code-data-boundary.md) to read the chapter.

### Chapter 6 - The Player Path
Reads ReadInput, UpdatePlayer, UpdateFire, UpdateShot, and CheckEnemyHit, including the distance tests and the BCD score add.

-> Click [HERE](CHAPTERS/chapter-06-the-player-path.md) to read the chapter.

### Chapter 7 - The Enemy and Game State Path
Reads UpdateGame, UpdateRandom, SpawnEnemy, UpdateBomb, HitPlayer, UpdateEnemies, UpdateSound, and GameOverInput.

-> Click [HERE](CHAPTERS/chapter-07-the-enemy-and-game-state-path.md) to read the chapter.

### Chapter 8 - The Screen Path
Reads VerticalBlank, SelectSprites, PrepareHud, SetObjectXPos, VisibleFrame, and DrawHudLine to connect state to picture.

-> Click [HERE](CHAPTERS/chapter-08-the-screen-path.md) to read the chapter.

### Chapter 9 - The Recovered Analysis
Reproduces the entire recovery from the command line, exports the three analysis files, builds the Stella symbol file, and closes with a completeness checklist.

-> Click [HERE](CHAPTERS/chapter-09-the-recovered-analysis.md) to read the chapter.

<br>

## Part 2 - Hacking SimpleInvaders

### Chapter 10 - Hack 01: Infinite Lives
NOPs DEC Lives in HitPlayer and proves in Stella that lives never drop and game over never arrives.

-> Click [HERE](CHAPTERS/chapter-10-hack-01-infinite-lives.md) to read the chapter.

### Chapter 11 - Hack 02: Invincible
NOPs the JSR HitPlayer in UpdateBomb so bombs pass through the ship with no explosion or life loss.

-> Click [HERE](CHAPTERS/chapter-11-hack-02-invincible.md) to read the chapter.

### Chapter 12 - Hack 03: One-Life Run
Changes the starting lives immediate from 3 to 1 and checks the HUD lives table bounds.

-> Click [HERE](CHAPTERS/chapter-12-hack-03-one-life-run.md) to read the chapter.

### Chapter 13 - Hack 04: Auto-Fire
NOPs the fire-button BEQ in UpdateFire so the ship fires whenever the shot slot is free.

-> Click [HERE](CHAPTERS/chapter-13-hack-04-auto-fire.md) to read the chapter.

### Chapter 14 - Hack 05: Laser Shield
NOPs both UpdateFire gates to pin the shot near the ship as a persistent laser barrier.

-> Click [HERE](CHAPTERS/chapter-14-hack-05-laser-shield.md) to read the chapter.

### Chapter 15 - Hack 06: Hyper Shot
Changes the shot step to 8 rows per frame and adjusts the top-row guard from 3 to 8.

-> Click [HERE](CHAPTERS/chapter-15-hack-06-hyper-shot.md) to read the chapter.

### Chapter 16 - Hack 07: Sniper Shot
Widens CheckEnemyHit's horizontal tolerance from 10 pixels to 255 while keeping the vertical window.

-> Click [HERE](CHAPTERS/chapter-16-hack-07-sniper-shot.md) to read the chapter.

### Chapter 17 - Hack 08: Score x10
Changes the BCD add immediate from 1 to $10 so each kill awards ten points.

-> Click [HERE](CHAPTERS/chapter-17-hack-08-score-x10.md) to read the chapter.

### Chapter 18 - Hack 09: Frozen Enemies
NOPs the JSR UpdateEnemies call in UpdateGame so enemies never move or drop bombs.

-> Click [HERE](CHAPTERS/chapter-18-hack-09-frozen-enemies.md) to read the chapter.

### Chapter 19 - Hack 10: No Bombs
NOPs the STA BombY and the drop-sound call in UpdateEnemies_DropBomb so enemies never release bombs.

-> Click [HERE](CHAPTERS/chapter-19-hack-10-no-bombs.md) to read the chapter.

### Chapter 20 - Hack 11: Blue Ship
Edits the PlayerShip color byte from gold $1E to blue $8E in the 9-byte sprite record.

-> Click [HERE](CHAPTERS/chapter-20-hack-11-blue-ship.md) to read the chapter.

### Chapter 21 - Hack 12: Neon Arena
Replaces the 22-byte PlayfieldData level table with a blue background, cyan line, green grid, and orange ground.

-> Click [HERE](CHAPTERS/chapter-21-hack-12-neon-arena.md) to read the chapter.

### Chapter 22 - Capstone: The Deluxe Edition
Composes six hacks into the Deluxe ROM, rebuilds all thirteen ROMs from the reference hash, and runs the full verification.

-> Click [HERE](CHAPTERS/chapter-22-capstone-deluxe.md) to read the chapter.

<br>

# Appendices

- [Appendix 01 - Ghidra Reference](CHAPTERS/appendix-01-ghidra-reference.md)
- [Appendix 02 - Stella Reference](CHAPTERS/appendix-02-stella-reference.md)
- [Appendix 03 - The Function Map](CHAPTERS/appendix-03-function-map.md)
- [Appendix 04 - The RAM Map](CHAPTERS/appendix-04-ram-map.md)
- [Appendix 05 - The Data Map](CHAPTERS/appendix-05-data-map.md)
- [Appendix 06 - Undocumented Opcodes](CHAPTERS/appendix-06-undocumented-opcodes.md)
- [Appendix 07 - Patch Reference](CHAPTERS/appendix-07-patch-reference.md)
- [Appendix 08 - Opcode Cheat Sheet](CHAPTERS/appendix-08-opcode-cheat-sheet.md)
- [Appendix 09 - Glossary](CHAPTERS/appendix-09-glossary.md)
- [Appendix 10 - Sources](CHAPTERS/appendix-10-sources.md)
- [Appendix 11 - Troubleshooting](CHAPTERS/appendix-11-troubleshooting.md)

<br>

# Companion Material

- `roms/SimpleInvaders.bin` - the reference ROM
- `roms/SimpleInvaders.sym` - recovered symbols for Stella
- `ghidra/scripts/Atari2600Recover.java` - headless recovery script
- `ghidra/symbols/SimpleInvaders.labels.txt` - recovered label map
- `ghidra/analysis/` - exported listing, functions, symbols, data map
- `tools/patch_rom.py` - named, checked patch engine
- `CHAPTERS/examples/ch10..ch22/` - one buildable hack per hack chapter
- `CHAPTERS/final-hacks/` - the Deluxe capstone and full hack table
- `hacks/` - built patched ROMs and symbol files
- `CHAPTERS/verify.sh` - book, example, and hack verification

<br>

# Credits

SimpleInvaders - Kevin Thomas's Atari 2600 game, written in DASM
assembly, released under the MIT license with the companion Atari
Development repository. All credit for the game design and code belongs
to its author.

The book's hardware facts trace to the references in
[CHAPTERS/sources.md](CHAPTERS/sources.md).

<br>

# License
[MIT](LICENSE)
