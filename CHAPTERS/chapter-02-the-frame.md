# Chapter 2 - The Frame

> **Before you start:** [Chapter 1 - First Look at the ROM](chapter-01-first-look.md)
>
> **Goal:** recover the five routines that own the 262-line frame and
> prove the boundary between them from the machine code.

## What you'll learn

- how `Start` hands control to `NextFrame`;
- how the four frame regions are built from `VSYNC`, `VBLANK`, `WSYNC`,
  `TIM64T`, and `INTIM`;
- how to recover `VerticalBlank`, `VisibleFrame`, and `UpdateGame` from
  the three `JSR`s in the frame loop;
- how to verify the frame live in Stella.

## Start, briefly

Chapter 1 left `Start` at `$F000` with four unknowns: the `JSR $F01E`
call, the two flags at `$EB`/`$EC`, the hide value at `$DC`, and the jump
to `$F0CF`. Read the startup tail of the listing again with fresh eyes:

```text
F00A  20 1e f0    JSR Initialize
F00D  a9 01       LDA #0x1
F00F  85 eb       STA GameState
F011  85 ec       STA ReleaseLock
F013  a9 ff       LDA #0xff
F015  85 dc       STA EnemyY
F017  a9 00       LDA #0x0
F019  85 de       STA EnemyCount
F01B  4c cf f0    JMP NextFrame
```

The names are already in the recovered map, and the bytes support them:
the program sets two variables to 1, loads `$FF` into a byte called `$DC`,
clears `$DE`, and jumps to `$F0CF`. `$F01E` is `Initialize` because the
call sits directly beneath `Start` and builds the initial game state.
`$F0CF` is `NextFrame` because it is the target of the final jump and the
loop below returns to it.

The frame's vocabulary is visible in the byte patterns before you even
know the labels:

- `STA WSYNC` (`85 02`) means scanline timing;
- `STA VSYNC` (`85 00`) starts vertical sync;
- writes to `VBLANK` (`85 01`) open and close the beam;
- `STA TIM64T` (`8D 96 02`) arms the interval timer;
- `LDA INTIM; BNE` (`AD 84 02; D0 FB`) waits for it.

## The frame loop at `$F0CF`

Here is `NextFrame` in full, with the recovered names:

```text
F0CF  4e 82 02    LSR SWCHB
F0D2  b0 03       BCS NextFrame_Run
F0D4  4c 00 f0    JMP Start
F0D7  a9 0e       LDA #0x0e
F0D9  85 02       STA WSYNC
F0DB  85 00       STA VSYNC
F0DD  4a          LSR A
F0DE  d0 f9       BNE $F0D9
F0E0  a9 02       LDA #0x2
F0E2  85 01       STA VBLANK
F0E4  a9 2b       LDA #0x2b
F0E6  85 02       STA WSYNC
F0E8  8d 96 02    STA TIM64T
F0EB  20 14 f1    JSR VerticalBlank
F0EE  ad 84 02    LDA INTIM
F0F1  d0 fb       BNE $F0EE
F0F3  85 02       STA WSYNC
F0F5  a9 00       LDA #0x0
F0F7  85 01       STA VBLANK
F0F9  20 00 f3    JSR VisibleFrame
F0FC  a9 02       LDA #0x2
F0FE  85 01       STA VBLANK
F100  a9 22       LDA #0x22
F102  85 02       STA WSYNC
F104  8d 96 02    STA TIM64T
F107  20 03 f4    JSR UpdateGame
F10A  ad 84 02    LDA INTIM
F10D  d0 fb       BNE $F10A
F10F  85 02       STA WSYNC
F111  4c cf f0    JMP NextFrame
```

Read it region by region.

### The console reset check

`LSR SWCHB` shifts the console switch byte right. The reset switch's bit
lands in the carry, and `BCS NextFrame_Run` skips the restart unless reset
was pressed. If reset was pressed, `JMP Start` restarts the machine
without power-cycling it. This is a console-switch test, not game logic.
`[Stella]`

### VSYNC

`LDA #$0E; STA WSYNC; STA VSYNC` releases the beam at the start of a line
and sets vertical sync. The `LSR A` / `BNE` loop counts down from `$0E`
to zero, feeding the sync circuit the required lines. This is the
`VERTICAL_SYNC` macro from the companion book, expanded inline. `[Stella]`

### VBLANK and the timer

`LDA #$02; STA VBLANK` turns the beam off for 37 blank lines. `LDA #$2B`
loads 43, the value written to `TIM64T`; the RIOT counts 43 intervals of
64 clocks, which spans the 37 lines with a little margin. `JSR
VerticalBlank` runs while the beam is off. When the timer reaches zero
(`INTIM` reads zero, `BNE` falls through), the program writes `WSYNC`,
clears `VBLANK`, and moves to the picture. `[Stella]` `[TIA Notes]`

