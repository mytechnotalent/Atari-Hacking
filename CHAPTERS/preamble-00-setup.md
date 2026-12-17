# Preamble 0 - Setup

> **Before you start:** nothing. This is the first chapter.
>
> **Goal:** install and verify the tools, confirm the reference ROM, and run
> the book's first verification.

## What you'll build

Nothing yet. You will verify that Ghidra, Stella, Java, Python, and the
repository tools are ready. The first buildable hack arrives in Chapter 10,
and every hack before then is an analysis exercise in Ghidra and Stella.

## The tools

| Tool | Version tested | What it does |
|------|----------------|--------------|
| **Ghidra** | 12.1.4 PUBLIC | Static analysis: import, disassemble, label, cross-reference |
| **Java** | 21 | Runs Ghidra and its headless analyzer |
| **Stella** | 7.0 | Runs the ROM and its debugger shows the live machine |
| **Python** | 3.10+ | Runs the patch tool and verification scripts |
| **Make** | GNU Make | Runs each example's Makefile |
| **DASM** | optional | Rebuilds the original source; not needed to hack the ROM |

A text editor is useful. VS Code is recommended, but any editor works.

## Install

### macOS

```sh
brew install --cask stella
brew install openjdk python make
```

Install Ghidra from [ghidra-sre.org](https://ghidra-sre.org/) or with
Homebrew if your tap provides it. This book was developed with Ghidra
12.1.4 at `/Applications/ghidra_12.1.4_PUBLIC`. Any Ghidra 11 or 12 release
with the 6502 processor module works.

### Linux

Install Stella, Java 21, Python 3, and Make with your distribution's package
manager, and unpack Ghidra from [ghidra-sre.org](https://ghidra-sre.org/).
Set `GHIDRA_HOME` to the unpacked directory.

### Windows

Use WSL2 and follow the Linux instructions. Stella also has a native
Windows build, and Ghidra runs on Windows, but the book's helper scripts
use `sh` and Python from a terminal.

## Verify the tools

```sh
stella --help
java -version
python3 --version
make --version
```

For Ghidra headless on macOS:

```sh
/Applications/ghidra_12.1.4_PUBLIC/support/analyzeHeadless
```

It should print its usage. If your path differs, set `GHIDRA_HOME` or
`GHIDRA_ANALYZE` when running `ghidra/recover.sh`.

## The repository

```
Atari-Hacking/
|-- README.md
|-- roms/
|   |-- SimpleInvaders.bin     the reference 4K ROM
|   `-- SimpleInvaders.sym     recovered symbols for Stella
|-- ghidra/
|   |-- scripts/Atari2600Recover.java
|   |-- symbols/SimpleInvaders.labels.txt
|   |-- analysis/              exported listings and maps
|   `-- recover.sh             rebuild the project and exports
|-- tools/
|   |-- patch_rom.py           named, checked byte patches
|   `-- check_book.py          book source checks
|-- CHAPTERS/
|   |-- examples/ch10..ch22/   one buildable hack per chapter
|   |-- final-hacks/           the complete hack set
|   `-- verify.sh              builds every example
`-- hacks/                     built patched ROMs
```

## Confirm the reference ROM

The whole book depends on one exact 4,096-byte file. Check its hash:

```sh
cd Atari-Hacking
shasum -a 256 roms/SimpleInvaders.bin
```

On Linux use `sha256sum` instead of `shasum -a 256`. The answer must be:

```text
8e9f65276e591cc68570c9be9507d5fc94c0f302c03bdcaf842aa7331eb8f4ce
```

If the hash differs, stop. Every address in the book belongs to that exact
binary.

## Run the ROM in Stella

```sh
stella roms/SimpleInvaders.bin
```

Press the backtick key (`` ` ``) to open Stella's debugger. Press it again
to return to the game. The rest of the debugger is introduced in
[Preamble 6 - Stella](preamble-06-stella.md).

## Build every hack example

```sh
cd CHAPTERS
./verify.sh
```

The script checks the book sources, builds every example ROM from the
reference ROM, and rebuilds the complete set in `../hacks/`. It stops at the
first failure.

## Legal and ethical note

SimpleInvaders is the book's own game, released under the MIT license in
the Atari-Development repository, so it is a safe subject for study and
modification. When you practice on other cartridges, only modify ROMs you
are legally entitled to use, and follow the law where you live. Reverse
engineering for learning, interoperability, and preservation is the spirit
of this book.

## Checkpoint

1. `stella --version` prints Stella 7.0 or later.
2. `java -version` prints Java 21 or later.
3. Ghidra's `analyzeHeadless` prints its usage.
4. `roms/SimpleInvaders.bin` matches the SHA-256 above.
5. Stella opens the ROM and the backtick key opens the debugger.

## Exercises

1. Unzip Ghidra into a directory you can find quickly; note the path to
   `support/analyzeHeadless`.
2. Run `xxd -l 32 roms/SimpleInvaders.bin` and write down the first eight
   bytes.
3. Open the ROM in Stella and let the start screen appear. Do not press
   fire yet.

## Next

[Preamble 1 - What Is an Atari 2600?](preamble-01-what-is-a-2600.md)
