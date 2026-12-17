# Preamble 1 - What Is an Atari 2600?

> **Before you start:** [Preamble 0 - Setup](preamble-00-setup.md)
>
> **Goal:** know the three chips and the address space well enough to read a
> disassembly without guessing.

## The three chips

The Atari 2600 has no operating system, no BIOS, and no frame buffer. Three
chips do all the work:

| Chip | Job in the game |
|------|-----------------|
| **6507 CPU** | Runs the program. It is a 6502 in a 28-pin package with fewer address pins. |
| **6532 RIOT** | 128 bytes of RAM, the interval timer, and the two joystick ports. |
| **TIA** | Draws the picture and makes the sound. The CPU writes its registers every scanline. |

The cartridge holds only the program and its data. At power-on the 6507
reads the reset vector from the top of the cartridge and starts executing.
There is no hidden boot code to reverse before the game begins.
`[Stella]` `[FSM 1983]`

## The 8K address space

The 6507 can address 8K, divided into four 2K windows that mirror across the
13 address lines:

| CPU address | What lives there |
|-------------|------------------|
| `$0000-$003F` | TIA registers (write and read ports share addresses) |
| `$0080-$00FF` | RIOT RAM: 128 bytes, shared with the stack page |
| `$0280-$029F` | RIOT I/O ports and timer |
| `$F000-$FFFF` | The 4K cartridge window |

SimpleInvaders uses the standard 4K layout: code starts at `$F000`, RAM is
used from `$80` upward for variables, and the stack lives at the top of the
same 128 bytes, growing down from `$FF`. `[Stella]` `[TIA Notes]`

## The TIA in one paragraph

The TIA has no memory. It has registers the CPU writes (colors, playfield
patterns, player graphics, positions, sound) and registers the CPU reads
(input and collision). The television beam sweeps left to right, top to
bottom. Because the TIA has no frame buffer, the game must write the right
register on the right scanline at the right cycle. A write that is late by
one line changes the picture. `WSYNC` halts the CPU until the start of the
next scanline, which is the timekeeper every 2600 kernel is built on.
`[Stella]` `[TIA]`

## The frame

One NTSC frame is 262 scanlines:

```text
 3  VSYNC
37  VBLANK
192 visible picture
30  overscan
---
262 scanlines total
```

SimpleInvaders splits its work across the frame:

- **VerticalBlank**: prepare sprites, colors, HUD tables, and object X
  positions.
- **VisibleFrame**: draw the HUD and the playfield/sprite kernel.
- **UpdateGame**: read input, move everything, resolve shots and bombs,
  and advance the sounds.

The loop then jumps back and repeats forever. `[Stella]`

## Why this matters for hacking

A 2600 ROM is tiny and explicit. Every byte is either:

1. an instruction the CPU executes,
2. a byte of a data table or sprite,
3. part of a vector, or
4. unused fill.

There are no compressed assets, no shared libraries, and no runtime loader.
When you locate the instruction that decrements `Lives`, you have found the
whole lives mechanic. Reverse engineering a 2600 ROM is mostly the craft of
separating those four kinds of bytes and proving what each one does.

## The reference game

SimpleInvaders, the game built in the companion book *Atari Development*,
is a complete 4K cartridge. The companion book writes it forward with DASM;
this book starts from the finished 4,096-byte binary and recovers the same
design from the machine code. We use the source only as a final check, the
way a crossword solver checks the answer key after finishing the puzzle.

## Checkpoint

1. Name the three chips and one job of each.
2. What CPU addresses hold RAM, the TIA, and the cartridge?
3. Why does a 2600 game have to time its register writes?
4. What are the four regions of a 262-line frame?
5. How big is the cartridge window?

## Exercises

1. Open `roms/SimpleInvaders.bin` in a hex viewer and find bytes `00 F0`
   near the end. What are they?
2. In Stella's debugger, run a frame and notice how the picture changes as
   the game moves from blank to playfield.
3. Write the memory map from memory, then check it above.

## Next

[Preamble 2 - The 6507](preamble-02-the-6507.md)
