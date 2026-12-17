# Chapter 5 - The Code/Data Boundary

> **Before you start:** [Chapter 4 - The RAM Map](chapter-04-the-ram-map.md)
>
> **Goal:** separate data from code at `$F6FC` and identify every table,
> sprite record, pointer, and pad byte in the cartridge.

## What you'll learn

- why recursive disassembly stops exactly at `$F6FB`;
- how to recognize tables by shape, stride, and callers;
- the complete data map of SimpleInvaders;
- how the 84 enemy types and the level table are encoded;
- where the free space is for your own data.

## The last instruction

The recovered code ends with `UpdateSound`:

```text
F6F7  a9 00       LDA #0x0
F6F9  85 1a       STA AUDV1
F6FB  60          RTS
```

No `JSR`, `JMP`, or branch in the 1,788-byte code region targets anything
above `$F6FB`. Ghidra's recursive disassembly stops there naturally.
Everything from `$F6FC` to `$FB15` is data. You can confirm the boundary
in the binary: the bytes at `$F6FC` are `07 05 05 05 07 0E ...`, not a
reachable instruction stream.

Data is found by its readers. `PrepareHud` loads `Digits,Y` and
`Times6,X`; `SelectSprites` computes `EnemyShip0 + EnemyType * 9`; the
level reader begins with a pointer pair that holds `$FB00`. Every table
has a caller that proves its shape. `[6502 Card]`

## The data map

| Address | Size | Label | Format |
|---------|-----:|-------|--------|
| `$F6FC` | 60 | `Digits` | 10 records x 6 bytes: 5 pattern bytes + color byte |
| `$F738` | 10 | `Times6` | `0, 6, 12, ... 54` (digit x 6) |
| `$F742` | 16 | `Rev4` | 4-bit reversal of 0..15 |
| `$F752` | 8 | `LivesBars` | 4 pairs: `(PF1 pattern, color)` |
| `$F75A` | 9 | `BlankSprite` | 8 zero rows + color `$00` |
| `$F763` | 9 | `PlayerShip` | ship rows + color `$1E` (gold) |
| `$F76C` | 9 | `PlayerBlast1` | blast frame 1 + color `$0E` |
| `$F775` | 9 | `PlayerBlast2` | blast frame 2 + color `$46` |
| `$F77E` | 4 | `EnemyDXTable` | `$FF, $00, $01, $00` |
| `$F782` | 756 | `EnemyShip0`..`EnemyShip83` | 84 records x 9 bytes |
| `$FA76` | 9 | `EnemyBlast1` | enemy blast frame 1 + color `$0E` |
| `$FA7F` | 9 | `EnemyBlast2` | enemy blast frame 2 + color `$46` |
| `$FA88` | 1 | `LevelPtrLo` | `$00` |
| `$FA89` | 1 | `LevelPtrHi` | `$FB` |
| `$FA8A-$FAFF` | 118 | alignment pad | zero fill |
| `$FB00` | 22 | `PlayfieldData` | background, four band records, terminator |
| `$FB16-$FFFB` | 1,254 | free ROM | `$FF` fill |
| `$FFFC-$FFFF` | 4 | vectors | `$F000, $F000` |

The file `ghidra/analysis/data-map.txt` is a quick reference for this
same table.

## Digits and arithmetic tables: `$F6FC-$F751`

`Digits` is the HUD's font. Each digit consumes six bytes: five row
patterns (3-bit playfield values) and one color byte. The first record is
digit 0:

```text
07 05 05 05 07 0E
```

The digit `1` follows immediately: `02 06 02 02 07 0E`. `PrepareHud`
converts a score digit `d` to a `Digits` offset with `Times6`. The
`Times6` table is exactly six times its index:

```text
00 06 0C 12 18 1E 24 2A 30 36
```

`Rev4` reverses four bits. `PF0` only has four usable bits and the TIA
draws them in reverse order, so the hundreds digit goes through `Rev4`
before it becomes `HudPF0`. The `LivesBars` table holds four `(pattern,
color)` pairs for 0, 1, 2, and 3 lives. Its last two color bytes are
never read in a way that affects the display (the dead load documented
in the companion book), but the pattern bytes are what `PrepareHud`
writes to `HudRPF1`.

Because `LivesBars` has exactly four pattern bytes, a `Lives` value above
3 indexes into `BlankSprite` and the ship sprites. That is a data-bound
lesson you will meet again in the One-Life hack's exercises.

## The 9-byte sprite record

Every sprite record in SimpleInvaders is nine bytes:

```text
+0 .. +7   eight rows of 8-pixel graphics (bit 7 drawn first)
+8         one color byte for COLUP0 or COLUP1
```

The routines prove it:

```text
F1A8  LDY #0x8
F1AA  LDA (PlayerGfxPtr),Y    ; color at offset 8
F1AD  STA PlayerColor
```

The ship record at `$F763` is:

```text
18 3C 7E FF 3C 24 24 18   graphics rows
1E                        gold color byte
```

