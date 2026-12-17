# Appendix 05 - The Data Map

> **Part of:** the appendices, after [Appendix 04](appendix-04-ram-map.md).
>
> **Purpose:** every table, sprite record, pointer, and free region in the
> $F6FC-$FFFF data area.

## Data region overview

```text
F6FC  Digits          60 bytes   10 x 6
F738  Times6          10 bytes
F742  Rev4            16 bytes
F752  LivesBars        8 bytes
F75A  BlankSprite      9 bytes
F763  PlayerShip       9 bytes
F76C  PlayerBlast1     9 bytes
F775  PlayerBlast2     9 bytes
F77E  EnemyDXTable     4 bytes
F782  EnemyShip0-83  756 bytes   84 x 9
FA76  EnemyBlast1      9 bytes
FA7F  EnemyBlast2      9 bytes
FA88  LevelPtrLo/Hi    2 bytes
FA8A  alignment pad  118 bytes   zeros
FB00  PlayfieldData   22 bytes   header + 4 bands + terminator
FB16  free ROM      1254 bytes   $FF
FFFC  vectors          4 bytes   $F000, $F000
```

## Digits (`$F6FC`, 60 bytes)

Ten records of six bytes: five 3-bit row patterns and one color byte.
The first record (digit 0) is `07 05 05 05 07 0E`. `PrepareHud` indexes
with `Times6`; `Rev4` reverses the four bits for `PF0`.

## Times6 (`$F738`, 10 bytes)

```text
00 06 0C 12 18 1E 24 2A 30 36
```

Exactly `6 * digit`, used to index `Digits`.

## Rev4 (`$F742`, 16 bytes)

```text
00 08 04 0C 02 0A 06 0E 01 09 05 0D 03 0B 07 0F
```

Reverses the low four bits of a nibble; used to convert a `PF0` digit
pattern to the TIA's bit order.

## LivesBars (`$F752`, 8 bytes)

Four `(pattern, color)` pairs:

```text
00 0E   80 0E   A0 0E   A8 0E
```

Patterns for 0, 1, 2, and 3 lives; colors are `$0E` (white). The color
bytes are read by the dead load and not used for display.

## Sprite records (9 bytes each)

Eight graphics rows plus one color byte. `SelectSprites` reads the color
with `LDY #8; LDA (ptr),Y`.

| Label | Address | Graphics bytes | Color |
|-------|---------|----------------|-------|
| `BlankSprite` | `$F75A` | all `00` | `$00` |
| `PlayerShip` | `$F763` | `18 3C 7E FF 3C 24 24 18` | `$1E` gold |
| `PlayerBlast1` | `$F76C` | `00 18 3C 7E 7E 3C 18 00` | `$0E` white |
| `PlayerBlast2` | `$F775` | `18 3C 66 DB DB 66 3C 18` | `$46` pink-purple |
| `EnemyBlast1` | `$FA76` | `00 24 7E FF FF 7E 24 00` | `$0E` white |
| `EnemyBlast2` | `$FA7F` | `24 5A BD FF FF BD 5A 24` | `$46` pink-purple |

## EnemyDXTable (`$F77E`, 4 bytes)

```text
FF 00 01 00
```

Signed horizontal direction: -1, 0, +1, 0. `SpawnEnemy` shifts `Random`
right three times, masks with 3, and indexes this table.

## EnemyShip0-83 (`$F782`, 756 bytes)

84 records of 9 bytes. Record `i` starts at `$F782 + 9 * i`; its color
byte is at `$F782 + 9 * i + 8`. The selector computes the address with
three `ASL`/`ROL` pairs (`*8`) plus `EnemyType` (`*9`), then adds base
`$F782`. The type bound `$54` (84) appears in `SpawnEnemy`.

The 84 colors cycle through 12 hues (0, 2 through 12) and 7 luminances
(2, 4, 6, 8, 10, 12, 14), giving every even code from `$02` to `$CE`:

```text
type  0: $02   type  6: $0E   type  7: $22
type 14: $32   type 21: $42   type 35: $62
type 56: $92   type 63: $A2   type 83: $CE
```

## Level pointers and PlayfieldData

```text
FA88  00     LevelPtrLo
FA89  FB     LevelPtrHi    -> $FB00
```

`PlayfieldData` at `$FB00`, 22 bytes:

```text
FB00  00                     background color
FB01  49 00 00 00 00         73 rows, PF0/PF1/PF2 = 00/00/00, color 00
FB06  02 00 18 24 32          2 rows, PF0/PF1/PF2 = 00/18/24, color 32
FB0B  02 F0 FF FF C8          2 rows, PF0/PF1/PF2 = F0/FF/FF, color C8
FB10  04 F0 FF FF 00          4 rows, PF0/PF1/PF2 = F0/FF/FF, color 00
FB15  00                     terminator
```

Record format: `length, PF0, PF1, PF2, COLUPF`. Lengths must sum to 81
(`$51`); at most six bands fit in the arrays; a zero length terminates.

## Free space

`$FB16-$FFFB` is 1,254 bytes of `$FF`. A hack or sequel can place new
data or routines there, but must update any pointers and the vectors at
`$FFFC-$FFFF` if code layout changes. All book hacks are same-length
edits and leave the free space untouched.

## Next

[Appendix 06 - Undocumented Opcodes](appendix-06-undocumented-opcodes.md)
