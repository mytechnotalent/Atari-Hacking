# Appendix 04 - The RAM Map

> **Part of:** the appendices, after [Appendix 03](appendix-03-function-map.md).
>
> **Purpose:** every zero-page variable and array SimpleInvaders uses.

## Layout rules

- `$00-$7F`: TIA address space, not RAM.
- `$80-$F4`: SimpleInvaders variables and arrays (61 labels).
- `$F5-$FF`: stack space, growing down from `$FF`. The deepest call
  chain uses ten bytes (`$F6-$FF`).

## The complete map

| Addr | Size | Name | Role |
|-----:|-----:|------|------|
| `$80` | 1 | `Score` | BCD low byte: tens and ones digits |
| `$81` | 1 | `ScoreHi` | BCD hundreds digit in low nibble |
| `$82` | 1 | `Lives` | lives remaining (0..3 valid for HUD) |
| `$83` | 1 | `TensOff` | `Times6[tens]` record offset |
| `$84` | 1 | `OnesOff` | `Times6[ones]` record offset |
| `$85` | 1 | `HundredsOff` | `Times6[hundreds]` record offset |
| `$86` | 1 | `DigitColor` | HUD digit color from digit record |
| `$87` | 8 | `HudPF0` | HUD `PF0` patterns per row |
| `$8F` | 8 | `HudLPF1` | HUD left `PF1` (score) patterns |
| `$97` | 8 | `HudRPF1` | HUD right `PF1` (lives) patterns |
| `$9F` | 8 | `HudColorRows` | HUD row colors |
| `$A7` | 1 | `Row` | visible kernel row 0..81 |
| `$A8` | 1 | `BandIndex` | current band index |
| `$A9` | 1 | `WriteBand` | staged band-write flag |
| `$AA` | 1 | `NextPF0` | staged next-band `PF0` |
| `$AB` | 1 | `NextPF1` | staged next-band `PF1` |
| `$AC` | 1 | `NextPF2` | staged next-band `PF2` |
| `$AD` | 1 | `NextCPF` | staged next-band color |
| `$AE` | 1 | `RowsToBand` | rows left in current band |
| `$AF` | 6 | `BandLen` | band lengths |
| `$B5` | 6 | `BandPF0` | band `PF0` patterns |
| `$BB` | 6 | `BandPF1` | band `PF1` patterns |
| `$C1` | 6 | `BandPF2` | band `PF2` patterns |
| `$C7` | 6 | `BandCPF` | band playfield colors |
| `$CD` | 2 | `PfPtr` | pointer into `PlayfieldData` |
| `$CF` | 1 | `CurGRP0` | staged `GRP0` row byte |
| `$D0` | 1 | `CurGRP1` | staged `GRP1` row byte |
| `$D1` | 1 | `CurENAM0` | staged shot enable |
| `$D2` | 1 | `CurENAM1` | staged bomb enable |
| `$D3` | 1 | `PlayerX` | ship X position (1..152) |
| `$D4` | 1 | `PlayerColor` | ship/explosion color byte |
| `$D5` | 2 | `PlayerGfxPtr` | pointer to player sprite record |
| `$D7` | 1 | `JetExpl` | player explosion timer (0 = alive) |
| `$D8` | 1 | `Respawn` | respawn invulnerability timer |
| `$D9` | 1 | `ShotX` | shot X position |
| `$DA` | 1 | `ShotY` | shot Y (`$FF` = hidden) |
| `$DB` | 1 | `EnemyX` | enemy X position |
| `$DC` | 1 | `EnemyY` | enemy Y position (`$FF` = hidden) |
| `$DD` | 1 | `EnemyDX` | signed enemy horizontal step |
| `$DE` | 1 | `EnemyCount` | enemies remaining in wave |
| `$DF` | 1 | `EnemyMoveTimer` | every 4th frame moves enemy |
| `$E0` | 1 | `EnemyType` | 0..83 enemy record index |
| `$E1` | 1 | `TypeCounter` | type sequence counter |
| `$E2` | 1 | `EnemyColor` | enemy color byte |
| `$E3` | 2 | `EnemyGfxPtr` | pointer to enemy sprite record |
| `$E5` | 1 | `EnemyExpl` | enemy explosion timer |
| `$E6` | 1 | `BombX` | bomb X position |
| `$E7` | 1 | `BombY` | bomb Y (`$FF` = hidden) |
| `$E8` | 1 | `BombTimer` | frames until next bomb drop |
| `$E9` | 1 | `Temp` | scratch byte in `ReadInput` |
| `$EA` | 1 | `Random` | LFSR state |
| `$EB` | 1 | `GameState` | 0 playing, 1 game over/start gate |
| `$EC` | 1 | `ReleaseLock` | fire release lock at game over |
| `$ED` | 1 | `Level` | level pointer index (0) |
| `$EE` | 1 | `BackgroundColor` | `COLUBK` from level header |
| `$EF` | 1 | `GameOverTimer` | 60-frame game-over lockout |
| `$F0` | 1 | `Input` | `$40` left, `$80` right, `$08` fire |
| `$F1` | 1 | `SoundTimer` | channel 0 timer |
| `$F2` | 1 | `SoundTimer1` | channel 1 timer |
| `$F3` | 1 | `EnemyExpl1` | channel 1 mode flag |
| `$F4` | 1 | `Sound1Freq` | rising `AUDF1` sweep value |
| `$F5-$FF` | 11 | stack | grows down from `$FF` |

