# Chapter 13 - Hack 04: Auto-Fire

> **Before you start:** [Chapter 12 - Hack 03: One-Life Run](chapter-12-hack-03-one-life-run.md)
>
> **Goal:** erase the fire-button test in `UpdateFire` so the ship fires
> whenever the shot slot is free.

## What you'll build

A ROM that fires automatically. You never need to press the fire button;
as soon as a shot leaves the top of the screen and `ShotY` returns to
`$FF`, the next frame launches a new shot. The fire button still has no
effect on anything else.

Example: [`examples/ch13/`](examples/ch13/).
Built ROM: `hacks/SimpleInvaders-auto-fire.bin`.

## The finding

`UpdateFire` at `$F53D` has two gates:

```text
F53D  a5 f0       LDA Input
F53F  29 08       AND #0x8
F541  f0 14       BEQ UpdateFire_Done     ; gate 1: fire button
F543  a5 da       LDA ShotY
F545  c9 ff       CMP #0xff
F547  d0 0e       BNE UpdateFire_Done     ; gate 2: shot slot busy
F549  a5 d3       LDA PlayerX
F54B  18          CLC
F54C  69 03       ADC #0x3
F54E  85 d9       STA ShotX
F550  a9 41       LDA #0x41
F552  85 da       STA ShotY
F554  20 58 f5    JSR PlayPlayerShotSound
F557  60          RTS
```

Gate 1 is the `BEQ` at `$F541`. The branch is two bytes: opcode `F0`
(`BEQ`) and signed offset `14` (+20). If `Input & $08` is zero (button
not pressed), the branch skips the launch sequence and returns.

Replace those two bytes with `EA EA`. The `AND #$08` executes and sets
the flags, but no branch consumes them; execution always falls through to
the `LDA ShotY` gate.

```text
Address:  $F541
Bytes:    F0 14
Meaning:  BEQ UpdateFire_Done  (skip launch when fire is not pressed)
Offset:   $0541
```

## The edit

| Field | Value |
|-------|-------|
| Address | `$F541` |
| File offset | `$0541` |
| Old bytes | `F0 14` |
| New bytes | `EA EA` |

## Apply it

```sh
cd CHAPTERS/examples/ch13
make
```

or:

```sh
python3 tools/patch_rom.py apply auto-fire \
    roms/SimpleInvaders.bin /tmp/SimpleInvaders-auto-fire.bin
```

Expected change:

```text
offset 0541: f0 14 -> ea ea
```

## Test it in Stella

```sh
stella hacks/SimpleInvaders-auto-fire.bin
```

Break at `PlayPlayerShotSound`, the routine that only runs on a launch:

```text
break PlayPlayerShotSound
break UpdateFire
watch ShotY
run
```

The start gate still needs one fire press (or use `GameOverInput` as
normal). Once the game enters the playing state:

1. On the first playing frame, `UpdateFire` passes gate 1 because the
   branch is gone.
2. `ShotY` is `$FF`, so gate 2 also passes. `ShotX`, `ShotY = $41`, and
   `PlayPlayerShotSound` run automatically.
3. While the shot is in flight, `ShotY != $FF`, so gate 2 branches to
   `UpdateFire_Done`; nothing is launched early.
4. When the shot reaches `$00` it hides; on the next frame `ShotY == $FF`
   and a fresh shot launches.

Watch `ShotY` across frames: it counts down by 3 from `$41`, becomes
`$FF` after the top, then jumps back to `$41` on the next frame. The
cadence is automatic.

Move the ship with the joystick: `UpdatePlayer` is unaffected. Hold or
release the fire button: firing continues identically because the button
bit is no longer consulted.

## Why it is safe

After the two NOPs, `LDA ShotY` at `$F543` sets the flags for `CMP #$FF`
and `BNE`, so the flags left by `AND #$08` do not matter. Gate 2 still
protects the single missile slot, so `UpdateFire` never creates
overlapping shots or corrupts `ShotX`/`ShotY`. The branch offset byte
`$14` is consumed as part of the second NOP; no instruction boundaries
move. The two NOPs take 4 cycles where the original branch took 2 or 3,
adding at most 2 cycles to the overscan routine; that is well within the
29-line timer budget.

## Checkpoint

1. Which branch is gate 1, and which condition does it test?
2. What two bytes replace `F0 14`?
3. Why does the fire button no longer matter after the patch?
4. What still prevents a second shot from launching while one is in
   flight?
5. Which routine proves a launch happened in the debugger?

## What you learned

| Concept | Evidence |
|---------|----------|
| Branch neutralization | `BEQ` + offset -> `EA EA` |
| Fall-through control | next instruction always runs |
| Preserved gate | the `ShotY == $FF` check still runs |
| Dynamic proof | `break PlayPlayerShotSound` fires without input |

## Exercises

1. In the original ROM, set `break PlayPlayerShotSound` and try to get
   there without pressing fire. Confirm you cannot.
2. In the Auto-Fire ROM, hold the joystick left and right; confirm
   movement and firing are independent.
3. Predict what happens if you replace `F0 14` with `D0 14` (`BNE`)
   instead of NOPs. Test it in Stella.
4. Find the `JSR PlayPlayerShotSound` at `$F554`; what would NOPing it
   change in this hack?
5. Compare Auto-Fire with Chapter 14's Laser Shield before reading it:
   what single extra gate does Laser Shield remove?

## Next

[Chapter 14 - Hack 05: Laser Shield](chapter-14-hack-05-laser-shield.md)