The enemy selector in `SelectSprites` computes the address with
multiplication by nine:

```text
F1DD  LDY EnemyType
      ; EnemyGfxPtr = EnemyShip0 + EnemyType * 9
      ; using three ASL/ROL pairs then + EnemyType
```

That `9 * type` arithmetic is the signature of the 84-record table. And
where does 84 come from? `SpawnEnemy` compares the type against `$54`:

```text
F4ED  C9 54      CMP #0x54     ; 84 decimal
F4F1  E9 54      SBC #0x54
```

The constants `$54` and the stride `9` prove the 756-byte table.

The enemy records' color bytes run from `$02` to `$CE`:
twelve hues (0, 2 through 12) each at seven luminances (2, 4, ... 14),
84 distinct even color codes. Type 0 has color `$02`, type 6 has `$0E`,
type 7 has `$22`, type 83 has `$CE`. `[TIA]`

`EnemyDXTable` holds the four allowed horizontal directions:
`$FF` (-1), `$00`, `$01`, `$00`. `SpawnEnemy` shifts `Random` right
three times, masks with `#3`, and indexes this table. Two of the four
entries are zero, so an enemy can weave or pause.

## The level pointer and `PlayfieldData`: `$FA88-$FB15`

`BuildPlayfield` starts by reading `LevelPtrLo` and `LevelPtrHi` into
`PfPtr` using `Level` as an index:

```text
F08D  LDX Level
F08F  LDA LevelPtrLo,X
F092  STA PfPtr
F094  LDA LevelPtrHi,X
F097  STA PfPtr+1
```

`Level` is initialized to 0, so the pointer is `$FB00`. The bytes at
`$FB00` are:

```text
FB00: 00
FB01: 49 00 00 00 00
FB06: 02 00 18 24 32
FB0B: 02 F0 FF FF C8
FB10: 04 F0 FF FF 00
FB15: 00
```

`BuildPlayfield` reads the header byte into `BackgroundColor`, then reads
five-byte records until it hits a zero length byte. Each record is:

```text
length, PF0, PF1, PF2, COLUPF
```

The four records are:

| Rows | PF0 | PF1 | PF2 | Color | Meaning |
|-----:|-----|-----|-----|-------|---------|
| 73 | `00` | `00` | `00` | `00` | empty sky |
| 2 | `00` | `18` | `24` | `32` | thin patterned line |
| 2 | `F0` | `FF` | `FF` | `C8` | solid green ground line |
| 4 | `F0` | `FF` | `FF` | `00` | black below-ground rows |

The row counts sum to 81 (`PLAYFIELD_ROWS`). The terminator is the zero
byte at `$FB15`. The header `$00` is black; the piece of code that loaded
it into `COLUBK` (`VisibleFrame` at `$F300`) proves the color's role.
Chapter 21 turns this map into a level-editing hack.

## The padding and free space

Two alignment regions are not tables:

- `$F2A5-$F2FF`: 91 zero bytes before `VisibleFrame` at `$F300`. The
  source used `align $100` so the HUD loop's branch timing is fixed.
- `$FA8A-$FAFF`: 118 zero bytes before `PlayfieldData` at `$FB00`. The
  level table was page-aligned so `BuildPlayfield`'s pointer walk never
  crosses a page.

From `$FB16` to `$FFFB` are 1,254 bytes of `$FF`. In ROM terms this is
free space: the original game ends at `$FB15`, and any data or new code
you add can live above it as long as the vectors at `$FFFC` stay intact.
The book's hacks do not use it, because same-length patches are simpler;
a sequel or a larger hack could.

## Checkpoint

1. Why does recursive disassembly stop at `$F6FB`?
2. What is the stride of a sprite record, and which instruction proves
   it?
3. How many enemy records exist, and which immediate constant proves
   that number?
4. What is the format of a playfield band record?
5. Where is the free ROM, and why is `$FA8A-$FAFF` zero instead of free?

## What you learned

| Table | Shape cue |
|-------|-----------|
| `Digits` | 10 x 6 bytes, loaded with `Times6` |
| `PlayerShip` | 9 bytes, color read at offset 8 |
| `EnemyShip0-83` | 9-byte stride, `CMP #$54` bound |
| `PlayfieldData` | pointer pair, 5-byte records, zero length terminator |
| Free space | contiguous `$FF` up to `$FFFB` |

## Exercises

1. Decode `Digits` digit 7 by hand from the bytes at `$F726`.
2. Compute the address of `EnemyShip42` and verify it against the label
   map: `$F782 + 42 * 9`.
3. Use `xxd` to view `$FA8A-$FAFF` and confirm it is all zero.
4. Find the `Rev4` entry for digit nibble 5 and explain why the table is
   a bit reversal.
5. Design a fifth band record that fits in the free bytes at `$FB16` and
   change the level pointer to build a longer level (optional).

## Next

[Chapter 6 - The Player Path](chapter-06-the-player-path.md)
