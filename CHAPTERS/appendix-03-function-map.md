# Appendix 03 - The Function Map

> **Part of:** the appendices, after [Appendix 02](appendix-02-stella-reference.md).
>
> **Purpose:** all 28 recovered SimpleInvaders functions in address order.

## How to read the table

- **Address** is the entry point in the cartridge window
  (`$F000-$FFFF`).
- **Size** is the Ghidra function body size in bytes.
- **Callees** lists the `JSR` targets directly inside the routine.
- **Evidence** is the hardware or data signature that proves the name.

| Address | Size | Function | Callees | Evidence |
|---------:|-----:|----------|---------|----------|
| `$F000` | 30 | `Start` | `Initialize` | reset vector target; sets `GameState=1`, `ReleaseLock=1`, hides enemy, jumps to frame loop |
| `$F01E` | 111 | `Initialize` | `BuildPlayfield`, `PrepareHud`, `SelectSprites`, `SpawnEnemy` | clears score/lives/positions/sounds; loads `Lives=3`; builds playfield and HUD |
| `$F08D` | 66 | `BuildPlayfield` | - | reads `LevelPtrLo/Hi`, header to `BackgroundColor`, 5-byte band records into `Band*` |
| `$F0CF` | 69 | `NextFrame` | `VerticalBlank`, `VisibleFrame`, `UpdateGame` | reset switch test, VSYNC loop, VBLANK/TIM64T, visible, overscan, loop |
| `$F114` | 93 | `VerticalBlank` | `SelectSprites`, `PrepareHud`, `SetObjectXPos` | clears sprites/PF, sets NUSIZ, colors, positions 4 objects, HMOVE, loads band 0 |
| `$F171` | 158 | `SelectSprites` | - | `JetExpl`/`EnemyExpl`/`EnemyType` select 9-byte sprite records; color at offset 8 |
| `$F20F` | 124 | `PrepareHud` | - | clears 4 HUD arrays; `Times6`/`Digits`/`Rev4`/`LivesBars` fill 5 digit rows |
| `$F28B` | 26 | `SetObjectXPos` | - | `SBC #15` divide loop, `STA RESP0,Y`, `EOR #7`, `STA HMP0,Y` |
| `$F300` | 229 | `VisibleFrame` | `DrawHudLine` | HUD score mode + 20 HUD lines; 81-row two-WSYNC kernel with band state machine |
| `$F3E5` | 30 | `DrawHudLine` | - | one HUD scanline: `PF0`/`PF1` left, delay, clear `PF0`, `PF1` right |
| `$F403` | 124 | `UpdateGame` | `UpdateRandom`, `ReadInput`, `GameOverInput`, `SpawnWave`, `SpawnEnemy`, `UpdatePlayer`, `UpdateFire`, `UpdateShot`, `UpdateBomb`, `UpdateEnemies`, `UpdateSound` | frame game tick and state machine |
| `$F47F` | 16 | `UpdateRandom` | - | 8-bit ASL/EOR LFSR ending in `ROL Random` |
| `$F48F` | 30 | `ReadInput` | - | reads `SWCHA`, merges nibbles; `BIT INPT4`/`INPT5` fire bit |
| `$F4AD` | 31 | `GameOverInput` | `Initialize` | `GameOverTimer` 60-frame gate; fire release/restart via `ReleaseLock` |
| `$F4CC` | 8 | `SpawnWave` | `SpawnEnemy` | sets `EnemyCount=3`, calls `SpawnEnemy` |
| `$F4D4` | 76 | `SpawnEnemy` | `UpdateRandom` | masks `Random` for X (`$70`+$10), Y (`$07`+$08), type mod `$54` (84), `EnemyDXTable` |
| `$F520` | 29 | `UpdatePlayer` | - | `Input` bits `$40`/`$80`, `PlayerX` bounds 1..`$98` |
| `$F53D` | 27 | `UpdateFire` | `PlayPlayerShotSound` | fire bit gate, `ShotY == $FF` gate, `ShotX=PlayerX+3`, `ShotY=$41` |
| `$F558` | 17 | `PlayPlayerShotSound` | - | `AUDC0=12`, `AUDF0=5`, `AUDV0=10`, `SoundTimer=6` |
| `$F569` | 33 | `UpdateShot` | `CheckEnemyHit` | hidden/top state machine, `SBC #3`, hit test |
| `$F58A` | 76 | `CheckEnemyHit` | `PlayEnemyExplSound` | abs X distance `<10`, Y window `<8`, `EnemyExpl=24`, BCD score add |
| `$F5D6` | 23 | `PlayEnemyExplSound` | - | `AUDC1=8`, `AUDF1=2`, `AUDV1=12`, `SoundTimer1=14`, `EnemyExpl1=1` |
| `$F5ED` | 54 | `UpdateBomb` | `HitPlayer` | move bomb down, player window `$42..$49`, abs X `<10`, ground row `$4B` hides |
| `$F623` | 24 | `HitPlayer` | `PlayPlayerExplSound` | guards `JetExpl`/`Respawn`; `JetExpl=24`, `DEC Lives`, hides shot/bomb |
| `$F63B` | 17 | `PlayPlayerExplSound` | - | `AUDC0=8`, `AUDF0=24`, `AUDV0=12`, `SoundTimer=18` |
| `$F64C` | 105 | `UpdateEnemies` | `PlayEnemyExplSound`, `PlayEnemyShotSound` | weave every 4th frame, bounce, descend, ground explosion, bomb drop |
| `$F6B5` | 21 | `PlayEnemyShotSound` | - | `AUDC1=4`, `AUDF1=18`, `AUDV1=8`, `SoundTimer1=8`, `EnemyExpl1=0` |
| `$F6CA` | 50 | `UpdateSound` | - | decrements two sound timers, updates `AUDV0`, `AUDF1`, `AUDV1` |

## The call tree

```text
Start
    Initialize
        BuildPlayfield
        PrepareHud
        SelectSprites
        SpawnEnemy
            UpdateRandom
NextFrame
    VerticalBlank
        SelectSprites
        PrepareHud
        SetObjectXPos
    VisibleFrame
        DrawHudLine
    UpdateGame
        UpdateRandom
        ReadInput
        GameOverInput
            Initialize
        SpawnWave
            SpawnEnemy
        SpawnEnemy
        UpdatePlayer
        UpdateFire
            PlayPlayerShotSound
        UpdateShot
            CheckEnemyHit
                PlayEnemyExplSound
        UpdateBomb
            HitPlayer
                PlayPlayerExplSound
        UpdateEnemies
            PlayEnemyExplSound
            PlayEnemyShotSound
        UpdateSound
```

## Addresses worth memorizing

| Patch target | Address | Routine |
|--------------|---------|---------|
| Infinite Lives | `$F62F` | `HitPlayer` |
| Invincible | `$F616` | `UpdateBomb` |
| One-Life Run | `$F03B` | `Initialize` |
| Auto-Fire | `$F541` | `UpdateFire` |
| Laser Shield | `$F541`, `$F547` | `UpdateFire` |
| Hyper Shot | `$F574`, `$F579` | `UpdateShot` |
| Sniper Shot | `$F59E` | `CheckEnemyHit` |
| Score x10 | `$F5B7` | `CheckEnemyHit` |
| Frozen Enemies | `$F478` | `UpdateGame` |
| No Bombs | `$F6AB`, `$F6AD` | `UpdateEnemies` |
| Blue Ship | `$F76B` | `PlayerShip` data |
| Neon Arena | `$FB00-$FB15` | `PlayfieldData` |

## Next

[Appendix 04 - The RAM Map](appendix-04-ram-map.md)
