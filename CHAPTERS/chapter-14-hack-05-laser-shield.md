# Chapter 14 - Hack 05: Laser Shield

> **Before you start:** [Chapter 13 - Hack 04: Auto-Fire](chapter-13-hack-04-auto-fire.md)
>
> **Goal:** remove both gates in `UpdateFire` and understand the
> resulting pinned shot as a shield near the ship.

## What you'll build

A ROM that fires automatically and ignores the busy-shot check. Every
frame `UpdateFire` resets the shot to the ship's column and row 65;
`UpdateShot` then moves it to row 62 and runs the hit test. The result is
a persistent laser barrier just above the ship that destroys any enemy
descending into rows 55 through 62.

Example: [`examples/ch14/`](examples/ch14/).
Built ROM: `hacks/SimpleInvaders-laser-shield.bin`.

## The finding

This hack builds on Chapter 13 by removing gate 2 as well:

```text
F543  a5 da       LDA ShotY
F545  c9 ff       CMP #0xff
F547  d0 0e       BNE UpdateFire_Done     ; gate 2: only fire if slot free
```

```text
Address:  $F547
Bytes:    D0 0E
Meaning:  BNE UpdateFire_Done  (skip launch while ShotY != $FF)
Offset:   $0547
```

With gate 1 already NOPed, both `EA EA` pairs make `UpdateFire` run its
launch sequence on every playing frame:

```text
F549  LDA PlayerX
F54B  CLC
F54C  ADC #0x3
F54E  STA ShotX
F550  LDA #$41
F552  STA ShotY
F554  JSR PlayPlayerShotSound
```

## The edit

| Field | Value |
|-------|-------|
| Address 1 | `$F541` |
| Offset 1 | `$0541` |
| Old bytes 1 | `F0 14` (`BEQ UpdateFire_Done`) |
| New bytes 1 | `EA EA` |
| Address 2 | `$F547` |
| Offset 2 | `$0547` |
| Old bytes 2 | `D0 0E` (`BNE UpdateFire_Done`) |
| New bytes 2 | `EA EA` |

## Apply it

```sh
cd CHAPTERS/examples/ch14
make
```

or:

```sh
python3 tools/patch_rom.py apply laser-shield \
    roms/SimpleInvaders.bin /tmp/SimpleInvaders-shield.bin
```

Expected changes:

```text
offset 0541: f0 14 -> ea ea
offset 0547: d0 0e -> ea ea
```

## What the frame does now

The order in `UpdateGame` is important. Every playing frame runs:

```text
UpdatePlayer
UpdateFire   -> ShotX = PlayerX + 3, ShotY = $41, sound timer = 6
UpdateShot   -> ShotY = ShotY - 3 = $3E (62), CheckEnemyHit
UpdateBomb
UpdateEnemies
UpdateSound  -> decrements SoundTimer, which was just reloaded
```

So at the end of each frame, while nothing is hit, the shot sits at
`ShotY = $3E` (62) and follows the ship horizontally. `CheckEnemyHit`
runs with `ShotY = 62`: it can only hit when the enemy's row satisfies
the vertical test, which requires the enemy to descend into the rows just
above it. When a hit happens, `CheckEnemyHit` sets `ShotY = $FF` and
`EnemyExpl = 24`; the next frame `UpdateFire` puts `ShotY` back to `$41`
and `UpdateShot` returns it to `$3E`.

Because `PlayPlayerShotSound` runs every frame, `SoundTimer` is reloaded
to 6 before `UpdateSound` decrements it to 5. The channel 0 volume never
hits zero, so the shot tone runs continuously while the shield is on.

## Test it in Stella

```sh
stella hacks/SimpleInvaders-laser-shield.bin
```

Start a game (press fire at the start gate), then release all buttons:

```text
break UpdateShot
watch ShotY
watch EnemyY
watch EnemyExpl
run
```

- At the `UpdateShot` stop after `UpdateFire`, inspect `ShotY`: it is
  `$41`; step `SBC #3` and `STA ShotY` to see `$3E`.
- Move the ship; `ShotX` tracks `PlayerX + 3`.
- Let an enemy descend. When it reaches the shield rows, `CheckEnemyHit`
  sets `EnemyExpl = $18`; `ShotY` hides to `$FF` for the rest of that
  frame, then the next `UpdateFire` re-arms it at `$41`.

Try shooting the enemy at the top of the screen. You cannot: the shot
never travels past row 62. The shield only hits enemies that descend
into its window. That is the tactical trade of this hack and why it is
called a shield rather than rapid fire.

## Why it is safe

Both branches are two bytes, both replacements are two NOPs, and no
address moves. The shot's visual sprite is the single missile `ENAM0`;
the routine never needs more than one shot object, so overwriting
`ShotX`/`ShotY` each frame is safe. The only side effects are the
intentional ones: pinned shot, continuous shot sound, and the inability
to hit high enemies. The frame timing stays at 262 lines: each NOP pair
costs 4 cycles where a branch cost 2 or 3, adding only a few cycles
inside the overscan routine, well within its timer budget.

## Checkpoint

1. Which two branches are removed, and what condition does each test?
2. What `ShotY` value does the shield settle at after `UpdateShot`?
3. Why does the shot follow the ship horizontally?
4. Why can the shield hit only descending enemies?
5. Why does the shot sound stay on continuously?

## What you learned

| Concept | Evidence |
|---------|----------|
| Two-gate removal | `$F541` and `$F547` both NOPed |
| Update order matters | `UpdateFire` runs before `UpdateShot` |
| Pinned state | `$41 -> $3E` every frame |
| Intentional side effect | continuous sound timer reload |

## Exercises

1. Apply only the `$F547` patch (keep gate 1). Hold fire and observe the
   pinned shot; release fire and see it disappear. Explain both states.
2. Silence the shield by also NOPing `JSR PlayPlayerShotSound` at
   `$F554` (`20 58 F5` -> `EA EA EA`). What changes in `SoundTimer`?
3. Watch `EnemyExpl` when an enemy crosses the shield; how many rows of
   enemy descent trigger the hit?
4. Combine Laser Shield with Frozen Enemies. What happens to the shield?
5. Compare the feel of Auto-Fire and Laser Shield in Stella; write two
   sentences on which is more fun and why.

## Next

[Chapter 15 - Hack 06: Hyper Shot](chapter-15-hack-06-hyper-shot.md)
