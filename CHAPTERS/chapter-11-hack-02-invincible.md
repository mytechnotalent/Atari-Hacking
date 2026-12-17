# Chapter 11 - Hack 02: Invincible

> **Before you start:** [Chapter 10 - Hack 01: Infinite Lives](chapter-10-hack-01-infinite-lives.md)
>
> **Goal:** stop the bomb collision call instead of stopping the life
> decrement, and understand the difference between the two hacks.

## What you'll build

A ROM where bombs pass through the ship. There is no explosion, no sound,
no life loss, and no respawn: the ship stays visible and controllable
through every bomb.

The example lives in [`examples/ch11/`](examples/ch11/) and the built ROM
is `hacks/SimpleInvaders-invincible.bin`.

## The finding

In Chapter 7 you recovered `UpdateBomb` at `$F5ED`. Its hit branch ends
with a call to `HitPlayer`:

```text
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
```

The horizontal test is the same absolute-distance test used by
`CheckEnemyHit`: subtract, negate on borrow, accept distances under 10.
When the test passes and the bomb is inside the player's row window, the
routine calls `HitPlayer`. That call at `$F616` is the only call to
`HitPlayer` in the cartridge.

```text
Address:  $F616
Bytes:    20 23 F6
Meaning:  JSR HitPlayer
Offset:   $0616
```

Erase the call and the bomb still moves, still tests its coordinates,
and still disappears at the ground; it simply never reaches the damage
sequence.

## The edit

| Field | Value |
|-------|-------|
| Address | `$F616` |
| File offset | `$0616` |
| Old bytes | `20 23 F6` (`JSR HitPlayer`) |
| New bytes | `EA EA EA` (three `NOP`s) |

A `JSR` is three bytes, so it takes three `EA` bytes. Replacing only two
would leave `F6` as the opcode of the next instruction and almost
certainly crash or corrupt state.

## Apply it

```sh
cd CHAPTERS/examples/ch11
make
```

or:

```sh
python3 tools/patch_rom.py apply invincible \
    roms/SimpleInvaders.bin /tmp/SimpleInvaders-invincible.bin
```

Expected change:

```text
offset 0616: 20 23 f6 -> ea ea ea
```

Check with `xxd`:

```sh
xxd -s 0x616 -l 6 hacks/SimpleInvaders-invincible.bin
```

```text
00000616: eaea ea60 c94b
```

The three `EA` bytes are followed by the original `60` (`RTS`) at `$F619`.

## Test it in Stella

```sh
stella hacks/SimpleInvaders-invincible.bin
```

Set a breakpoint on `HitPlayer` and watch the explosion byte:

```text
break HitPlayer
watch JetExpl
run
```

Let a bomb descend through the ship's column. In the original ROM the
breakpoint stops at `$F623`. In the Invincible ROM it never stops, even
when the bomb crosses the ship's rows. Watch the bomb:

1. `BombY` increments every frame through rows `$42`..`$49`.
2. `JSR HitPlayer` is gone, so no branch enters `HitPlayer`.
3. `BombY` reaches row `$4B` (75) and the ground branch hides it with
   `$FF`.

`JetExpl` stays `00`, `Lives` stays `03`, and `PlayerX`/`Input` keep
responding normally.

## Infinite Lives vs Invincible

Both hacks prevent game over, but they produce different games:

| Behavior | Infinite Lives | Invincible |
|----------|----------------|------------|
| Bomb touches ship | `HitPlayer` runs | nothing happens |
| Ship explodes | yes, 24 frames | no |
| Explosion sound | yes | no |
| Ship hides during respawn | yes, 30 frames | no |
| `Lives` value | stays 3 | stays 3 |
| Game over | impossible | impossible |
| Bomb behavior | hidden on hit by `HitPlayer` | continues to ground |

Infinite Lives preserves the arcade rhythm of dying and respawning; it
just never ends the game. Invincible removes the damage event entirely.
Neither hack changes the game's frame timing.

## Why it is safe

After the NOPs, the next instruction is `RTS` at `$F619`. The `RTS`
returns to `UpdateGame`; the caller does not use `A` or the flags from
`UpdateBomb` after the call. The original `JSR` took six cycles; three
NOPs take six cycles, so even the cycle count is identical. No data or
register layout changes.

## Checkpoint

1. Which routine calls `HitPlayer`, and at what address?
2. Why does the patch need three `NOP`s instead of two?
3. What happens to a bomb after it passes through the ship?
4. Which variables stay unchanged in the Invincible hack?
5. Give one visible difference between Infinite Lives and Invincible.

## What you learned

| Concept | Evidence |
|---------|----------|
| Call-site patch | NOP a `JSR` instead of rewriting the callee |
| 3-byte erasure | `20 23 F6` -> `EA EA EA` |
| Side-effect comparison | explosion and sound disappear with the call |
| Cycle budget | `JSR` (6) = three `NOP`s (2+2+2) |

## Exercises

1. Find every reference to `HitPlayer` in `ghidra-listing.txt`; confirm
   `$F616` is the only call.
2. Make an alternative Invincible patch by changing the first byte of
   `HitPlayer` at `$F623` to `60` (`RTS`). What are the side effects?
3. In Stella, watch `BombY` on the Invincible ROM and write down the
   frames when it passes rows 66 through 75.
4. Combine Invincible with Auto-Fire from Chapter 13 and play one wave.
5. Explain why erasing the call is safer than erasing the decrement if
   you also want the explosion sound to stop.

## Next

[Chapter 12 - Hack 03: One-Life Run](chapter-12-hack-03-one-life-run.md)
