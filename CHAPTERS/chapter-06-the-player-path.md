# Chapter 6 - The Player Path

> **Before you start:** [Chapter 5 - The Code/Data Boundary](chapter-05-the-code-data-boundary.md)
>
> **Goal:** read the input, movement, shot, and scoring routines from the
> disassembly and connect each instruction to a variable in the RAM map.

## What you'll learn

- how `ReadInput` turns the joystick and fire button into one byte;
- how `UpdatePlayer` moves the ship and why the bounds are `1..152`;
- how `UpdateFire` and `UpdateShot` produce and advance a shot;
- how `CheckEnemyHit` performs its distance tests and its BCD score add.

## The player loop

`UpdateGame` calls the player routines in this order:

```text
UpdateRandom
ReadInput
  ... explosion / respawn handling ...
UpdatePlayer
UpdateFire
UpdateShot   -> CheckEnemyHit
UpdateBomb
UpdateEnemies
UpdateSound
```

So input is sampled once per frame, movement happens before firing, and
the shot moves and tests for a hit in the same frame. Any patch in Part 2
changes one decision inside this order.

## ReadInput at `$F48F`

```text
F48F  ad 80 02    LDA SWCHA
F492  85 e9       STA Temp
F494  0a          ASL A
F495  0a          ASL A
F496  0a          ASL A
F497  0a          ASL A
F498  25 e9       AND Temp
F49A  85 f0       STA Input
F49C  a9 00       LDA #0x0
F49E  24 0c       BIT INPT4
F4A0  10 04       BPL ReadInput_Fire
F4A2  24 0d       BIT INPT5
F4A4  30 02       BMI ReadInput_NoFire
F4A6  a9 08       LDA #0x8
F4A8  05 f0       ORA Input
F4AA  85 f0       STA Input
F4AC  60          RTS
```

Each joystick nibble in `SWCHA` is active low. Shifting `SWCHA` left four
times aligns the low nibble with the high nibble, and `AND Temp` keeps the
bits that are low in both nibbles. The result lands in `Input` (`$F0`).
The routine then checks the two trigger inputs: `BIT INPT4` sets the
negative flag from bit 7; `BPL ReadInput_Fire` is taken when player 1's
fire button is pressed (bit 7 clear), and the opposite test on `INPT5`
handles player 2. If either is pressed, `#$08` is ORed into `Input`.
`[Stella]` `[TIA]`

The three bits the rest of the game uses are:

| Bit | Value | Meaning |
|-----|------:|---------|
| 3 | `$08` | fire |
| 6 | `$40` | left |
| 7 | `$80` | right |

## UpdatePlayer at `$F520`

```text
F520  a5 f0       LDA Input
F522  29 40       AND #0x40
F524  d0 08       BNE UpdatePlayer_Right
F526  a5 d3       LDA PlayerX
F528  c9 01       CMP #0x1
F52A  90 02       BCC UpdatePlayer_Right
F52C  c6 d3       DEC PlayerX
F52E  a5 f0       LDA Input
F530  29 80       AND #0x80
F532  d0 08       BNE UpdatePlayer_Done
F534  a5 d3       LDA PlayerX
F536  c9 98       CMP #0x98
F538  b0 02       BCS UpdatePlayer_Done
F53A  e6 d3       INC PlayerX
F53C  60          RTS
```

The logic is two symmetric tests:

- If the left bit is clear (pressed) and `PlayerX >= $01`, decrement
  `PlayerX`.
- If the right bit is clear (pressed) and `PlayerX < $98` (152),
  increment `PlayerX`.

`CMP` followed by `BCC`/`BCS` is the unsigned bounds check. `$98` is
`PLAYER_MAX_X`; `PlayerX` can move from 1 through 152. There is no
`CXP0FB` collision read here, which confirms from the machine code that
`PF_COLLISION` was assembled as 0.

## UpdateFire at `$F53D`

