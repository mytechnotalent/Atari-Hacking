# Chapter 7 - The Enemy and Game State Path

> **Before you start:** [Chapter 6 - The Player Path](chapter-06-the-player-path.md)
>
> **Goal:** recover the game state machine, the random generator, the
> enemy spawn and movement, the bomb, the lives mechanic, and the sound
> timers.

## What you'll learn

- how `UpdateGame` dispatches between playing and game-over states;
- how `SpawnEnemy` builds an enemy from the LFSR state;
- how `UpdateEnemies` weaves, descends, grounds out, and drops bombs;
- how `UpdateBomb` and `HitPlayer` take a life;
- how the four sounds share two channels with two timers.

## UpdateGame at `$F403`

```text
F403  20 7f f4    JSR UpdateRandom
F406  20 8f f4    JSR ReadInput
F409  a5 eb       LDA GameState
F40B  f0 04       BEQ UpdateGame_Playing
F40D  20 ad f4    JSR GameOverInput
F410  60          RTS
F411  a5 d7       LDA JetExpl
F413  f0 38       BEQ UpdateGame_NoPlayerExpl
F415  c6 d7       DEC JetExpl
F417  d0 34       BNE UpdateGame_NoPlayerExpl
F419  a5 82       LDA Lives
F41B  f0 0b       BEQ UpdateGame_GameOver
F41D  a9 4c       LDA #0x4c
F41F  85 d3       STA PlayerX
F421  a9 1e       LDA #0x1e
F423  85 d8       STA Respawn
F425  4c 4d f4    JMP UpdateGame_NoPlayerExpl
```

Every frame first steps `Random`, samples `Input`, and checks
`GameState`:

- `GameState == 0`: playing. Continue below.
- `GameState != 0`: game over. Call `GameOverInput` and return.

### Explosion handling

While `JetExpl != 0`, the player is exploding. Each frame decrements it.
When it reaches zero:

- if `Lives == 0`, go to `UpdateGame_GameOver`;
- otherwise set `PlayerX = 76`, `Respawn = 30`, and continue to the normal
  update.

`UpdateGame_GameOver` at `$F428` sets `GameState = 1`, `ReleaseLock = 1`,
`GameOverTimer = 60`, silences both audio channels, clears the sound
timers and `EnemyCount`/`EnemyExpl`/`JetExpl`, and hides `EnemyY`,
`BombY`, and `ShotY` with `$FF`.

### Enemy explosion and respawn

```text
F44D  a5 e5       LDA EnemyExpl
F44F  f0 11       BEQ UpdateGame_NoEnemyExpl
F451  c6 e5       DEC EnemyExpl
F453  d0 0d       BNE UpdateGame_NoEnemyExpl
F455  a5 de       LDA EnemyCount
F457  d0 06       BNE UpdateGame_SpawnNext
F459  20 cc f4    JSR SpawnWave
F45C  4c 62 f4    JMP UpdateGame_NoEnemyExpl
F45F  20 d4 f4    JSR SpawnEnemy
```

When `EnemyExpl` finishes its countdown, the game either calls
`SpawnWave` (if `EnemyCount` is zero) or `SpawnEnemy`. Then `Respawn`
counts down if nonzero, and unless the player is exploding the game
calls:

```text
F46C  JSR UpdatePlayer
F46F  JSR UpdateFire
F472  JSR UpdateShot
F475  JSR UpdateBomb
F478  JSR UpdateEnemies
F47B  JSR UpdateSound
```

This tail is the update order every hack chapter reasons about.

## UpdateRandom at `$F47F`

```text
F47F  a5 ea       LDA Random
F481  0a          ASL A
F482  45 ea       EOR Random
F484  0a          ASL A
F485  45 ea       EOR Random
F487  0a          ASL A
F488  0a          ASL A
F489  45 ea       EOR Random
F48B  0a          ASL A
F48C  26 ea       ROL Random
F48E  60          RTS
```

This is an 8-bit linear-feedback shift register. `Random` is shifted and
XORed through taps, then the final `ROL Random` feeds the carry back in.
`Initialize` seeds it with `$D4` only if it is zero, so a reset produces a
deterministic sequence; during normal play the state changes every frame.
`[Determinism]`

When reversing an unknown ROM, an `ASL`/`EOR` ladder ending in `ROL` on a
single zero-page byte is the signature of an LFSR.

## SpawnEnemy at `$F4D4`

