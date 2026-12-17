# Chapter 8 - The Screen Path

> **Before you start:** [Chapter 7 - The Enemy and Game State Path](chapter-07-the-enemy-and-game-state-path.md)
>
> **Goal:** read the routines that turn state into a picture: vertical
> blank preparation, sprite selection, HUD preparation, object positioning,
> and the visible kernel.

## What you'll learn

- how `VerticalBlank` prepares every object before the beam turns on;
- how `SelectSprites` chooses ship, enemy, and blast graphics;
- how `PrepareHud` converts score digits and lives into HUD patterns;
- how `SetObjectXPos` positions four TIA objects with one routine;
- how `VisibleFrame` and `DrawHudLine` draw the HUD and kernel rows.

## VerticalBlank at `$F114`

```text
F114  a9 00       LDA #0x0
F116  85 0d       STA PF0
F118  85 0e       STA PF1
F11A  85 0f       STA PF2
F11C  85 1b       STA GRP0
F11E  85 1c       STA GRP1
F120  85 1d       STA ENAM0
F122  85 1e       STA ENAM1
F124  85 0a       STA CTRLPF
F126  a9 10       LDA #0x10
F128  85 04       STA NUSIZ0
F12A  85 05       STA NUSIZ1
F12C  20 71 f1    JSR SelectSprites
F12F  a5 d4       LDA PlayerColor
F131  85 06       STA COLUP0
F133  a5 e2       LDA EnemyColor
F135  85 07       STA COLUP1
F137  20 0f f2    JSR PrepareHud
F13A  a5 d3       LDA PlayerX
F13C  a0 00       LDY #0x0
F13E  20 8b f2    JSR SetObjectXPos
F141  a5 db       LDA EnemyX
F143  a0 01       LDY #0x1
F145  20 8b f2    JSR SetObjectXPos
F148  a5 d9       LDA ShotX
F14A  a0 02       LDY #0x2
F14C  20 8b f2    JSR SetObjectXPos
F14F  a5 e6       LDA BombX
F151  a0 03       LDY #0x03
F153  20 8b f2    JSR SetObjectXPos
F156  85 02       STA WSYNC
F158  85 2a       STA HMOVE
F15A  a2 00       LDX #0x0
F15C  b5 b5       LDA BandPF0,X
F15E  85 0d       STA PF0
F160  b5 bb       LDA BandPF1,X
F162  85 0e       STA PF1
F164  b5 c1       LDA BandPF2,X
F166  85 0f       STA PF2
F168  b5 c7       LDA BandCPF,X
F16A  85 08       STA COLUPF
F16C  a5 ee       LDA BackgroundColor
F16E  85 09       STA COLUBK
F170  60          RTS
```

The routine follows a fixed preparation order:

1. **Clear sprites and playfield**: `PF0/1/2`, `GRP0/1`, `ENAM0/1`, and
   `CTRLPF` all zero.
2. **Set missile width**: `NUSIZ0 = NUSIZ1 = $10` (missile width 2).
3. **Choose graphics and colors**: `SelectSprites` fills `PlayerGfxPtr`,
   `EnemyGfxPtr`, `PlayerColor`, `EnemyColor`; the colors go to
   `COLUP0`/`COLUP1`.
4. **Build the HUD tables**: `PrepareHud`.
5. **Position all four objects**: `PlayerX` with `Y=0`, `EnemyX` with
   `Y=1`, `ShotX` with `Y=2`, `BombX` with `Y=3`, then `STA HMOVE`.
6. **Load band 0's patterns and colors**, plus `BackgroundColor` into
   `COLUBK`.

The four `Y` values are the TIA's object index in `RESP0,Y` and `HMP0,Y`:
0 = player 0, 1 = player 1, 2 = missile 0 (shot), 3 = missile 1 (bomb).
`[Stella]` `[TIA Notes]`

## SelectSprites at `$F171`

The routine is a two-part selector.

### Player

```text
F171  LDA JetExpl
F173  BEQ SelectSprites_PlayerNormal
F175  AND #0x4
F177  BNE SelectSprites_PlayerBlast2
F179  LDA #0x6c    ; low byte of PlayerBlast1
F17B  STA PlayerGfxPtr
F17D  LDA #0xf7    ; high byte
F17F  STA 0x00d6   ; PlayerGfxPtr+1
F181  JMP SelectSprites_PlayerColor
```

- `JetExpl != 0`: choose `PlayerBlast1` or `PlayerBlast2` depending on bit
  2 of the countdown, producing an alternating two-frame explosion.
- `GameState != 0` or `Respawn != 0`: choose `BlankSprite` (hide the ship
  during game over or respawn invulnerability).
- Otherwise choose `PlayerShip`.

Every branch converges on the color load:

```text
F1A8  LDY #0x8
F1AA  LDA (PlayerGfxPtr),Y
F1AC  STA PlayerColor
```

### Enemy