```text
F53D  a5 f0       LDA Input
F53F  29 08       AND #0x8
F541  f0 14       BEQ UpdateFire_Done
F543  a5 da       LDA ShotY
F545  c9 ff       CMP #0xff
F547  d0 0e       BNE UpdateFire_Done
F549  a5 d3       LDA PlayerX
F54B  18          CLC
F54C  69 03       ADC #0x3
F54E  85 d9       STA ShotX
F550  a9 41       LDA #0x41
F552  85 da       STA ShotY
F554  20 58 f5    JSR PlayPlayerShotSound
F557  60          RTS
```

Two gates protect the launch:

1. `AND #$08; BEQ UpdateFire_Done` requires the fire bit.
2. `LDA ShotY; CMP #$FF; BNE UpdateFire_Done` requires the shot slot to be
   empty. `$FF` is `HIDDEN_ROW`.

When both pass, the shot is placed three pixels right of the ship
(`PlayerX + 3`), six rows below the player window (`ShotY = $41` = 65),
and `PlayPlayerShotSound` is called. This is the routine you will patch
twice in Part 2: once to remove the fire-button gate (Auto-Fire), and
once to remove the slot gate (Laser Shield).

`PlayPlayerShotSound` at `$F558` writes `AUDC0 = 12`, `AUDF0 = 5`,
`AUDV0 = 10`, and `SoundTimer = 6`. Those four stores are how you
recognize a sound setup routine in an unknown ROM: control, frequency,
volume, duration. `[Stella]`

## UpdateShot at `$F569`

```text
F569  a5 da       LDA ShotY
F56B  c9 ff       CMP #0xff
F56D  f0 1a       BEQ UpdateShot_Done
F56F  c9 00       CMP #0x0
F571  f0 12       BEQ UpdateShot_HideTop
F573  c9 03       CMP #0x3
F575  90 09       BCC UpdateShot_SetTop
F577  38          SEC
F578  e9 03       SBC #0x3
F57A  85 da       STA ShotY
F57C  20 8a f5    JSR CheckEnemyHit
F57F  60          RTS
F580  a9 00       LDA #0x0
F582  85 da       STA ShotY
F584  60          RTS
F585  a9 ff       LDA #0xff
F587  85 da       STA ShotY
F589  60          RTS
```

The shot's life is the state machine:

- `$FF`: hidden, do nothing.
- `$00`: reached the top last frame; hide it (`ShotY = $FF`).
- `$01` or `$02`: too close to subtract 3 without underflow; set `ShotY = 0`
  so the next frame takes the hide branch.
- `>= $03`: subtract 3, store the new row, and call `CheckEnemyHit`.

The `CMP #3` guard is why the Hyper Shot hack changes two immediates:
raising the step to 8 without raising the guard would let `SBC #8`
underflow when `ShotY` falls in `3..7` and send the shot to a huge row.

## CheckEnemyHit at `$F58A`

This routine contains the game's collision math and its score arithmetic.

```text
F58A  a5 de       LDA EnemyCount
F58C  f0 46       BEQ CheckEnemyHit_No
F58E  a5 e5       LDA EnemyExpl
F590  d0 42       BNE CheckEnemyHit_No
F592  a5 d9       LDA ShotX
F594  38          SEC
F595  e5 db       SBC EnemyX
F597  b0 04       BCS CheckEnemyHit_Pos
F599  49 ff       EOR #0xff
F59B  69 01       ADC #0x1
F59D  c9 0a       CMP #0xa
F59F  b0 33       BCS CheckEnemyHit_No
F5A1  a5 da       LDA ShotY
F5A3  38          SEC
F5A4  e5 dc       SBC EnemyY
F5A6  c9 08       CMP #0x8
F5A8  b0 2a       BCS CheckEnemyHit_No
```

### The X test

