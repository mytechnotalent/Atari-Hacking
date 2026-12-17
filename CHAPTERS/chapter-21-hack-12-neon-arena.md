# Chapter 21 - Hack 12: Neon Arena

> **Before you start:** [Chapter 20 - Hack 11: Blue Ship](chapter-20-hack-11-blue-ship.md)
>
> **Goal:** edit the level table to build a new arena with a blue
> background, a cyan line, a green grid, and an orange ground.

## What you'll build

A ROM whose playfield and background use a custom 22-byte level table.
The game's logic, HUD, sprites, and timing are untouched; the arena
looks completely different.

Example: [`examples/ch21/`](examples/ch21/).
Built ROM: `hacks/SimpleInvaders-neon-arena.bin`.

## The finding

From Chapter 5, the level pointer pair is:

```text
FA88  LevelPtrLo = 00
FA89  LevelPtrHi = FB   -> pointer $FB00
```

`BuildPlayfield` reads the pointer with `Level` as the index (0 in this
game), copies the header byte into `BackgroundColor`, and then reads
five-byte records into the six-element `Band*` arrays until a zero length
byte stops the loop:

```text
F08D  LDX Level
F08F  LDA LevelPtrLo,X
F092  STA PfPtr
F094  LDA LevelPtrHi,X
F097  STA PfPtr+1
F099  LDY #0x0
F09B  LDA (PfPtr),Y       ; header -> BackgroundColor
F09D  STA BackgroundColor
F0A0  INY
F0A1  LDX #0x0
F0A2  LDA (PfPtr),Y       ; length byte; 0 terminates
F0A4  BEQ BuildPlayfield_Done
F0A6  STA BandLen,X
...
```

The shipped `PlayfieldData` at `$FB00` is 22 bytes:

```text
FB00  00                     header: background color (black)
FB01  49 00 00 00 00         73 rows: 00 / 00 / 00, color 00
FB06  02 00 18 24 32          2 rows: 00 / 18 / 24, color 32
FB0B  02 F0 FF FF C8          2 rows: F0 / FF / FF, color C8
FB10  04 F0 FF FF 00          4 rows: F0 / FF / FF, color 00
FB15  00                     terminator
```

Record layout: `length, PF0, PF1, PF2, COLUPF`. Row counts must sum to
81 (`$51`), because `VisibleFrame` runs its kernel from `Row = 0` to
`Row = $51` and advances through the band arrays. The shipped sum is
`73 + 2 + 2 + 4 = 81`. There is room for up to six bands; the shipped
level uses four and a terminator.

## The new level

We keep the same 22-byte footprint, four bands, and 81-row total:

| Record | Bytes | Meaning |
|--------|-------|---------|
| header | `86` | hue 8 blue, luminance 6: dark blue background |
| band 1 | `37 00 00 00 00` | 55 rows (`$37`) of empty sky |
| band 2 | `02 00 FF FF 9E` | 2 rows of full-width cyan (`$9E`) line |
| band 3 | `14 F0 81 81 C8` | 20 rows (`$14`) of green (`$C8`) grid: `PF0=F0`, `PF1=81`, `PF2=81` |
| band 4 | `04 F0 FF FF 3E` | 4 rows of full-width bright orange (`$3E`) ground |
| terminator | `00` | end of band list |

Row check: `55 + 2 + 20 + 4 = 81`.

Color check with the palette encoding:

- `$86`: hue 8 (blue), low nibble 6 -> luminance bits `011` (level 6).
- `$9E`: hue 9 (blue-cyan), low nibble `E` -> luminance level 14.
- `$C8`: hue 12 (green), low nibble 8 -> luminance level 8.
- `$3E`: hue 3 (orange), low nibble `E` -> luminance level 14.

The header is copied to `COLUBK` during `VerticalBlank` and again at the
start of `VisibleFrame`, so the whole background becomes dark blue. The
bands are copied into `BandPF0/1/2` and `BandCPF`; the kernel switches
patterns and `COLUPF` per band as `Row` crosses each length.