```text
F4D4  a5 ea       LDA Random
F4D6  29 70       AND #0x70
F4D8  18          CLC
F4D9  69 10       ADC #0x10
F4DB  85 db       STA EnemyX
F4DD  a5 ea       LDA Random
F4DF  29 07       AND #0x7
F4E1  18          CLC
F4E2  69 08       ADC #0x8
F4E4  85 dc       STA EnemyY
F4E6  e6 e1       INC TypeCounter
F4E8  a5 e1       LDA TypeCounter
F4EA  18          CLC
F4EB  65 ea       ADC Random
F4ED  c9 54       CMP #0x54
F4EF  90 0e       BCC SpawnEnemy_TypeDone
F4F1  e9 54       SBC #0x54
F4F3  c9 54       CMP #0x54
F4F5  90 08       BCC SpawnEnemy_TypeDone
F4F7  e9 54       SBC #0x54
F4F9  c9 54       CMP #0x54
F4FB  90 02       BCC SpawnEnemy_TypeDone
F4FD  e9 54       SBC #0x54
F4FF  85 e0       STA EnemyType
F501  20 7f f4    JSR UpdateRandom
F504  a5 ea       LDA Random
F506  4a          LSR A
F507  4a          LSR A
F508  4a          LSR A
F509  29 03       AND #0x3
F50B  a8          TAY
F50C  b9 7e f7    LDA EnemyDXTable,Y
F50F  85 dd       STA EnemyDX
F511  a9 00       LDA #0x0
F513  85 df       STA EnemyMoveTimer
F515  85 e5       STA EnemyExpl
F517  a9 ff       LDA #0xff
F519  85 e7       STA BombY
F51B  a9 3c       LDA #0x3c
F51D  85 e8       STA BombTimer
F51F  60          RTS
```

The routine is a compact recipe:

- `EnemyX = (Random & $70) + $10`: columns 16 to 128 in steps of 16.
- `EnemyY = (Random & $07) + $08`: rows 8 to 15.
- `TypeCounter` increments; `EnemyType = (TypeCounter + Random) mod 84`.
  The `CMP #$54` / `SBC #$54` chain implements modulo 84 (`$54` = 84),
  proving the 84 enemy records.
- `UpdateRandom` is called again, and `Random` shifted right 3, masked with
  3, indexes `EnemyDXTable` (`$FF, $00, $01, $00`).
- `EnemyMoveTimer` and `EnemyExpl` clear, `BombY` hides (`$FF`), and
  `BombTimer` reloads to 60.

`SpawnWave` at `$F4CC` is four instructions: set `EnemyCount = 3` and call
`SpawnEnemy`.

## UpdateBomb at `$F5ED`

```text
F5ED  a5 e7       LDA BombY
F5EF  c9 ff       CMP #0xff
F5F1  f0 2f       BEQ UpdateBomb_Done
F5F3  e6 e7       INC BombY
F5F5  a5 e7       LDA BombY
F5F7  c9 42       CMP #0x42
F5F9  90 27       BCC UpdateBomb_Done
F5FB  c9 4a       CMP #0x4a
F5FD  b0 1b       BCS UpdateBomb_Ground
F5FF  a5 d8       LDA Respawn
F601  d0 1f       BNE UpdateBomb_Done
F603  a5 d7       LDA JetExpl
F605  d0 1b       BNE UpdateBomb_Done
F607  a5 e6       LDA BombX
F609  38          SEC
F60A  e5 d3       SBC PlayerX
F60C  b0 04       BCS UpdateBomb_XPos
F60E  49 ff       EOR #0xff
F610  69 01       ADC #0x1
F612  c9 0a       CMP #0xa
F614  b0 0c       BCS UpdateBomb_Done
F616  20 23 f6    JSR HitPlayer
F619  60          RTS
F61A  c9 4b       CMP #0x4b
F61C  90 04       BCC UpdateBomb_Done
F61E  a9 ff       LDA #0xff
F620  85 e7       STA BombY
F622  60          RTS
```

The bomb has a hidden state (`BombY == $FF`) and an active state. Active
bombs increment `BombY` every frame. The player window is rows `$42`
(66) through `$49` (73): below 66 returns, at 74 and above branches to
the ground check at `$F61A`, which hides the bomb once `BombY >= $4B`
(75).

Inside the player window the routine skips the hit if `Respawn` or
`JetExpl` is nonzero, then computes `|BombX - PlayerX|` with the same
negate-if-borrow pattern as `CheckEnemyHit`. If the distance is below 10,
it calls `HitPlayer`. The `JSR HitPlayer` at `$F616` is the Invincible
patch target.

