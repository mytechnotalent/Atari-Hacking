# Chapter 18 - Hack 09: Frozen Enemies

> **Before you start:** [Chapter 17 - Hack 08: Score x10](chapter-17-hack-08-score-x10.md)
>
> **Goal:** remove the per-frame enemy update call and document every
> consequence of skipping a whole routine.

## What you'll build

A ROM where enemies spawn at their random start positions and never move,
never drop bombs, and never reach the ground. The player can shoot them
like targets; after an explosion, `UpdateGame` still spawns the next
enemy and starts the next wave.

Example: [`examples/ch18/`](examples/ch18/).
Built ROM: `hacks/SimpleInvaders-frozen-enemies.bin`.

## The finding

`UpdateGame`'s playing tail calls six per-frame updates:

```text
F46C  20 20 f5    JSR UpdatePlayer
F46F  20 3d f5    JSR UpdateFire
F472  20 69 f5    JSR UpdateShot
F475  20 ed f5    JSR UpdateBomb
F478  20 4c f6    JSR UpdateEnemies
F47B  20 ca f6    JSR UpdateSound
```

`UpdateEnemies` at `$F64C` is the routine that owns all enemy motion:
weaving, descending, ground explosions, and bomb drops. Removing the
call at `$F478` freezes the enemy because no other routine writes
`EnemyX`, `EnemyY`, `EnemyDX`, or `EnemyMoveTimer` during play.

```text
Address:  $F478
Bytes:    20 4C F6
Meaning:  JSR UpdateEnemies
Offset:   $0478
```

## The edit

| Field | Value |
|-------|-------|
| Address | `$F478` |
| File offset | `$0478` |
| Old bytes | `20 4C F6` |
| New bytes | `EA EA EA` (three `NOP`s) |

## Apply it

```sh
cd CHAPTERS/examples/ch18
make
```

or:

```sh
python3 tools/patch_rom.py apply frozen-enemies \
    roms/SimpleInvaders.bin /tmp/SimpleInvaders-frozen.bin
```

Expected change:

```text
offset 0478: 20 4c f6 -> ea ea ea
```

## What the game does now

`SpawnEnemy` still runs when `Initialize` or `UpdateGame` calls it. It
sets `EnemyX` (`16..128`), `EnemyY` (`8..15`), `EnemyType`,
`EnemyDX`, `EnemyMoveTimer = 0`, `EnemyExpl = 0`, `BombY = $FF`, and
`BombTimer = 60`. Then, because `UpdateEnemies` is never called:

- `EnemyX` and `EnemyY` never change, so the enemy sits still.
- `EnemyMoveTimer` never increments; `EnemyDX` is never applied.
- The ground check never runs, so an enemy never explodes at the bottom.
- `BombTimer` never counts down and `BombY` stays `$FF`; `UpdateBomb`
  returns immediately at its first hidden check. There are no bombs.

What still works:

- `CheckEnemyHit` tests the frozen enemy's position; a properly aimed
  shot sets `EnemyExpl = 24` and scores.
- `UpdateGame` still counts `EnemyExpl` down. When it reaches zero it
  either calls `SpawnEnemy` or, when `EnemyCount` is zero, `SpawnWave`.
- `SpawnWave` sets `EnemyCount = 3` and spawns a new frozen enemy.
- HUD, score, lives, sounds, player movement, and firing are unchanged.

## Test it in Stella

```sh
stella hacks/SimpleInvaders-frozen-enemies.bin
```

Set watches on everything `UpdateEnemies` would touch:

```text
break UpdateEnemies
watch EnemyX
watch EnemyY
watch EnemyMoveTimer
watch BombY
break SpawnEnemy
run
```

Start a game. `SpawnEnemy` stops once, then:

- `EnemyX`, `EnemyY`, and `EnemyMoveTimer` stay at their spawn values.
- `BombY` stays `$FF`.
- `UpdateEnemies` never stops after the patch (the call is gone).
- Shoot the enemy: `EnemyExpl` becomes `$18`, counts down, and
  `SpawnEnemy` runs again with a new frozen target.
- Kill all three in a wave: `EnemyCount` reaches 0, `EnemyExpl` finishes,
  and `SpawnWave` runs; a new wave of frozen targets appears.

Compare with the original ROM: there `break UpdateEnemies` stops once
per frame and `EnemyY` increments every fourth frame.

## Why it is safe

The three NOPs are exactly the same length as `JSR UpdateEnemies`, and
three NOPs take six cycles: the same as the six-cycle `JSR` that was
replaced. The stack stays balanced because no return address is pushed
or pulled. No caller uses a value returned by `UpdateEnemies`; it is a
pure state-updating routine. All data addresses and the `.sym` file stay
valid. The frozen enemy is a deliberate gameplay change, not a crash.

## Checkpoint

1. Which instruction calls `UpdateEnemies`, and where is it?
2. What are the four effects of skipping that call?
3. Why do bombs disappear too?
4. Why does the next enemy still spawn after a kill?
5. How does the cycle count of three NOPs compare with the removed
   `JSR`?

## What you learned

| Concept | Evidence |
|---------|----------|
| Whole-routine skip | NOP the single `JSR` call site |
| Ownership map | `UpdateEnemies` owns enemy motion and bomb drops |
| Surviving logic | `UpdateGame` still owns explosion timers and spawns |
| Timing preservation | `JSR` 6 cycles equals three `NOP`s |

## Exercises

1. List every variable written by `UpdateEnemies` from its listing; verify
   none changes after the patch.
2. Make a "no descent" variant by NOPing only `INC EnemyY` at `$F679`
   (`E6 DC` -> `EA EA`). What still moves and what does not?
3. Combine Frozen Enemies with Auto-Fire and Score x10; play a full wave
   and record the score.
4. Why does `EnemyMoveTimer` stay at zero after the patch? What would
   happen if it had been nonzero before the patch? (It cannot be, because
   `SpawnEnemy` clears it.)
5. Use the Ghidra call graph to find every caller of `UpdateEnemies`;
   explain why NOPing the call in `UpdateGame` is enough.

## Next

[Chapter 19 - Hack 10: No Bombs](chapter-19-hack-10-no-bombs.md)
