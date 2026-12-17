# Chapter 20 - Hack 11: Blue Ship

> **Before you start:** [Chapter 19 - Hack 10: No Bombs](chapter-19-hack-10-no-bombs.md)
>
> **Goal:** make your first data patch: change the player ship color byte
> in its 9-byte sprite record and understand the NTSC color encoding.

## What you'll build

A ROM with a bright blue ship and a matching blue shot instead of the
original gold ship and shot.

Example: [`examples/ch20/`](examples/ch20/).
Built ROM: `hacks/SimpleInvaders-blue-ship.bin`.

## The finding

Every sprite record in the data region is nine bytes: eight rows of
8-pixel graphics followed by one color byte. `PlayerShip` begins at
`$F763`:

```text
F763: 18 3C 7E FF 3C 24 24 18   ; eight ship rows
F76B: 1E                        ; color byte
```

`SelectSprites` reads the color at offset 8 of whichever record
`PlayerGfxPtr` points at:

```text
F1A8  a0 08       LDY #0x8
F1AA  b1 d5       LDA (PlayerGfxPtr),Y
F1AC  85 d4       STA PlayerColor
```

`VerticalBlank` copies `PlayerColor` into `COLUP0` at `$F12F`/`$F131`.
`COLUP0` colors both player 0 and missile 0, which is why the shot shares
the ship's color without a separate color write. `[TIA]`

The original color byte `$1E` decodes as:

```text
$1E = 0001 1110
      hue 1 (gold)
      luminance bits D3-D1 = 111 (bright)
```

The replacement `$8E` decodes as:

```text
$8E = 1000 1110
      hue 8 (blue)
      luminance bits D3-D1 = 111 (same bright luminance)
```

Only the hue changes. The ship does not get darker or brighter; it moves
around the color wheel to the blue pair. `[Stella]`

```text
Address:  $F76B
Bytes:    1E
Meaning:  PlayerShip color byte
Offset:   $076B
```

## The edit

| Field | Value |
|-------|-------|
| Address | `$F76B` |
| File offset | `$076B` |
| Old byte | `1E` |
| New byte | `8E` |

This is a data edit, not a code edit. The color byte is not an
instruction; it is read only through `PlayerGfxPtr` and offset 8.

## Apply it

```sh
cd CHAPTERS/examples/ch20
make
```

or:

```sh
python3 tools/patch_rom.py apply blue-ship \
    roms/SimpleInvaders.bin /tmp/SimpleInvaders-blue.bin
```

Expected change:

```text
offset 076B: 1e -> 8e
```

Verify the record:

```sh
xxd -s 0x763 -l 12 hacks/SimpleInvaders-blue-ship.bin
```

The first eight bytes are unchanged; the ninth byte (at `$F76B`) is now
`8e`.

## Test it in Stella

```sh
stella hacks/SimpleInvaders-blue-ship.bin
```

Start a game and look at the ship and the shot:

- The ship is bright blue.
- The player shot is also bright blue because both use `COLUP0`.
- The enemy keeps its own color because it uses `COLUP1`.
- The explosion frames keep their own colors (`PlayerBlast1` color `$0E`
  white, `PlayerBlast2` color `$46` pink-purple) because they are
  separate 9-byte records at `$F76C` and `$F775`.

You can confirm the data flow in the debugger:

```text
break SelectSprites
watch PlayerColor
run
```

Step to the `STA PlayerColor` at `$F1AC`; `PlayerColor` becomes `$8E`.
Then step into `VerticalBlank` and watch `STA COLUP0` load that byte.

## Why it is safe

The patch touches one data byte inside a record that is only read as
data. No instruction, branch, pointer, or table length changes. The
sprite graphics rows are untouched; only the color changes. The `.sym`
file remains valid because no address moved. Because `PlayerColor` is
loaded every frame by `SelectSprites`, the change takes effect even when
the ship switches between normal and hidden states.

## Recoloring the 84 enemy records

The same offset-8 rule applies to every enemy record. `EnemyShip0` is at
`$F782`, and each record is 9 bytes, so enemy type `i`'s color byte is:

```text
address = $F782 + i * 9 + 8
```

A Python snippet to inspect or rewrite them:

```python
data = bytearray(open("roms/SimpleInvaders.bin", "rb").read())
for i in range(84):
    record = 0xF782 + i * 9
    offset = record - 0xF000
    print(i, hex(record), hex(data[offset + 8]))
```

The original colors cycle through 12 hues and 7 luminances, 84 distinct
even codes from `$02` to `$CE`. If you write a new color byte to each
record, remember to keep a matching expected-byte check in your patch
script. The book's `patch_rom.py` supports any list of edits; you could
add a `recolor-fleet` patch with 84 edits computed in a loop.

## Checkpoint

1. How large is a sprite record, and which byte is its color?
2. Where is `PlayerShip`'s color byte, and what are its address and file
   offset?
3. What hue and luminance do `$1E` and `$8E` encode?
4. Why does the shot change color with the ship?
5. Why do the explosion frames stay white and pink-purple?

## What you learned

| Concept | Evidence |
|---------|----------|
| Record stride | color at offset 8, proven by `LDY #8` + `(ptr),Y` |
| Palette encoding | hue bits D7-D4, luminance bits D3-D1 |
| Shared color register | `COLUP0` colors player 0 and missile 0 |
| Data patch safety | same length, no code or address changes |

## Exercises

1. Change the ship to bright green (`$CE` is hue 12 luminance 14, the
   enemy ground green) and test it.
2. Add a `recolor-fleet` patch definition to `patch_rom.py` that sets all
   84 enemy color bytes to `$8E`; build it and confirm enemy color 8 is
   still overridden by `SelectSprites` from the record.
3. Recolor only the explosion frames by patching `$F774` and `$F77D`.
4. Use the palette encoding to write three custom colors and predict how
   they will look before launching Stella.
5. Find the color byte for `EnemyShip42` using the formula and verify it
   against the ROM bytes.

## Next

[Chapter 21 - Hack 12: Neon Arena](chapter-21-hack-12-neon-arena.md)