## HitPlayer at `$F623`

```text
F623  a5 d7       LDA JetExpl
F625  d0 13       BNE HitPlayer_Done
F627  a5 d8       LDA Respawn
F629  d0 0f       BNE HitPlayer_Done
F62B  a9 18       LDA #0x18
F62D  85 d7       STA JetExpl
F62F  c6 82       DEC Lives
F631  a9 ff       LDA #0xff
F633  85 da       STA ShotY
F635  85 e7       STA BombY
F637  20 3b f6    JSR PlayPlayerExplSound
F63A  60          RTS
```

Two guards prevent double hits: if `JetExpl` or `Respawn` is nonzero,
return. Otherwise:

1. `JetExpl = 24` starts the explosion animation and countdown.
2. `DEC Lives` removes one life. This is the Infinite Lives target.
3. `ShotY` and `BombY` hide with `$FF`.
4. `PlayPlayerExplSound` plays channel 0's explosion sound.

The later game-over check is not here; it is in `UpdateGame`, after
`JetExpl` counts down and sees `Lives == 0`. That is why erasing `DEC
Lives` also prevents game over: `Lives` never becomes zero.

## UpdateEnemies at `$F64C`

The enemy movement routine begins with two guards: a nonzero `EnemyExpl`
or hidden `EnemyY` returns immediately. Then:

```text
F656  e6 df       INC EnemyMoveTimer
F658  a5 df       LDA EnemyMoveTimer
F65A  29 03       AND #0x3
F65C  d0 34       BNE UpdateEnemies_Bomb
F65E  a5 db       LDA EnemyX
F660  18          CLC
F661  65 dd       ADC EnemyDX
F663  c9 00       CMP #0x0
F665  90 09       BCC UpdateEnemies_Bounce
F667  c9 99       CMP #0x99
F669  b0 05       BCS UpdateEnemies_Bounce
F66B  85 db       STA EnemyX
F66D  4c 79 f6    JMP UpdateEnemies_MoveY
F670  a5 dd       LDA EnemyDX
F672  49 ff       EOR #0xff
F674  18          CLC
F675  69 01       ADC #0x1
F677  85 dd       STA EnemyDX
F679  e6 dc       INC EnemyY
```

