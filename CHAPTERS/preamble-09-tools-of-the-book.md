# Preamble 9 - The Tools of the Book

> **Before you start:** [Preamble 8 - Patching Discipline](preamble-08-patching-discipline.md)
>
> **Goal:** know where everything lives and how to rebuild every artifact.

## The two kinds of work

This book has two halves that meet in the middle:

- **Analysis** (Preambles 0-9, Chapters 1-9): recover the code, data,
  variables, and routines. The artifacts are Ghidra listings, maps, and
  the recovered symbol file.
- **Hacking** (Chapters 10-22): turn findings into byte patches and
  patched ROMs. The artifacts are `hacks/*.bin`, each chapter's example
  directory, and `CHAPTERS/final-hacks/`.

## Directory guide

| Path | What it is |
|------|------------|
| `roms/SimpleInvaders.bin` | the untouched reference ROM |
| `roms/SimpleInvaders.sym` | recovered symbols for Stella |
| `ghidra/symbols/SimpleInvaders.labels.txt` | the recovered label map |
| `ghidra/scripts/Atari2600Recover.java` | headless import/disassembly/export script |
| `ghidra/analysis/ghidra-listing.txt` | symbolic disassembly of 874 instructions plus LXA |
| `ghidra/analysis/ghidra-functions.txt` | the 28 functions with address and size |
| `ghidra/analysis/ghidra-symbols.txt` | symbol table dump |
| `ghidra/analysis/data-map.txt` | table boundaries and formats |
| `tools/patch_rom.py` | named patch engine and `build-all` |
| `tools/check_book.py` | ASCII and structure checks on the book |
| `CHAPTERS/examples/ch10..ch22/` | one buildable hack per hack chapter |
| `CHAPTERS/final-hacks/` | the complete set and final verification |
| `hacks/` | generated patched ROMs and `.sym` files |
| `CHAPTERS/verify.sh` | book check, examples build, hacks build |

## The commands you will repeat

Rebuild the analysis:

```sh
./ghidra/recover.sh
```

List and inspect patches:

```sh
python3 tools/patch_rom.py list
python3 tools/patch_rom.py info sniper-shot
```

Build a hack:

```sh
python3 tools/patch_rom.py apply sniper-shot roms/SimpleInvaders.bin /tmp/sniper.bin
```

Build from a chapter example:

```sh
cd CHAPTERS/examples/ch16
make
stella SimpleInvaders.bin
```

Build every hack into `hacks/`:

```sh
python3 tools/patch_rom.py build-all roms/SimpleInvaders.bin hacks
```

Run all checks:

```sh
cd CHAPTERS
./verify.sh
```

## How the book is organized

- **Preambles** give you the hardware, tools, and method.
- **Chapters 1-9** recover the whole game from the binary.
- **Chapters 10-22** are the hacks. Each has a target, a finding, an edit,
  a verification, and exercises.
- **Appendices** are the quick references: Ghidra, Stella, function map,
  RAM map, data map, opcode sheet, patch reference, glossary, sources,
  troubleshooting.

Each chapter ends with a **Checkpoint**, **What you learned** (or a
summary of evidence), and **Exercises**. If a checkpoint question is not
answerable from the chapter, that is a bug in the chapter; mark it.

## Checkpoint

1. Which file holds the reference ROM, and what is its hash?
2. Which command rebuilds the Ghidra project and the analysis exports?
3. Where is the buildable example for the Sniper Shot hack?
4. Which command builds every hack into `hacks/`?
5. Which script checks ASCII and chapter structure?

## Exercises

1. Run `python3 tools/patch_rom.py list` and count the patches and
   composites.
2. Run `cd CHAPTERS && ./verify.sh` and write down how many example ROMs
   were built.
3. Open `hacks/SimpleInvaders-deluxe.bin` in Stella and play one wave.
4. Find the line in `ghidra/analysis/ghidra-functions.txt` for
   `UpdateEnemies`; write down its address and byte size.

## Next

[Chapter 1 - First Look at the ROM](chapter-01-first-look.md)