`ShotX - EnemyX` is computed with `SEC`/`SBC`. If the result is negative
(borrow), `BCS` is not taken and the code negates it with `EOR #$FF; ADC
#1` (two's complement negation). The result is the absolute horizontal
distance. `CMP #$0A; BCS CheckEnemyHit_No` rejects distances of 10 or
more. That is why the `CMP #10` immediate is the Sniper Shot patch target.

### The Y test

`ShotY - EnemyY` is compared with 8 using the same unsigned trick. The
borrow when the shot is above the enemy wraps to a large value and fails
`CMP #8; BCS`, so the test accepts a shot at or below the enemy within
the enemy's 8-row window. No absolute value is needed because the shot
only moves upward.

### The hit

```text
F5AA  a9 18       LDA #0x18
F5AC  85 e5       STA EnemyExpl
F5AE  a9 ff       LDA #0xff
F5B0  85 da       STA ShotY
F5B2  f8          SED
F5B3  18          CLC
F5B4  a5 80       LDA Score
F5B6  69 01       ADC #0x1
F5B8  85 80       STA Score
F5BA  a5 81       LDA ScoreHi
F5BC  69 00       ADC #0x0
F5BE  85 81       STA ScoreHi
F5C0  d8          CLD
F5C1  a5 81       LDA ScoreHi
F5C3  c9 10       CMP #0x10
F5C5  90 06       BCC CheckEnemyHit_ScoreDone
F5C7  a9 00       LDA #0x0
F5C9  85 81       STA ScoreHi
F5CB  85 80       STA Score
F5CD  c6 de       DEC EnemyCount
F5CF  20 d6 f5    JSR PlayEnemyExplSound
F5D2  38          SEC
F5D3  60          RTS
F5D4  18          CLC
F5D5  60          RTS
```

A hit does five things in order:

1. Start the enemy explosion: `EnemyExpl = 24`.
2. Hide the shot: `ShotY = $FF`.
3. Add one in **BCD**: `SED` sets decimal mode, `ADC #1` adds to `Score`,
   `ADC #0` propagates carry into `ScoreHi`, `CLD` restores binary mode.
4. Wrap the score from 999 to 000: `ScoreHi >= $10` clears both bytes.
   `Score` holds two BCD digits and `ScoreHi`'s low nibble holds the
   hundreds digit.
5. Decrement `EnemyCount`, play the enemy explosion sound, and return with
   carry set.

The `ADC #1` at `$F5B6` is the Score x10 patch target. In decimal mode,
`$10` is ten, not sixteen.

## Test the player path in Stella

Run the original ROM and use these stops:

```text
break UpdateFire
break CheckEnemyHit
watch ShotY
watch Score
```

- Press fire: the debugger stops at `$F53D`; step until `ShotY` becomes
  `$41` and `ShotX` becomes `PlayerX + 3`.
- Release fire: `UpdateFire` falls through the first branch and returns
  without changing `ShotY`.
- Let the shot reach an enemy: the debugger stops at `$F58A`; step through
  the X and Y comparisons. On a hit, watch `Score` go from `00` to `01`
  and `EnemyExpl` become `18`.
- Hold fire while a shot is in flight: `ShotY != $FF`, so the second
  branch skips the launch. That branch is the one Laser Shield removes.

## Checkpoint

1. Which three bits of `Input` mean fire, left, and right?
2. What are the minimum and maximum `PlayerX` values?
3. What two gates must pass before `UpdateFire` launches a shot?
4. How does `UpdateShot` handle `ShotY` values 1 and 2?
5. Why does the score add use `SED` and `CLD`, and which instruction is the
   Score x10 target?

## What you learned

| Concept | Evidence |
|---------|----------|
| Bit-field input | `AND #$40`, `AND #$80`, `AND #$08` |
| Bounds check | `CMP #$01` / `CMP #$98` with `BCC`/`BCS` |
| Shot state | `ShotY = $FF` hidden, `$41` launch row |
| Absolute distance | `SBC` / `BCS` / `EOR #$FF` / `ADC #1` |
| BCD score | `SED` / `ADC #1` / `ADC #0` / `CLD` |

## Exercises

1. Disassemble `UpdateFire` by hand from its bytes and mark the two
   branch targets.
2. In Stella, watch `ShotY` for one complete shot and write down every
   value from `$41` to `$FF`.
3. Change `CMP #10` to `CMP #$28` in a scratch copy and test in Stella;
   what does a 40-pixel horizontal tolerance do?
4. Find the `JSR CheckEnemyHit` and explain why the shot must move before
   the test.
5. Explain why `ScoreHi >= $10` is the wrap condition for a 000-999
   score.

## Next

[Chapter 7 - The Enemy and Game State Path](chapter-07-the-enemy-and-game-state-path.md)
