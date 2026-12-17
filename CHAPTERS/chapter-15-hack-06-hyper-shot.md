# Chapter 15 - Hack 06: Hyper Shot

> **Before you start:** [Chapter 14 - Hack 05: Laser Shield](chapter-14-hack-05-laser-shield.md)
>
> **Goal:** make the shot climb 8 rows per frame instead of 3, and adjust
> the top-row guard so the faster step never underflows.

## What you'll build

A ROM whose shots travel 8 rows per frame, about 2.7 times faster than
the original 3 rows per frame. The shot reaches row 0 in 9 updates
instead of 22. Enemy hits still work because the step height matches the
enemy's 8-row window.

Example: [`examples/ch15/`](examples/ch15/).
Built ROM: `hacks/SimpleInvaders-hyper-shot.bin`.

## The finding

`UpdateShot` at `$F569` is a state machine with a step constant used in
two places:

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
```

Two operands hold the number 3:

```text
Address 1: $F573  CMP #$03  (operand at $F574)
Address 2: $F578  SBC #$03  (operand at $F579)
```

`CMP #3` / `BCC UpdateShot_SetTop` is the guard for the last few rows.
If `ShotY` is 0, 1, or 2, subtracting 3 would underflow to 253, 254, or
255. The guard sends those rows to `SetTop`, which stores 0 and lets the
next frame hide the shot. `SBC #3` is the actual motion.

If you raised only `SBC` to `#8`, a shot at row 3 through 7 would pass the
`CMP #3` guard, subtract 8, and underflow into the `$F8-$FF` range. The
shot would vanish upward incorrectly and run `CheckEnemyHit` with a
bogus row. The guard must change with the step: `CMP #8` sends rows 1
through 7 to `SetTop` and allows `SBC #8` only from row 8 upward.

## The edit

| Field | Value |
|-------|-------|
| Address 1 | `$F574` |
| Offset 1 | `$0574` |
| Old byte 1 | `03` |
| New byte 1 | `08` |
| Address 2 | `$F579` |
| Offset 2 | `$0579` |
| Old byte 2 | `03` |
| New byte 2 | `08` |

The new instructions are:

```text
F573  c9 08       CMP #0x8
F578  e9 08       SBC #0x8
```

## Apply it

```sh
cd CHAPTERS/examples/ch15
make
```

or:

```sh
python3 tools/patch_rom.py apply hyper-shot \
    roms/SimpleInvaders.bin /tmp/SimpleInvaders-hyper.bin
```

Expected changes:

```text
offset 0574: 03 -> 08
offset 0579: 03 -> 08
```

## Test it in Stella

```sh
stella hacks/SimpleInvaders-hyper-shot.bin
```

Use a breakpoint and a watchpoint on the shot row:

```text
break UpdateShot
watch ShotY
run
```

Fire one shot (or use Auto-Fire) and record the rows after each
`UpdateShot`:

```text
start  65  ($41)
step   57
step   49
step   41
step   33
step   25
step   17
step    9
step    1
guard   0   (SetTop)
hide   FF
```

Compare with the original ROM's rows: 65, 62, 59, ... 5, 2, 0, 255.
The Hyper Shot reaches row 1 in 8 updates and row 0 on its ninth; the
original reaches row 0 only on its twenty-second update.

Now confirm hit detection still works. Break at `CheckEnemyHit` and let
the enemy spawn somewhere under the shot column. The enemy occupies an
8-row window `[EnemyY, EnemyY + 7]`. Because the shot rows step by 8,
exactly one row in the descending sequence lands inside any 8-row window:
the vertical test `ShotY - EnemyY < 8` accepts it. You should see the
usual explosion and score increment.

## Why it is safe

Both edits change immediate operands only; every instruction stays the
same length and every branch target stays the same. The step equals the
enemy window height (8), so hit detection cannot skip past an enemy
during descent. The sound timer is still 6 frames, which is shorter than
the flight time (about 9 frames), so there is no timer underflow. If you
experiment with a step larger than 8, the shot can skip across an 8-row
enemy window between frames and miss; that is a good experiment and a
good reason the book chose 8.

## Checkpoint

1. Which two instructions contain the step constant, and where are their
   operands?
2. Why must the `CMP` guard change with the `SBC` step?
3. What happens if `CMP #3` stays at 3 while `SBC` becomes 8?
4. Why does an 8-row step still hit the 8-row enemy window?
5. How many updates does a Hyper Shot take to reach row 1?

## What you learned

| Concept | Evidence |
|---------|----------|
| Immediate operands | `C9 03` and `E9 03` share one constant |
| Guard coupling | compare threshold must be >= step |
| State-machine trace | `ShotY` sequence in Stella |
| Collision window | step 8 equals vertical hit window 8 |

## Exercises

1. Write down the full original `ShotY` sequence from 65 to `$FF`.
2. Try step 6 by changing both operands to `06`; verify hits still work.
3. Try changing only `SBC` to `10` and predict what happens at row 9.
   Test in Stella and explain the underflow.
4. Combine Hyper Shot with Auto-Fire and measure the time between
   launches.
5. Why is the shot sound unaffected by a faster shot? Check
   `PlayPlayerShotSound` and `UpdateSound`.

## Next

[Chapter 16 - Hack 07: Sniper Shot](chapter-16-hack-07-sniper-shot.md)