### The visible picture

`JSR VisibleFrame` draws the HUD and the playfield/sprite rows while the
beam is on. It takes about 192 scanlines. There is no timer here because
the kernel itself is paced line by line with `WSYNC`.

### Overscan and update

`LDA #$02; STA VBLANK` turns the beam off again. `LDA #$22` loads 34 for
`TIM64T`, covering the 29 overscan lines. `JSR UpdateGame` runs the game
logic for this frame: random step, input, movement, shots, bombs, sound.
When `INTIM` reaches zero, `WSYNC` lines up the next frame and `JMP
NextFrame` repeats forever. `[Stella]`

## The call graph falls out

The three `JSR`s inside the frame loop name three functions:

| Address | Name | Recovered from |
|---------|------|----------------|
| `$F114` | `VerticalBlank` | `JSR` while `VBLANK` is on and the timer runs |
| `$F300` | `VisibleFrame` | `JSR` after `VBLANK` is cleared, before overscan |
| `$F403` | `UpdateGame` | `JSR` during overscan |

Each routine is bounded by its `RTS` and the next `JSR` target. The full
28-function call graph is recovered in Chapter 3; for now, follow these
three functions one level down and write down every `JSR` target you see.
You will find:

```text
VerticalBlank -> SelectSprites, PrepareHud, SetObjectXPos
VisibleFrame  -> DrawHudLine (called many times)
UpdateGame    -> UpdateRandom, ReadInput, GameOverInput, SpawnWave,
                 SpawnEnemy, UpdatePlayer, UpdateFire, UpdateShot,
                 UpdateBomb, UpdateEnemies, UpdateSound
```

That is already twelve of the game's routines. The upper-level routines
visible in `Initialize` and the sound and collision helpers will complete
the map.

## The frame as a timeline

```text
F0CF NextFrame
  |
  +-- VSYNC: 3 lines, STA WSYNC / STA VSYNC loop
  +-- VBLANK on, TIM64T=$2B, JSR VerticalBlank  ($F114)
  +-- wait INTIM, WSYNC, VBLANK off
  +-- JSR VisibleFrame                           ($F300)
  +-- VBLANK on, TIM64T=$22, JSR UpdateGame      ($F403)
  +-- wait INTIM, WSYNC, JMP NextFrame
```

The two timer values, `$2B` (43) and `$22` (34), are the frame's budget
receipts. If a patch adds calls to `UpdateGame`, this is where you check
whether the overscan still fits. None of the book's byte patches add
instructions, so the budget never changes.

## Test the frame in Stella

Run the original ROM and use these breakpoints and commands:

```text
break NextFrame
break VerticalBlank
break VisibleFrame
break UpdateGame
run
```

Each frame passes through all four. Use `frame` in the debugger and watch
the status line's scanline count: a steady 262 confirms the frame is
intact. Then watch the timer values change as the code passes:

```text
break VerticalBlank
run
dump
```

Inspect `INTIM` and the CPU registers at each stop. The debugger's symbol
file names the routines, so you can follow the picture phase by phase
without remembering an address.

## Checkpoint

1. Which instruction tests the console reset switch, and where does it
   jump on a reset?
2. What are the two `TIM64T` values and the frame regions they cover?
3. Which three `JSR`s divide the frame into its work phases?
4. Why does `VisibleFrame` have no `INTIM` wait?
5. Which addresses are `VerticalBlank`, `VisibleFrame`, and `UpdateGame`?

## What you learned

| Concept | Evidence in the ROM |
|---------|---------------------|
| Reset test | `LSR SWCHB` / `BCS` at `$F0CF` |
| VSYNC | `STA VSYNC` loop at `$F0D9` |
| VBLANK 37 lines | `LDA #$2B; STA TIM64T` |
| Picture | `JSR $F300` after `VBLANK` cleared |
| Overscan 29 lines | `LDA #$22; STA TIM64T`, `JSR $F403` |

## Exercises

1. Write out the full `NextFrame` listing from `ghidra/analysis/` and
   annotate every line with its hardware meaning.
2. Use Stella to measure the time between `VerticalBlank` and
   `VisibleFrame` with `frame` and stepping.
3. Find the `JMP Start` inside `NextFrame`; explain what console action
   reaches it.
4. Predict what happens if `LDA #$2B` were changed to `#30`; which frame
   region would overflow?

## Next

[Chapter 3 - Naming the Routines](chapter-03-naming-the-routines.md)
