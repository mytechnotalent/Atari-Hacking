# Preamble 5 - Ghidra

> **Before you start:** [Preamble 4 - The ROM Image](preamble-04-the-rom-image.md)
>
> **Goal:** import the ROM into Ghidra, disassemble it as 6502, name what
> you find, and export the result from the command line.

## Why Ghidra for a 4K ROM

A 4K 2600 cartridge is small enough to read in a hex editor, but not small
enough to read comfortably. Ghidra adds the four things a hex dump lacks:

1. **A disassembler** that follows the CPU's control flow from the reset
   vector.
2. **A symbol table** so `STA $0082` can become `STA Lives`.
3. **Cross-references** so you can ask who calls a routine or who reads a
   variable.
4. **A project database** that remembers your names, comments, and
   function boundaries between sessions.

Ghidra is not a 2600 emulator and does not know the TIA's timing. It gives
you the static map; Stella gives you the live proof.

## Import the raw binary

1. Start Ghidra and create a non-shared project, for example
   `AtariHacking`.
2. Choose **File > Import File** and select `roms/SimpleInvaders.bin`.
3. Set **Format** to `Raw Binary`.
4. Set **Language** to `6502:LE:16:default`.
5. Set **Base Address** to `0xf000`.
6. Click **Options** and leave the block name or set it to `ROM`.
7. Accept the import dialog.

Ghidra now holds one memory block from `$F000` to `$FFFF`. The bytes are in
place but almost nothing is disassembled yet: a raw binary has no entry
points.

## Make the address space readable

A 4K import only defines the cartridge. The game also touches RAM, TIA,
and RIOT addresses, so create three uninitialized blocks:

| Block | Start | Length |
|-------|-------|--------|
| `TIA` | `0x0000` | `0x40` |
| `RAM` | `0x0080` | `0x80` |
| `RIOT` | `0x0280` | `0x20` |

Use **Program > Memory Map** or the Memory Map window. Uninitialized
blocks let you place labels at `$0082` (`Lives`) or `$0002` (`WSYNC`) so
operands render as names instead of bare numbers.

## Disassemble from the reset vector

Read the word at `$FFFC`; it is `$F000`. Put the cursor on `$F000`, press
`D`, and Ghidra disassembles one instruction. There are three ways to
disassemble the rest:

- **Manual**: follow `JSR`, `JMP`, and branches, pressing `D` at each
  target, and create functions with `F`.
- **Analyzer**: add the entry point and let auto-analysis follow flow.
- **Script**: for a repeatable book, use the provided headless recovery.

Ghidra's stock 6502 language stops at `$F002` because `$AB` is the
undocumented `LXA #$00` instruction used by `CLEAN_START`. The script
skips those two bytes and continues at `$F004`; in the GUI you can do the
same with **Disassemble** at `$F004` and create the `Start` function body
across the gap.

## Name things as you learn them

The workflow that turns a disassembly into a map:

1. **Create a function** at every `JSR` target (`F`).
2. **Name the function** (`L`) from what it does: writes `COLUP0` and
   `RESP0`, reads `INPT4`, runs a shift-and-XOR loop.
3. **Name variables** from how they are used: a byte compared with `#3`
   and decremented in a routine called on a bomb hit is a life counter.
4. **Add comments** at the entry point: inputs, outputs, and side effects.
5. **Follow references**: right-click a label and use **References >
   Show References to** to see every reader and writer.

Do not worry about naming everything at once. Name the routines you can
prove, leave the others as `FUN_xxxx`, and let the call graph pull you
forward.

## The decompiler and its limits

Ghidra's decompiler can render a 6502 routine as C-like pseudocode. Treat
it as a sketch, not truth. On the 2600:

- memory-mapped TIA writes look like ordinary memory stores;
- `WSYNC` has no visible effect in C;
- decimal mode (`SED`/`CLD`) is not modeled as BCD arithmetic;
- self-contained routines with no stack frame look artificial.

Read the disassembly for timing and hardware effects; use decompiler
output only to see loop shape and branch structure.

## The headless recovery

The repository ships a Java script and a recovered label file:

```text
ghidra/scripts/Atari2600Recover.java
ghidra/symbols/SimpleInvaders.labels.txt
ghidra/recover.sh
```

From the repository root:

```sh
./ghidra/recover.sh
```

The script imports the ROM at `$F000`, creates the RAM/TIA/RIOT blocks,
disassembles from the reset vector, creates the 28 functions, applies the
303 recovered labels, and writes:

```text
ghidra/analysis/ghidra-listing.txt
ghidra/analysis/ghidra-functions.txt
ghidra/analysis/ghidra-symbols.txt
```

It also creates a Ghidra project in `ghidra/project/` (ignored by git) that
you can open in the GUI with **File > Open Project**.

## Checkpoint

1. Which Ghidra language ID names the 6502?
2. Why must the base address be `$F000`?
3. Why are RAM/TIA/RIOT blocks created if they have no bytes?
4. What happens at `$F002`, and how does the script recover from it?
5. Name three things the decompiler hides on a 2600 ROM.

## Exercises

1. Run `./ghidra/recover.sh` and confirm it reports 874 instructions, 28
   functions, and 303 labels.
2. Open the generated project in the GUI and go to `$F62F`. Confirm the
   instruction reads `DEC Lives`.
3. Right-click `Lives` and list its references. Which routines read or
   write it?
4. Add a comment at `HitPlayer` describing its two outputs.

## Next

[Preamble 6 - Stella](preamble-06-stella.md)
