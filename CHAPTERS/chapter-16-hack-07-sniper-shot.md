# Chapter 16 - Hack 07: Sniper Shot

> **Before you start:** [Chapter 15 - Hack 06: Hyper Shot](chapter-15-hack-06-hyper-shot.md)
>
> **Goal:** widen the horizontal hit test in `CheckEnemyHit` from ten
> pixels to the full 8-bit range, leaving only the vertical window in
> charge of hits.

## What you'll build

A ROM where a shot hits any enemy in the vertical window regardless of
the ship's horizontal alignment. You still have to time the shot so the
enemy is at the right row, but you never have to line up columns.

Example: [`examples/ch16/`](examples/ch16/).
Built ROM: `hacks/SimpleInvaders-sniper-shot.bin`.

## The finding

`CheckEnemyHit` at `$F58A` computes the absolute horizontal distance
between `ShotX` and `EnemyX`:

```text
F592  a5 d9       LDA ShotX
F594  38          SEC
F595  e5 db       SBC EnemyX
F597  b0 04       BCS CheckEnemyHit_Pos
F599  49 ff       EOR #0xff
F59B  69 01       ADC #0x1
F59D  c9 0a       CMP #0xa
F59F  b0 33       BCS CheckEnemyHit_No
```

After the optional negation, `A` holds an unsigned distance in `0..255`.
`CMP #$0A; BCS CheckEnemyHit_No` rejects distances of 10 or more. The
immediate is the tolerance:

```text
Address:  $F59D
Bytes:    C9 0A
Meaning:  CMP #10
Offset:   $059D
Operand:  $F59E  (file offset $059E)
```

Change the operand to `$FF`. Then `CMP #$FF; BCS CheckEnemyHit_No` only
rejects a distance of 255. In SimpleInvaders the ship and enemy live in
bounded columns (ship 1..152, shot up to 155, enemy 0..152), so the
distance can never reach 255. The horizontal test passes for every shot.

## The edit

| Field | Value |
|-------|-------|
| Address | `$F59E` |
| File offset | `$059E` |
| Old byte | `0A` |
| New byte | `FF` |

## Apply it

```sh
cd CHAPTERS/examples/ch16
make
```

or:

```sh
python3 tools/patch_rom.py apply sniper-shot \
    roms/SimpleInvaders.bin /tmp/SimpleInvaders-sniper.bin
```

Expected change:

```text
offset 059E: 0a -> ff
```

Check the instruction:

```sh
xxd -s 0x59d -l 4 hacks/SimpleInvaders-sniper-shot.bin
```

```text
0000059d: c9ff b033  ....
```

`C9 FF` is `CMP #$FF`; `B0 33` is the unchanged `BCS` miss branch.

## Test it in Stella

```sh
stella hacks/SimpleInvaders-sniper-shot.bin
```

Use the collision routine as the breakpoint:

```text
break CheckEnemyHit
watch EnemyExpl
watch Score
run
```

Move the ship to the far left or far right of the playfield, away from
the enemy's column, and fire while an enemy is descending:

1. The debugger stops at `CheckEnemyHit`.
2. Step through the horizontal subtraction and negation. The distance
   might be 60 or 100, far above the original limit of 10.
3. Step over `CMP #$FF` / `BCS`. The carry is clear, so the branch is
   not taken.
4. Continue to the vertical test. When the shot is in the enemy's
   eight-row window, `EnemyExpl` becomes `$18` and the score increments.

The vertical test is unchanged and still real:

```text
F5A1  a5 da       LDA ShotY
F5A3  38          SEC
F5A4  e5 dc       SBC EnemyY
F5A6  c9 08       CMP #0x8
F5A8  b0 2a       BCS CheckEnemyHit_No
```

A shot that is above the enemy or more than eight rows below it still
misses. That is the difference between "sniper" and "every shot always
wins": this hack is a horizontal aim assist, not a vertical one.

## Why it is safe

The patch changes one immediate byte; every instruction length, branch
target, and variable address stays the same. The `CMP #$FF` still sets
the carry correctly for the branch. No table is touched. The only
gameplay change is that horizontal alignment no longer gates a hit,
which makes the game easier by design.

## Checkpoint

1. Which routine contains the horizontal hit test?
2. What is the difference between `CMP #10` and `CMP #$FF`?
3. Why can the horizontal distance never reach 255 in this game?
4. Which second test still decides whether a shot hits?
5. What does `BCS CheckEnemyHit_No` mean after `CMP #$FF`?

## What you learned

| Concept | Evidence |
|---------|----------|
| Tolerance immediate | `C9 0A` at `$F59D` |
| Unsigned width trick | `CMP #$FF` makes all real distances pass |
| Unchanged second test | vertical `CMP #8` window remains |
| Debugger proof | break `CheckEnemyHit`, watch `EnemyExpl` |

## Exercises

1. Try `CMP #$28` (40 pixels) as a gentler aim assist and compare hit
   rates in Stella.
2. Also change the vertical tolerance at `$F5A6`/`$F5A7` from 8 to 32.
   What new behavior appears, and what side effect does a too-large
   vertical tolerance have?
3. Write a one-sentence explanation of why a distance of 255 would still
   miss if positions were unbounded.
4. Combine Sniper Shot with Frozen Enemies and explain why the game
   becomes a shooting gallery.
5. Find the hurtbox check in `UpdateBomb` (`CMP #10` at `$F612`); does
   the Sniper patch affect bombs? Why not?

## Next

[Chapter 17 - Hack 08: Score x10](chapter-17-hack-08-score-x10.md)
