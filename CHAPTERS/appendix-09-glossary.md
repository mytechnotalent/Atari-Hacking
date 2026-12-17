# Appendix 09 - Glossary

> **Part of:** the appendices, after [Appendix 08](appendix-08-opcode-cheat-sheet.md).
>
> **Purpose:** the terms used in Atari Hacking, in one alphabetical list.

## A

**Alias** - two hardware registers sharing one CPU address, chosen by
access direction. `$0D` is `PF0` on write and `INPT5` on read.

**Assembler** - a tool that turns source into machine code; DASM is the
2600 assembler used by the companion book.

## B

**BCD** - binary-coded decimal. Each nibble holds one decimal digit;
SimpleInvaders uses it for `Score`/`ScoreHi`.

**Breakpoint** - a debugger stop at an address or symbol. In Stella:
`break HitPlayer`.

**Byte patch** - a checked edit of one or more bytes at a known file
offset. The book's patches record old and new bytes.

## C

**Call graph** - the tree of which routine calls which, recovered from
`JSR` targets.

**Cartridge window** - the 4K address range `$F000-$FFFF` where the ROM
appears to the 6507.

**Chip enable / disable** - TIA bits like `ENAM0`/`ENAM1` that turn a
missile on for a row.

## D

**Data map** - the inventory of tables, sprites, pointers, and padding in
the data region.

**Debugger** - Stella's live inspection window: breakpoints, watches,
stepping, RAM/TIA dumps.

**Disassembly** - machine bytes rendered as instructions and operands.

**Disassembler** - the tool that does that rendering; Ghidra follows
control flow from an entry point.

## E

**Expected bytes** - the original bytes a patch must find before it
writes. A mismatch aborts the patch.

## F

**Frame** - one television picture, 262 scanlines on NTSC.

**Function** - a routine with a single entry point and one or more `RTS`
exits, created in Ghidra at a `JSR` target.

## G

**Ghidra** - the National Security Agency's reverse-engineering suite,
used here as a 6502 disassembler and symbol database.

**Ghidra project** - the saved database holding a program, labels,
functions, comments, and memory blocks.

## H

**Headless analyzer** - `analyzeHeadless`, Ghidra's command-line runner
used to import the ROM and run `Atari2600Recover.java`.

## I

**Illegal opcode** - an undocumented 6507 instruction, such as `LXA`
(`$AB`) in `CLEAN_START`. Ghidra's stock 6502 language does not decode
it.

**Immediate** - an operand byte in the instruction itself, written `#nn`
in DASM and `#0xnn` in Ghidra's listing.

## K

**Kernel** - the scanline-timed drawing loop in `VisibleFrame`.

## L

**Label** - a name attached to an address. Ghidra has label kinds in this
book: `reg`, `var`, `code`, `loc`, `data`.

**LFSR** - linear-feedback shift register; the random generator in
`UpdateRandom`.

## N

**NOP** - no operation (`$EA`). Replacing an unwanted instruction with
the right number of `NOP`s is the basic patch move.

## O

**Offset** - file position in the ROM. `offset = address - $F000`.

## P

**Patch** - a named set of byte edits in `tools/patch_rom.py`. A
**composite** patch applies several leaf patches in order.

**Playfield band** - a five-byte level record: row count, `PF0`, `PF1`,
`PF2`, and `COLUPF` color.

## R

**RAM map** - the inventory of variables in `$80-$F4` and the stack
area `$F5-$FF`.

**Record** - a fixed-size data entry; SimpleInvaders' sprite records are
9 bytes (8 graphics rows plus one color).

**RIOT** - the 6532 chip: 128 bytes of RAM, timer, and joystick ports.

**ROM hack** - a modified ROM image, or the patch that produces it.

## S

**Sprite** - an 8-pixel-wide object drawn by player or missile registers.

**Stack** - page-one memory used by `JSR`/`RTS`; starts at `$FF` and
grows down.

**Symbol file** - `NAME.sym`, the text map of names to addresses that
Stella loads beside `NAME.bin`.

## T

**TIA** - the Television Interface Adapter: registers for playfield,
players, missiles, ball, colors, sound, input, and collisions.

**Timer** - the RIOT interval timer used to frame `VerticalBlank` and
`UpdateGame`; or a RAM countdown such as `SoundTimer`.

## V

**Vertical blank** - the 37 off-screen lines before the visible picture,
used by `VerticalBlank`.

## W

**Watchpoint** - a debugger stop when a variable changes. In Stella:
`watch Lives`.

**WSYNC** - the TIA register that halts the CPU until the next scanline.

## Next

[Appendix 10 - Sources](appendix-10-sources.md)
