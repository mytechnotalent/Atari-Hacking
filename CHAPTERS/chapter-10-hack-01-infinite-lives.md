# Chapter 10 - Hack 01: Infinite Lives

> **Before you start:** [Chapter 9 - The Recovered Analysis](chapter-09-the-recovered-analysis.md)
>
> **Goal:** find the single instruction that removes a life, erase it
> safely, and prove the new behavior in Stella.

## What you'll build

A ROM where the ship still explodes, still respawns, and still clears an
in-flight shot and bomb on impact, but `Lives` never decreases. Because
the game-over check looks for `Lives == 0`, game over never arrives.

The complete patched ROM is built by
[`examples/ch10/Makefile`](examples/ch10/Makefile) and is also available
as `hacks/SimpleInvaders-infinite-lives.bin`.

## The finding

From Chapter 4, `Lives` is at `$82`. From Chapter 7, the only routine
that writes it is `HitPlayer` at `$F623`:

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

The target is the two-byte instruction at `$F62F`:

```text
Address:  $F62F
Bytes:    C6 82
Meaning:  DEC Lives
Offset:   $062F  (F62F - F000)
```

The two guards above it return if the player is already exploding
(`JetExpl != 0`) or still in respawn protection (`Respawn != 0`). The
next four stores start the explosion and hide the shot and bomb. The
`DEC Lives` sits right in the middle of the damage sequence. The game
over decision is not inside `HitPlayer`; it is in `UpdateGame` after the
explosion countdown:

```text
F419  a5 82       LDA Lives
F41B  f0 0b       BEQ UpdateGame_GameOver
```

So removing the decrement makes `Lives` stay at 3 forever, and the
`BEQ` at `$F41B` is never taken.

## The edit

| Field | Value |
|-------|-------|
| Address | `$F62F` |
| File offset | `$062F` |
| Old bytes | `C6 82` (`DEC Lives`) |
| New bytes | `EA EA` (`NOP` / `NOP`) |

Two `EA` bytes occupy exactly the same two bytes as `DEC Lives`. The
instruction length, all following addresses, and every branch target stay
unchanged, so the recovered symbol file remains valid.

## Apply it

Build the chapter example:

```sh
cd CHAPTERS/examples/ch10
make
```

Or apply the named patch directly from the repository root:

```sh
python3 tools/patch_rom.py apply infinite-lives \
    roms/SimpleInvaders.bin /tmp/SimpleInvaders-lives.bin
```

The patcher prints the changed offset and the new SHA-256:

```text
offset 062F: c6 82 -> ea ea
sha256: 169421ff1e1de29a9525ff9588b33e36c846b90d20e8c6af5d6a47c39755f08d
```

Check the bytes with `xxd`:

```sh
xxd -s 0x62f -l 4 hacks/SimpleInvaders-infinite-lives.bin
```

```text
0000062f: eaea a9ff  ....
```

The `EA EA` replace `C6 82`; the `A9 FF` that follows is untouched
(`LDA #$FF` for hiding the shot).

## Test it in Stella

```sh
stella hacks/SimpleInvaders-infinite-lives.bin
```

The `.sym` file beside the ROM gives the debugger names. Press fire to
start, then set up a hit:

```text
break HitPlayer
watch Lives
run
```

Let a bomb hit the ship. The debugger stops at `$F623`:

1. Step through `HitPlayer`. Before `$F62F`, `Lives` is `03`.
2. Step past `$F62F`. The two NOPs execute; `Lives` stays `03`.
3. Continue. `JetExpl` becomes `$18` and the ship still explodes.
4. When the explosion countdown reaches zero, `UpdateGame` sees
   `Lives != 0` and respawns the ship after `Respawn` counts down.
5. Repeat as many times as you like. `Lives` stays `03` and `GameState`
   never becomes `01`.

Compare the original and the hack side by side:

| Action | Original | Infinite Lives |
|--------|----------|----------------|
| Bomb overlap | `HitPlayer` runs | `HitPlayer` runs |
| Explosion and sound | yes | yes |
| `Lives` after hit | `03 -> 02` | `03 -> 03` |
| Game over after three hits | yes | never |

## Why it is safe

The two NOPs leave the accumulator and flags exactly as the previous
`STA JetExpl` left them. The next instruction is `LDA #$FF`, which loads
both `A` and the flags for the two `STA` hides anyway. The original `DEC
Lives` took five cycles; two NOPs take four, saving one CPU cycle inside
overscan. The frame's timer budget has slack, and a one-cycle change
cannot move a scanline boundary. The patch does not touch data, so no
table bounds change.

## Checkpoint

1. What is the address and file offset of `DEC Lives`?
2. What two bytes replace it?
3. Why does removing the decrement also prevent game over?
4. What still happens after the patch when a bomb hits the ship?
5. Why does the same-length patch keep the `.sym` file valid?

## What you learned

| Step | Result |
|------|--------|
| Locate `Lives` write reference | `HitPlayer` at `$F62F` |
| Record expected bytes | `C6 82` |
| Choose replacement | `EA EA` |
| Build and hash | patcher verifies old bytes, reports new hash |
| Observe | `Lives` stays `03`, explosion still plays |

## Exercises

1. Run `python3 tools/patch_rom.py info infinite-lives` and copy its
   table into your notebook.
2. In Stella, set `watch Lives` on the original ROM, then on the hack.
   Record every stop and compare.
3. Look at `UpdateGame_GameOver` at `$F428`. Which instructions can still
   be reached after Infinite Lives?
4. Make a copy of the patch definition and change the replacement to
   `C6 82` (no change); explain why the patcher accepts it but the hash
   equals the original.
5. Predict what happens if you replace `DEC Lives` with `EA EA` and also
   set the starting lives to 1. Test it with the One-Life patch on paper
   before reading Chapter 12.

## Next

[Chapter 11 - Hack 02: Invincible](chapter-11-hack-02-invincible.md)
