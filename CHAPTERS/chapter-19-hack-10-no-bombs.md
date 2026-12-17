# Chapter 19 - Hack 10: No Bombs

> **Before you start:** [Chapter 18 - Hack 09: Frozen Enemies](chapter-18-hack-09-frozen-enemies.md)
>
> **Goal:** keep the enemies moving but stop them from ever releasing a
> bomb, by editing the bomb-drop branch instead of the whole update.

## What you'll build

A ROM where enemies still weave, descend, and explode at the ground, but
never drop bombs and never play the bomb-drop sound. The game becomes a
pure dodge-free shooting game.

Example: [`examples/ch19/`](examples/ch19/).
Built ROM: `hacks/SimpleInvaders-no-bombs.bin`.

## The finding

`UpdateEnemies` counts `BombTimer` down and drops a bomb when it reaches
zero. The drop block is at `$F699`:

```text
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
F6B4  60          RTS
```

A bomb exists only if `BombY` is not `$FF`. `BombY` is created in exactly
one place, the store at `$F6AB`. Everything downstream, including
`UpdateBomb` and the kernel's bomb enable, checks `BombY`; leave it at
`$FF` and no bomb can exist.

There are two edits:

```text
Address 1: $F6AB  STA BombY (85 E7)         -> EA EA     NOP / NOP
Address 2: $F6AD  JSR PlayEnemyShotSound    -> EA EA EA  NOP / NOP / NOP
```

The second edit is optional for the game mechanic but makes the hack
clean: without it, the enemy would still play the bomb-drop sound every
60 frames while dropping nothing.

## The edit

| Field | Value |
|-------|-------|
| Address 1 | `$F6AB` |
| Offset 1 | `$06AB` |
| Old bytes 1 | `85 E7` (`STA BombY`) |
| New bytes 1 | `EA EA` |
| Address 2 | `$F6AD` |
| Offset 2 | `$06AD` |
| Old bytes 2 | `20 B5 F6` (`JSR PlayEnemyShotSound`) |
| New bytes 2 | `EA EA EA` |

## Apply it

```sh
cd CHAPTERS/examples/ch19
make
```

or:

```sh
python3 tools/patch_rom.py apply no-bombs \
    roms/SimpleInvaders.bin /tmp/SimpleInvaders-nobombs.bin
```

Expected changes:

```text
offset 06AB: 85 e7 -> ea ea
offset 06AD: 20 b5 f6 -> ea ea ea
```

## What the game does now

`SpawnEnemy` and `Initialize` still hide `BombY` with `$FF`. When
`BombTimer` reaches zero and `BombY == $FF`, the drop block runs:

1. `BombX` is still written with `EnemyX + 3`; nothing reads it while
   `BombY` stays hidden.
2. `A` is loaded with `EnemyY + 8`.
3. The NOPs skip storing it to `BombY`.
4. The NOPs skip the drop sound.
5. `BombTimer` reloads to 60 and the routine returns.

So `BombY` stays `$FF` forever. `UpdateBomb` checks `BombY == $FF` on its
first two instructions and returns immediately every frame. The bomb
enable `ENAM1` is never set because `VisibleFrame` only sets it when
`Row == BombY`, and `Row` never equals `$FF`.

Everything else in `UpdateEnemies` still runs: the enemy weaves with
`EnemyDX`, descends every fourth frame, bounces at the edges, and if it
reaches the ground it still explodes, decrements `EnemyCount`, and plays
the enemy explosion sound.

## Test it in Stella

```sh
stella hacks/SimpleInvaders-no-bombs.bin
```

Use these stops:

```text
break PlayEnemyShotSound
watch BombY
watch BombTimer
watch EnemyY
run
```

Start a game and wait through two 60-frame timer cycles:

- `EnemyY` increments every fourth frame and the enemy moves across the
  screen.
- `BombTimer` counts down from `$3C` to `$00`, then reloads to `$3C`.
- `BombY` stays `$FF` through each reload.
- `PlayEnemyShotSound` never stops.
- No bomb appears on screen and `UpdateBomb` returns at its hidden
  check.

Let an enemy reach the ground: it still explodes and `EnemyCount`
decrements as in the original. The only missing enemy behavior is the
bomb.

## Why it is safe

Both edits are same-length NOP replacements inside the drop branch, not
in a timed kernel. Removing the store does not affect any flag or
register that later instructions depend on: the next original
instructions would have been `LDA #$3C; STA BombTimer; RTS`, and the
patch leaves `A` equal to `EnemyY + 8` until `LDA #$3C` overwrites it.
No branch targets move. The stack stays balanced because the skipped
`JSR` is replaced with three NOPs and the code falls through to the
timer reload. The sound timer variables are simply never written by the
bomb drop anymore.

## Checkpoint

1. Which two bytes create a bomb, and where are they?
2. Why does leaving `BombY` at `$FF` make `UpdateBomb` return
   immediately?
3. Why is the sound call NOPed as well as the store?
4. Which enemy behaviors still work after the patch?
5. How does No Bombs differ from Frozen Enemies?

## What you learned

| Concept | Evidence |
|---------|----------|
| State sentinel | `BombY = $FF` means no bomb |
| Single creation site | `STA BombY` at `$F6AB` is the only spawn |
| Optional polish | NOP the sound call to remove phantom audio |
| Compare hacks | No Bombs keeps enemy movement; Frozen Enemies stops it |

## Exercises

1. Apply only the `STA BombY` patch (two bytes) and confirm the bomb-drop
   sound still plays every 60 frames; explain why.
2. Make a "Slow Bombs" experiment on paper: what would you change in
   `UpdateEnemies` to make `BombTimer` reload to a much larger value?
3. NOP `INC BombY` at `$F5F3` instead and describe the frozen-bomb result.
   Does a visible bomb still appear?
4. Combine No Bombs with Hyper Shot and Sniper Shot; explain why the game
   becomes very easy.
5. Find every write to `BombY` in the listing and classify each as hide
   or create.

## Next

[Chapter 20 - Hack 11: Blue Ship](chapter-20-hack-11-blue-ship.md)