- `EnemyY == $FF`: choose `BlankSprite`.
- `EnemyExpl != 0`: choose `EnemyBlast1`/`EnemyBlast2` by bit 2.
- Otherwise compute the record address:

```text
F1DD  LDA #0x0
      ; EnemyGfxPtr = EnemyType * 9
      ; using ASL/ROL three times then + EnemyType
F1FB  LDA EnemyGfxPtr
F1FD  CLC
F1FE  ADC #0x82      ; low byte of EnemyShip0
F200  STA EnemyGfxPtr
F202  LDA 0x00e4     ; high byte
F204  ADC #0xf7      ; high page
F206  STA 0x00e4
F208  LDY #0x8
F20A  LDA (EnemyGfxPtr),Y
F20C  STA EnemyColor
```

The low-byte calculation is `EnemyType * 9 + $82`; the high byte carries
into `$F7`, the page where `EnemyShip0` lives. The color byte is again at
offset 8. This is the arithmetic evidence for the 84-record, 9-byte-stride
enemy table.

## PrepareHud at `$F20F`

The HUD preparation is the densest arithmetic in the game. It starts by
clearing four 8-byte arrays (`HudPF0`, `HudLPF1`, `HudRPF1`,
`HudColorRows`) with a `DEX`/`BPL` loop, then computes three `Digits`
offsets:

- `HundredsOff = Times6[ScoreHi & $0F]`
- `TensOff = Times6[Score >> 4]`
- `OnesOff = Times6[Score & $0F]`

`DigitColor` comes from the color byte of the tens digit record:
`Digits[TensOff + 5]`. Then a five-row loop fills the HUD digit rows:

1. **Hundreds**: `Digits[HundredsOff]` is a 4-bit pattern; `Rev4` reverses
   the four bits; four `ASL A` shift them into `PF0`'s high nibble; store
   into `HudPF0+2,X`.
2. **Tens**: `Digits[TensOff]` is shifted left four times into `Temp`.
3. **Ones**: `Digits[OnesOff]` is ORed with `Temp`; store into
   `HudLPF1+2,X`.
4. **Lives**: `Lives * 2` indexes `LivesBars`; the pattern byte is stored
   into `HudRPF1+2,X`. The next `LDA LivesBars,Y` is a dead load left in
   the original game; the color comes from `DigitColor`.
5. **Color**: `HudColorRows+2,X = DigitColor`.
6. Increment all three digit offsets and `X`; loop while `X != 5`.

The `+2` in every array store places the digits in HUD rows 2 through 6,
leaving rows 0-1 and 7 as background bars. The `Lives` table has four
entries; a `Lives` value above 3 would read past `LivesBars` into
`BlankSprite` (which is data you can spot in the ROM at `$F75A`). That is
the side effect behind the One-Life hack's exercise warning.

## SetObjectXPos at `$F28B`

```text
F28B  85 02       STA WSYNC
F28D  38          SEC
F28E  e9 0f       SBC #0xf
F290  b0 fc       BCS SetObjectXPos_Div15
F292  ea          NOP
F293  ea          NOP
F294  ea          NOP
F295  ea          NOP
F296  ea          NOP
F297  ea          NOP
F298  99 10 00    STA RESP0,Y
F29B  49 07       EOR #0x7
F29D  0a          ASL A
F29E  0a          ASL A
F29F  0a          ASL A
F2A0  0a          ASL A
F2A1  99 20 00    STA HMP0,Y
F2A4  60          RTS
```

Entered with `A = X position` and `Y = object index` (0..3), it:

1. Waits for the start of the scanline with `STA WSYNC`.
2. Repeatedly subtracts 15 while possible; the remainder is the coarse
   position within a 15-pixel unit.
3. Hits the reset strobe `STA RESP0,Y` after six NOPs of timing padding.
4. Computes fine motion: `EOR #7` turns the remainder into a signed
   offset in `HMP0-Y`; four `ASL`s place the four bits in the high nibble
   the TIA expects. `[TIA Notes]`

One routine positions all four objects because the TIA arranged `RESP0`,
`RESP1`, `RESM0`, `RESM1` contiguously at `$10-$13` and `HMP0`, `HMP1`,
`HMM0`, `HMM1` at `$20-$23`.

## VisibleFrame at `$F300`

The visible picture is two kernels in one function.

### HUD kernel

```text
F300  LDA BackgroundColor
F302  STA COLUBK
F304  LDA #0x1
F306  STA CTRLPF         ; score mode for the HUD
F308  LDX #0x0
F30A  LDA HudColorRows,X
F30C  STA COLUPF
F30E  JSR DrawHudLine
F311  JSR DrawHudLine
F314  INX
F315  CPX #0x8
F317  BNE VisibleFrame_HudLoop
F319  LDX #0x0
F31B  JSR DrawHudLine
...    ; four calls total
```

`CTRLPF = 1` selects score mode so the two playfield halves can take
different colors/patterns. For each of eight HUD rows the loop sets
`COLUPF` from `HudColorRows,X` and calls `DrawHudLine` twice, drawing 16
scanlines. Four more `DrawHudLine` calls close the 20-line HUD region.

