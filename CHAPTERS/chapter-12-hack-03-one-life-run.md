# Chapter 12 - Hack 03: One-Life Run

> **Before you start:** [Chapter 11 - Hack 02: Invincible](chapter-11-hack-02-invincible.md)
>
> **Goal:** change a single immediate byte in `Initialize`, prove the
> HUD handles it, and learn why values above three do not.

## What you'll build

A ROM that starts every new game with one life instead of three: a
one-hit challenge run. All other mechanics stay original.

Example: [`examples/ch12/`](examples/ch12/).
Built ROM: `hacks/SimpleInvaders-one-life.bin`.

## The finding

`Start` calls `Initialize` at `$F00A`. `Initialize` resets the game
state, score, timers, and lives:

```text
F03A  a9 03       LDA #0x3
F03C  85 82       STA Lives
```

The immediate byte is the starting-life constant. The instruction is
three bytes:

```text
Address:  $F03A
Bytes:    A9 03
Meaning:  LDA #3
Offset:   $003A
Operand:  $F03B  (file offset $003B)
```

Change the operand at `$F03B` from `03` to `01`, leaving the opcode and
the `STA Lives` store untouched:

```text
F03A  a9 01       LDA #0x1
F03C  85 82       STA Lives
```

Because `GameOverInput` calls the same `Initialize` routine at `$F4C8`
after a restart, the one-life rule applies to every new game, not just
the first one.

## The edit

| Field | Value |
|-------|-------|
| Address | `$F03B` |
| File offset | `$003B` |
| Old byte | `03` |
| New byte | `01` |

This is a one-byte hack. The instruction is still `LDA #1`, the same
three bytes long.

## Apply it

```sh
cd CHAPTERS/examples/ch12
make
```

or:

```sh
python3 tools/patch_rom.py apply one-life \
    roms/SimpleInvaders.bin /tmp/SimpleInvaders-one-life.bin
```

Expected change:

```text
offset 003B: 03 -> 01
```

## Test it in Stella

```sh
stella hacks/SimpleInvaders-one-life.bin
```

Set a start-of-game watch:

```text
break Initialize
watch Lives
run
```

Step past `STA Lives` at `$F03C`; `Lives` is `01`. Let the start gate
clear and press fire. The HUD's right side shows one lives bar, because
`PrepareHud` uses `Lives * 2` as an index into `LivesBars`:

```text
Lives = 1 -> index 2 -> %10000000, $0E  -> one bar
Lives = 3 -> index 6 -> %10101000, $0E  -> three bars
```

Now let one bomb hit the ship. The original sequence runs:

1. `HitPlayer` sets `JetExpl = 24` and decrements `Lives` to `00`.
2. The explosion counts down in `UpdateGame`.
3. When `JetExpl` reaches zero, `LDA Lives; BEQ UpdateGame_GameOver`
   (`$F419`/`$F41B`) takes the game-over branch.
4. `GameState` becomes 1, `GameOverTimer` loads 60.
5. Release and press fire to restart; `Initialize` sets `Lives` back to
   `01`.

## Why four lives would be a data bug

`PrepareHud` reads the lives pattern with:

```text
F26E  a5 82       LDA Lives
F270  0a          ASL A
F271  a8          TAY
F272  b9 52 f7    LDA LivesBars,Y
```

`LivesBars` at `$F752` has exactly four pattern bytes, for lives 0, 1,
2, and 3:

```text
00 0E   80 0E   A0 0E   A8 0E
^  ^    ^  ^    ^  ^    ^  ^
0  color 1      2      3
```

For `Lives = 4`, `Y = 8`, and `LDA LivesBars,Y` reads address `$F75A`,
which is `BlankSprite` (all zeros). The bars vanish or become wrong
patterns; for higher values the read walks into `PlayerShip`. The game
logic would still count lives correctly, but the HUD would lie. One life
is inside the table; that is why this hack is clean.

## Test the boundary

In Stella, set `Lives` to `04` with the debugger and inspect
`HudRPF1` after the next `PrepareHud`. Compare with `Lives` at `01`, `02`,
and `03`. You will see the pattern read move outside `LivesBars`. This is
the data-bound lesson from Chapter 5 in action.

## Checkpoint

1. Which routine loads the starting lives, and at what address?
2. Which byte changes, and what is its file offset?
3. Why does the change survive a game restart?
4. How many lives bars appear with one life?
5. Why is `Lives = 4` a HUD bug instead of a clean configuration?

## What you learned

| Concept | Evidence |
|---------|----------|
| Immediate operand patch | change the byte after `A9`, not the opcode |
| Shared initializer | `Start` and `GameOverInput` both call `Initialize` |
| Table bounds | `LivesBars` has 4 pairs, indexed by `Lives * 2` |
| HUD verification | watch `HudRPF1` after `PrepareHud` |

## Exercises

1. Build a Two-Life patch (`03 -> 02`) and verify the HUD shows two bars.
2. Set `Lives` to `04` in Stella and dump `HudRPF1`; explain the values
   from the data map.
3. Find all references to `Lives` in `ghidra-listing.txt`; list every
   instruction that reads or writes it.
4. Combine One-Life Run with Invincible (comma-separated patch names) and
   explain why the result is a no-death run with one HUD bar.
5. Design (on paper) a five-lives HUD fix that would need a new lives
   table; how many bytes would the table need?

## Next

[Chapter 13 - Hack 04: Auto-Fire](chapter-13-hack-04-auto-fire.md)
