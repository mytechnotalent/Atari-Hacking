# Appendix 02 - Stella Reference

> **Part of:** the appendices, after [Appendix 01](appendix-01-ghidra-reference.md).
>
> **Purpose:** the Stella commands, symbol file, and debugger sessions
> used in the book.

## Launching

```sh
stella roms/SimpleInvaders.bin
stella hacks/SimpleInvaders-deluxe.bin
stella -debug -break $f623 hacks/SimpleInvaders-infinite-lives.bin
```

Press backtick (`` ` ``) to toggle the debugger while the game runs.
The debugger stops emulation while it is open. Use `run` to continue.

## Symbol files

Stella loads `NAME.sym` when `NAME.bin` is launched and both live in the
same directory. The book ships `roms/SimpleInvaders.sym`; the build-all
command and every example Makefile copy it beside the patched ROM.

The file is plain text in DASM's shape:

```text
Lives                    0082     (R )
HitPlayer                f623     (R )
PlayfieldData            fb00     (R )
```

Because every hack is same-length, the original symbol file remains
accurate for every patched ROM.

## Debugger commands used in the book

| Command | Meaning |
|---------|---------|
| `break Label` | stop when PC reaches label (or address) |
| `watch Label` | stop when the RAM byte at label changes |
| `step` | execute one instruction |
| `frame` | execute one complete frame |
| `run` | continue execution after a stop |
| `reset` | reset the emulated console |
| `dump` | show CPU, RAM, and TIA state |
| `list` | show disassembly around PC |

Addresses work anywhere a label works:

```text
break $f623
watch $82
```

## The symbols you will use most

| Symbol | Address | What it holds |
|--------|---------|---------------|
| `Score` | `$80` | low two BCD score digits |
| `ScoreHi` | `$81` | hundreds BCD digit |
| `Lives` | `$82` | lives remaining |
| `PlayerX` | `$D3` | ship column |
| `PlayerColor` | `$D4` | selected ship color byte |
| `JetExpl` | `$D7` | player explosion countdown |
| `Respawn` | `$D8` | post-death respawn protection |
| `ShotX`, `ShotY` | `$D9`, `$DA` | shot column and row (`$FF` hidden) |
| `EnemyX`, `EnemyY` | `$DB`, `$DC` | enemy position |
| `EnemyCount` | `$DE` | enemies left in wave |
| `EnemyType` | `$E0` | 0..83 enemy record index |
| `EnemyExpl` | `$E5` | enemy explosion countdown |
| `BombX`, `BombY` | `$E6`, `$E7` | bomb position (`$FF` hidden) |
| `BombTimer` | `$E8` | frames until next bomb drop |
| `Random` | `$EA` | LFSR state |
| `GameState` | `$EB` | 0 playing, 1 game over/start gate |
| `Input` | `$F0` | joystick/fire byte |
| `SoundTimer` | `$F1` | channel 0 duration |

## Verification sessions in one page

| Hack | Break / watch | What to observe |
|------|---------------|-----------------|
| Infinite Lives | `break HitPlayer`, `watch Lives` | Lives stays `03` after hit |
| Invincible | `break HitPlayer`, `watch JetExpl` | breakpoint never fires; JetExpl stays 0 |
| One-Life Run | `break Initialize`, `watch Lives` | Lives becomes `01`; one HUD bar |
| Auto-Fire | `break PlayPlayerShotSound`, `watch ShotY` | shots launch without fire input |
| Laser Shield | `break UpdateShot`, watch ShotY/EnemyY | ShotY settles at `$3E`; hits near bottom |
| Hyper Shot | `break UpdateShot`, `watch ShotY` | ShotY steps 65, 57, 49, ... |
| Sniper Shot | `break CheckEnemyHit`, `watch EnemyExpl` | hit from any column in row window |
| Score x10 | `break CheckEnemyHit`, watch Score/ScoreHi | Score goes 00 -> 10 -> ... |
| Frozen Enemies | `break UpdateEnemies`, watch EnemyX/EnemyY | breakpoint never fires after patch |
| No Bombs | `watch BombY`, `break PlayEnemyShotSound` | BombY stays `$FF`; sound never fires |
| Blue Ship | `break SelectSprites`, `watch PlayerColor` | PlayerColor becomes `$8E` |
| Neon Arena | `break BuildPlayfield`, watch BandLen | new lengths `$37, 2, $14, 4` |
| Deluxe | all of the above | every component holds together |

## Frame and timing checks

- The debugger status line reports the scanline count; it should stay
  near 262 on every frame.
- `frame` advances exactly one frame; use it to step game logic without
  setting breakpoints.
- NOP replacements never lengthen a routine, so the frame budget stays
  inside its limits. No patch in this book lengthens the overscan code
  path.

## Command-line options used

| Option | Effect |
|--------|--------|
| `-debug` | start in the debugger |
| `-break <address>` | set a breakpoint at an address |
| `-help` | list all options |
| `-rominfo <rom>` | show ROM database info |

`stella --version` prints version and feature summary.

## Next

[Appendix 03 - The Function Map](appendix-03-function-map.md)