## Absent variables

`PrevX` does not exist in the shipped ROM. The source's optional
`PF_COLLISION` block is assembled out, so `PlayerX` is at `$D3`,
`PlayerColor` is at `$D4`, and no instruction reads the `CXP0FB`
collision register. Recognizing compile-time absences from the binary is
part of the map.

## Array offset notation in the listing

Some indexed operands show raw second-byte addresses rather than a base
name:

| Listing address | Meaning |
|-----------------|---------|
| `$0089` | `HudPF0+2` |
| `$0091` | `HudLPF1+2` |
| `$0099` | `HudRPF1+2` |
| `$00A1` | `HudColorRows+2` |
| `$00D6` | `PlayerGfxPtr+1` |
| `$00E4` | `EnemyGfxPtr+1` |

Add the offset to the base from the table above when reading the raw
Ghidra listing.

## Reader and writer index

| Variable | Writers | Readers |
|----------|---------|---------|
| `Score` | `Initialize`, `CheckEnemyHit` | `PrepareHud` |
| `ScoreHi` | `Initialize`, `CheckEnemyHit` | `PrepareHud` |
| `Lives` | `Initialize`, `HitPlayer` | `UpdateGame`, `PrepareHud` |
| `PlayerX` | `Initialize`, `UpdatePlayer`, `UpdateGame` | `UpdatePlayer`, `UpdateFire`, `UpdateBomb`, `SetObjectXPos` |
| `ShotY` | `Initialize`, `UpdateFire`, `UpdateShot`, `CheckEnemyHit`, `HitPlayer`, `UpdateGame` | `UpdateFire`, `UpdateShot`, `VisibleFrame` |
| `BombY` | `Initialize`, `SpawnEnemy`, `UpdateEnemies`, `UpdateBomb`, `HitPlayer`, `UpdateGame` | `UpdateBomb`, `UpdateEnemies`, `VisibleFrame` |
| `EnemyX/Y` | `SpawnEnemy`, `UpdateEnemies` | `CheckEnemyHit`, `UpdateEnemies`, `UpdateBomb`, `SelectSprites`, `SetObjectXPos` |
| `JetExpl` | `Initialize`, `HitPlayer`, `UpdateGame` | `SelectSprites`, `UpdateGame`, `UpdateBomb`, `HitPlayer` |
| `Input` | `ReadInput` | `UpdatePlayer`, `UpdateFire`, `GameOverInput` |

## Next

[Appendix 05 - The Data Map](appendix-05-data-map.md)
