# Preamble 6 - Stella

> **Before you start:** [Preamble 5 - Ghidra](preamble-05-ghidra.md)
>
> **Goal:** use Stella's debugger to test every static claim against the
> running machine.

## Run the ROM

```sh
stella roms/SimpleInvaders.bin
```

Stella 7.0 opens a window and runs the game. The backtick key (`` ` ``)
toggles the debugger. The debugger is the court of appeal: if Ghidra says
`HitPlayer` decrements `Lives` and Stella shows `Lives` staying at `03`
after a bomb hit, your reading of the code is wrong or your patch changed
the wrong byte.

## The debugger commands used in this book

| Command | What it does |
|---------|--------------|
| `break Label` | stop when the program counter reaches a label |
| `watch Label` | stop when a RAM variable changes |
| `step` | execute one instruction |
| `frame` | execute one whole frame |
| `dump` | show registers, RAM, and TIA state |
| `reset` | restart the machine |
| `run` | continue from a break |
| `list` | show the disassembly around the program counter |

Stella accepts symbols from a `.sym` file next to the ROM. The file
`roms/SimpleInvaders.sym` contains the 305 recovered names, so `break
HitPlayer` and `watch Lives` work without you typing addresses. Every
example Makefile copies that `.sym` file next to the built ROM.

```text
break HitPlayer
watch Lives
frame
step
dump
```

Typical sessions in this book:

- **Prove a routine runs**: `break HitPlayer`, then let a bomb hit the
  ship. The debugger stops at `$F623`.
- **Prove a variable changes**: `watch Lives`, then trigger a hit. The
  debugger stops when `$82` changes from `03` to `02`.
- **Measure a patch**: `break UpdateFire`, inspect `ShotY` with `dump`,
  step one frame with `frame`, and watch the new shot speed.
- **Prove an absence**: after the Invincible hack, `break HitPlayer` should
  never stop, because the `JSR HitPlayer` bytes are gone.

## Addresses and symbols

If a `.sym` file is missing, use the address instead of the name:

```text
break $f623
watch $82
```

The recovered symbol file is a convenience, not magic. It was produced
from `ghidra/symbols/SimpleInvaders.labels.txt`, the same map the listing
uses. If you rename a label in Ghidra you should export a new `.sym` file
or keep using the book's map.

## Command-line helps

Stella accepts a breakpoint and debugger start from the shell:

```sh
stella -debug -break $f623 hacks/SimpleInvaders-infinite-lives.bin
```

The debug run stays paused at the breakpoint until you continue. This is
useful when you want to land exactly on a routine instead of playing until
it happens.

## Reading state in the debugger

The debugger's `dump` command shows the CPU registers, the zero-page
variables, and the TIA registers. The numbers you will watch most in this
book are:

| Symbol | Address | Meaning |
|--------|---------|---------|
| `Lives` | `$82` | remaining lives |
| `Score` | `$80` | low two BCD score digits |
| `ScoreHi` | `$81` | hundreds BCD digit |
| `ShotY` | `$DA` | shot row; `$FF` means hidden |
| `EnemyX` / `EnemyY` | `$DB` / `$DC` | enemy position |
| `EnemyExpl` | `$E5` | explosion countdown |
| `BombY` | `$E7` | bomb row; `$FF` means hidden |
| `JetExpl` | `$D7` | player explosion countdown |

If you patch the ROM without changing instruction lengths, the addresses
of all variables and routines remain identical, so the same symbol file
works for every hack in the book.

## Stella as a test harness

The companion book's verification loop was: predict, build, observe. In
this book the loop becomes:

1. Read the disassembly in Ghidra and make a claim.
2. Set a breakpoint or watchpoint in Stella to observe the claim.
3. Apply a patch in Python.
4. Break or watch again and confirm the new behavior.
5. Record the bytes and the observed result in your notebook.

The debugger can also show you timing: the frame's scanline count at the
top of the debugger is a quick check that a code patch did not break the
262-line frame. All twelve hacks in this book keep every instruction
length intact, so the frame timing is unchanged; that is one reason the
edits are so safe.

## Checkpoint

1. Which key opens Stella's debugger?
2. Which command stops when a RAM variable changes?
3. Which command advances one frame?
4. How does Stella know what `Lives` means?
5. Why does the same `.sym` file work for every hack in the book?

## Exercises

1. Launch the original ROM in Stella, set `break HitPlayer`, and let a
   bomb land. Note the registers shown at the stop.
2. Set `watch $82` and trigger another hit. Which instruction changed it?
3. Launch a patched ROM from `hacks/` and run the same breakpoint; what
   changes?
4. Find `stella -debug -break` in `stella --help` and try it.

## Next

[Preamble 7 - The Reverse-Engineering Method](preamble-07-reverse-engineering-method.md)