### Playfield and sprite kernel

After the HUD, `CTRLPF` clears, playfield registers clear, and colors load
from `BandCPF`, `PlayerColor`, `EnemyColor`. `Row`, `BandIndex`, and
`WriteBand` reset; `RowsToBand` loads the first band's length. Then the
space loop runs while `Row != $51` (81):

- If `WriteBand` is set, load staged `NextPF0/1/2` and `NextCPF`, clear
  the flag, and jump to the sprite draw.
- Otherwise `STA WSYNC` just keeps the two-line rhythm.
- Clear `CurGRP0`/`CurGRP1`.
- Player window: `Row - $42` unsigned `< 8` means `Row` is in rows
  66..73. Index `(PlayerGfxPtr),Y` into `CurGRP0`.
- Enemy window: `Row - EnemyY` unsigned `< 8` means the enemy is on this
  row. Index `(EnemyGfxPtr),Y` into `CurGRP1`.
- `INC Row`; decrement `RowsToBand`. When it hits zero, advance
  `BandIndex`, load the next band's length, patterns, and color into
  `Next*`, and set `WriteBand = 1`.
- `STA WSYNC`; write `ENAM0/1`, `GRP0/1`; compute shot and bomb enables
  by comparing `Row` with `ShotY` and `BombY` (set `CurENAM0/1 = 2` when
  equal).
- Loop until `Row == $51` (81), then return.

Each row takes two `WSYNC`s, so the 81 rows occupy 162 visible scanlines
after the 20-line HUD. `[Stella]`

`DrawHudLine` at `$F3E5` draws one scanline:

```text
F3E5  LDA #0x0
F3E7  STA WSYNC
F3E9  STA PF2
F3EB  LDA HudPF0,X
F3ED  STA PF0
F3EF  LDA HudLPF1,X
F3F1  STA PF1
F3F3  LDY #0x2
F3F5  DEY
F3F6  BNE DrawHudLine_Delay
F3F8  NOP
F3F9  NOP
F3FA  LDA #0x0
F3FC  STA PF0
F3FE  LDA HudRPF1,X
F400  STA PF1
F402  RTS
```

The delay loop and NOPs place the `PF0` clear and `PF1` swap at the screen
midpoint, switching from the left score pattern (`HudPF0`/`HudLPF1`) to
the right lives pattern (`HudRPF1`) on the same scanline. `[TIA Notes]`

## Test the screen path in Stella

Useful stops:

```text
break VerticalBlank
break SelectSprites
break PrepareHud
break SetObjectXPos
break VisibleFrame
break DrawHudLine
```

- At `SelectSprites`, inspect `JetExpl` and `PlayerGfxPtr`/`EnemyGfxPtr`
  after the call; watch the color byte load at offset 8.
- At `PrepareHud`, watch `Score` and `Lives`; step to see `Times6` and
  `Digits` indexing.
- At `SetObjectXPos`, inspect `A` (position) and `Y` (object) on each call.
- At `VisibleFrame`, step a few kernel rows and watch `Row`,
  `RowsToBand`, and `BandIndex`.
- Let an enemy spawn, then break at `SelectSprites`; step through the
  `EnemyType * 9` calculation and confirm the address lands on the right
  record.

The symbol file names all of these, so the debugger reads like the book.

## Checkpoint

1. What are the four steps of `VerticalBlank` before the beam turns on?
2. What determines the player color and the enemy color?
3. What does `PrepareHud` store in `HudPF0+2,X` and `HudLPF1+2,X`?
4. Why does one `SetObjectXPos` routine position all four objects?
5. What selects a band change in `VisibleFrame`?
6. Where does `DrawHudLine` switch from score patterns to lives patterns?

## What you learned

| Concept | Evidence |
|---------|----------|
| Preparation phase | `VerticalBlank` writes colors/positions before `HMOVE` |
| Sprite selection | `SelectSprites` reads `JetExpl`/`EnemyExpl`/`EnemyType` |
| HUD packing | `PrepareHud` builds 4 arrays from score/lives |
| Multi-object positioning | `STA RESP0,Y` / `STA HMP0,Y` with `Y=0..3` |
| Two-line kernel | two `STA WSYNC` per row in `VisibleFrame` |

## Exercises

1. Trace `PrepareHud` for a score of `025`; write the `Times6` offsets and
   the three HUD pattern bytes.
2. In Stella, watch `Row` across one `VisibleFrame` and confirm it ends at
   `$51`.
3. Find the dead `LDA LivesBars,Y` load and explain why it exists.
4. Change `EnemyType` in the debugger and observe which enemy record and
   color are selected.
5. Set `Lives = 4` in Stella and inspect `HudRPF1`; explain the
   out-of-bounds read from the data map.

## Next

[Chapter 9 - The Recovered Analysis](chapter-09-the-recovered-analysis.md)