## The edit

One edit of 22 bytes at `$FB00` (file offset `$0B00`):

```text
Old: 00 49 00 00 00 00 02 00 18 24 32 02 F0 FF FF C8 04 F0 FF FF 00 00
New: 86 37 00 00 00 00 02 00 FF FF 9E 14 F0 81 81 C8 04 F0 FF FF 3E 00
```

| Field | Value |
|-------|-------|
| Address | `$FB00-$FB15` |
| File offset | `$0B00-$0B15` |
| Length | 22 bytes |
| Old bytes | original level table |
| New bytes | Neon Arena level table |

## Apply it

```sh
cd CHAPTERS/examples/ch21
make
```

or:

```sh
python3 tools/patch_rom.py apply neon-arena \
    roms/SimpleInvaders.bin /tmp/SimpleInvaders-neon.bin
```

Expected change:

```text
offset 0B00: 00 49 ... 00 00 -> 86 37 ... 3E 00
```

## Test it in Stella

```sh
stella hacks/SimpleInvaders-neon-arena.bin
```

Start a game and observe the screen:

- The background is dark blue.
- A bright cyan horizontal line crosses the arena after 55 empty rows.
- Below it is a 20-row green grid pattern formed by repeating
  `PF0=F0`, `PF1=81`, `PF2=81` on every row.
- The bottom four rows are bright orange ground.

Set a breakpoint on `BuildPlayfield` and step through the copy:

```text
break BuildPlayfield
run
```

After the call, inspect the `Band*` arrays in the debugger (or watch
`BackgroundColor`): `BackgroundColor` becomes `$86`, `BandLen[0]` is
`$37` (55), `BandLen[1]` is `2`, `BandLen[2]` is `$14` (20),
`BandLen[3]` is `4`, and their pattern and color arrays match the table
above.

During `VisibleFrame`, break on `BandIndex` changes and watch `Row`
cross 55, 57, and 77; each boundary triggers the staged `NextPF*`
load. The kernel still runs 81 rows in two-line rhythm, so the frame
stays 262 scanlines.

## Why it is safe

The table is the same 22 bytes long and stays at `$FB00`; the pointer
pair at `$FA88`/`$FA89` is untouched (`$00/$FB`). `BuildPlayfield` fills
at most six bands and zero-terminates the arrays; four bands fit. The
lengths sum to 81, so `RowsToBand` never underflows or overruns the
terminated arrays. No code or variable address changes. The only risk in
a level edit is row-sum or band-count errors, so the book's patcher
checks every one of the 22 expected bytes and the exercises ask you to
verify the row sum before launching.

## Checkpoint

1. Where is the level pointer, and what address does it point to?
2. What is the format of a band record?
3. Why must the band lengths sum to 81?
4. What are the four new colors and their hues?
5. Why does the header byte change the entire background?

## What you learned

| Concept | Evidence |
|---------|----------|
| Pointer table | `LevelPtrLo`/`Hi` at `$FA88`/`$FA89` -> `$FB00` |
| Band records | 5 bytes: length, PF0, PF1, PF2, color |
| Terminator | zero length ends `BuildPlayfield` |
| Whole-table patch | one 22-byte edit with checked old bytes |

## Exercises

1. Design a second arena with four bands whose lengths sum to 81; write
   the 22 bytes and explain each color byte.
2. Change the background header back to `$00` and keep the new bands;
   describe the visual result.
3. Use the free ROM at `$FB16` to add a fifth band: copy the table to
   `$FB16`, update `LevelPtrLo`/`Hi` at `$FA88`/`$FA89` to point there,
   and add a record. What else must stay in order?
4. Break on `VisibleFrame` at a band boundary and watch `WriteBand` and
   the `NextPF*` bytes.
5. What happens if the band lengths sum to 80 instead of 81? Try it on a
   scratch copy and explain the kernel failure from the code.

## Next

[Chapter 22 - Capstone: The Deluxe Edition](chapter-22-capstone-deluxe.md)