Every fourth frame (`EnemyMoveTimer & 3 == 0`) the enemy adds signed
`EnemyDX` to `EnemyX`. If the result falls below 0 or reaches `$99` (153),
the code bounces by negating `EnemyDX` (two's complement). Then `EnemyY`
increments, so the enemy descends every move tick.

The ground test adds 8 to `EnemyY` and compares with `$4B` (75):

```text
F67B  a5 dc       LDA EnemyY
F67D  18          CLC
F67E  69 08       ADC #0x8
F680  c9 4b       CMP #0x4b
F682  90 0e       BCC UpdateEnemies_Bomb
F684  a9 18       LDA #0x18
F686  85 e5       STA EnemyExpl
F688  a9 ff       LDA #0xff
F68A  85 e7       STA BombY
F68C  c6 de       DEC EnemyCount
F68E  20 d6 f5    JSR PlayEnemyExplSound
```

If the enemy's bottom touches row 75, it explodes, hides any bomb,
decrements `EnemyCount`, and plays the enemy explosion sound.

### Bomb dropping

```text
F692  a5 e8       LDA BombTimer
F694  f0 03       BEQ UpdateEnemies_DropBomb
F696  c6 e8       DEC BombTimer
F698  60          RTS
F699  a5 e7       LDA BombY
F69B  c9 ff       CMP #0xff
F69D  d0 11       BNE UpdateEnemies_ResetBombTimer
F69F  a5 db       LDA EnemyX
F6A1  18          CLC
F6A2  69 03       ADC #0x3
F6A4  85 e6       STA BombX
F6A6  a5 dc       LDA EnemyY
F6A8  18          CLC
F6A9  69 08       ADC #0x8
F6AB  85 e7       STA BombY
F6AD  20 b5 f6    JSR PlayEnemyShotSound
F6B0  a9 3c       LDA #0x3c
F6B2  85 e8       STA BombTimer
```

`BombTimer` counts down from 60 to zero. When it reaches zero and the bomb
is hidden (`BombY == $FF`), the game places a bomb at `EnemyX + 3`,
`EnemyY + 8`, plays the enemy shot sound, and reloads the timer to 60.
The `STA BombY` at `$F6AB` and the `JSR PlayEnemyShotSound` at `$F6AD`
are the No Bombs patch targets: NOP the store and `BombY` stays hidden
forever; NOP the call and the drop is silent.

## Sounds: `$F5D6`, `$F63B`, `$F6B5`, `$F6CA`

Three small routines configure the TIA's two audio channels:

| Routine | Channel | Registers written | Timer |
|---------|---------|-------------------|-------|
| `PlayEnemyExplSound` (`$F5D6`) | 1 | `AUDC1=8`, `AUDF1=2`, `AUDV1=12`, `EnemyExpl1=1` | `SoundTimer1=14` |
| `PlayPlayerExplSound` (`$F63B`) | 0 | `AUDC0=8`, `AUDF0=24`, `AUDV0=12` | `SoundTimer=18` |
| `PlayEnemyShotSound` (`$F6B5`) | 1 | `AUDC1=4`, `AUDF1=18`, `AUDV1=8`, `EnemyExpl1=0` | `SoundTimer1=8` |

`UpdateSound` at `$F6CA` counts the two timers down. When `SoundTimer`
reaches zero it writes `AUDV0 = 0`. When `SoundTimer1` reaches zero, the
`EnemyExpl1` flag decides between the explosion sweep (incrementing
`Sound1Freq` and writing it to `AUDF1`, fading volume with the timer)
and the simple bomb sound (volume cleared at zero). `[Stella]`

## GameOverInput at `$F4AD`

When `GameState != 0`, `UpdateGame` calls this routine. It counts
`GameOverTimer` down from 60, clears `ReleaseLock` when the timer expires,
and checks `Input & $08`:

- Fire not pressed: clear `ReleaseLock` and return.
- Fire pressed while `ReleaseLock != 0`: return (ignore the held button
  that ended the game).
- Fire pressed after release: call `Initialize`, which rebuilds the game
  with `Lives = 3` and `Score = 0`.

This is why One-Life Run survives a restart: `Initialize` is the routine
that loads the starting lives immediate.

## Prove the state machine in Stella

Use these breaks and watches:

```text
break UpdateGame
watch Lives
watch JetExpl
watch EnemyExpl
watch BombY
watch GameState
```

A complete life-cycle test on the original ROM:

1. Let a bomb hit: `Lives` 03 -> 02, `JetExpl` becomes `18`.
2. Wait for `JetExpl` to reach 0: `Respawn` becomes `1E`, then counts
   down; `PlayerX` returns to 76.
3. Let three hits happen: after the third `JetExpl` reaches 0,
   `GameState` becomes `01` and `GameOverTimer` becomes `3C`.
4. Release and press fire: `Initialize` runs and `GameState` returns to 0.

Each stop can be checked against the listing lines in this chapter.

## Checkpoint

1. What two routines run at the top of `UpdateGame` before the state
   test?
2. What are the three constants that define `EnemyX`, `EnemyY`, and the
   modulo-84 enemy type?
3. How does `UpdateEnemies` schedule horizontal movement, and how does it
   bounce at the edges?
4. What rows form the player hit window in `UpdateBomb`?
5. What does `HitPlayer` do besides decrementing `Lives`?
6. Why does the Infinite Lives patch prevent game over?

## What you learned

| Concept | Evidence |
|---------|----------|
| State machine | `GameState == 0` plays, nonzero calls `GameOverInput` |
| Deterministic LFSR | `UpdateRandom` ASL/EOR ladder |
| Spawn arithmetic | masks `$70`/`$07`, bounds `$54` (84), stride 9 |
| Movement tick | `EnemyMoveTimer & 3 == 0` every fourth frame |
| Life loss | `DEC Lives` inside `HitPlayer` |

## Exercises

1. Trace `UpdateEnemies` for one enemy from spawn to ground using a
   Stella breakpoint at `SpawnEnemy` and `watch EnemyY`.
2. Explain why `EnemyMoveTimer` starts at 0 after `SpawnEnemy`.
3. Find the four calls that can play a sound and name each channel.
4. Prove with Stella that `Respawn` suppresses bomb hits for 30 frames.
5. NOP `DEC Lives` on paper and follow the branches after the explosion
   countdown; show why `GameState` never becomes 1.

## Next

[Chapter 8 - The Screen Path](chapter-08-the-screen-path.md)
