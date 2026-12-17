# Chapter 22 - Capstone: The Deluxe Edition

> **Before you start:** [Chapter 21 - Hack 12: Neon Arena](chapter-21-hack-12-neon-arena.md)
>
> **Goal:** compose the individual hacks into a final Deluxe ROM, rebuild
> every hack from the reference binary, and close the book with a
> verification checklist.

## What you'll build

A Deluxe ROM that combines six hacks with no overlapping byte edits:

| Patch | Address | Effect |
|-------|---------|--------|
| Infinite Lives | `$F62F` | `DEC Lives` -> `NOP NOP` |
| Auto-Fire | `$F541` | fire gate `BEQ` -> `NOP NOP` |
| Hyper Shot | `$F574`, `$F579` | `#3` -> `#8` in the shot guard and step |
| Sniper Shot | `$F59E` | horizontal tolerance `10` -> `255` |
| Blue Ship | `$F76B` | ship color `$1E` -> `$8E` |
| Neon Arena | `$FB00-$FB15` | new 22-byte level table |

Seven byte regions, all data or same-length instruction operands. Every
routine and variable address remains identical, so the recovered
`.sym` file still names every breakpoint.

Example: [`examples/ch22/`](examples/ch22/).
Built ROM: `hacks/SimpleInvaders-deluxe.bin`.

## Why these six

The book has twelve single hacks. The capstone picks six that complement
each other:

- **Infinite Lives + Auto-Fire + Hyper Shot + Sniper Shot**: an arcade
  easy-mode shooter that still looks and feels like SimpleInvaders.
- **Blue Ship + Neon Arena**: a clear visual identity using both code
  data links you learned (record offset 8 and the level table).

Two hacks are deliberately left out:

- **Laser Shield** conflicts in logic with Auto-Fire: both edit `$F541`
  (the same bytes with the same replacement, so the patcher would
  tolerate them), but Laser Shield also edits `$F547` and pins the shot
  at row 62, which defeats Hyper Shot and Sniper Shot. Pick one firing
  style.
- **Invincible**, **No Bombs**, and **Frozen Enemies** change the
  challenge too much for a Deluxe play set; they are better as separate
  modes or as your own custom composition.

The patcher's composition rule is simple: apply the edits of each
component in order. If the current bytes already equal the replacement,
the edit is a no-op (this is how overlapping identical edits such as
`$F541` compose). If the bytes differ from both expected and
replacement, the patcher refuses with an error.

## Build it

```sh
cd CHAPTERS/examples/ch22
make
```

or:

```sh
python3 tools/patch_rom.py apply deluxe \
    roms/SimpleInvaders.bin /tmp/SimpleInvaders-deluxe.bin
```

Show the complete edit list before building:

```sh
python3 tools/patch_rom.py info deluxe
```

The patcher shows seven edits across the six component hacks and prints
the new SHA-256:

```text
8510ee088a66d305...
```

The full hash is recorded when `build-all` prints it in the next section.

## Build every hack

From the repository root:

```sh
python3 tools/patch_rom.py build-all roms/SimpleInvaders.bin hacks
```

This writes thirteen ROMs and their `.sym` files into `hacks/`:

```text
SimpleInvaders-infinite-lives.bin
SimpleInvaders-invincible.bin
SimpleInvaders-one-life.bin
SimpleInvaders-auto-fire.bin
SimpleInvaders-laser-shield.bin
SimpleInvaders-hyper-shot.bin
SimpleInvaders-sniper-shot.bin
SimpleInvaders-score-x10.bin
SimpleInvaders-frozen-enemies.bin
SimpleInvaders-no-bombs.bin
SimpleInvaders-blue-ship.bin
SimpleInvaders-neon-arena.bin
SimpleInvaders-deluxe.bin
```

Each build repeats the full check: input size and SHA-256 must match
the reference ROM, and every expected byte must match before a patch
writes. A failure stops the build and names the patch and address.

## Verify everything

The book's verification script does three jobs:

```sh
cd CHAPTERS
./verify.sh
```

1. `python3 ../tools/check_book.py`: every Markdown file is ASCII, every
   chapter has a Checkpoint and Exercises, every chapter/preamble/
   appendix ends with Next, and no book source file contains a heredoc
   marker.
2. Each `examples/ch10` .. `examples/ch22` folder runs `make clean` and
   `make`; every example patches the reference ROM and copies the
   symbol file.
3. `python3 ../tools/patch_rom.py build-all ../roms/SimpleInvaders.bin
   ../hacks` rebuilds the complete hack set.

After it passes, the following sanity checks should agree with the
book's claims:

```sh
shasum -a 256 roms/SimpleInvaders.bin
cd CHAPTERS/examples/ch10 && make clean && make
cmp SimpleInvaders.bin ../../hacks/SimpleInvaders-infinite-lives.bin
```

The `cmp` is silent and exits 0 when the chapter example and the global
hack set are byte-identical.

## Test the Deluxe ROM in Stella

```sh
stella hacks/SimpleInvaders-deluxe.bin
```

Check each component:

1. **Screen**: dark blue background, cyan line, green grid, orange
   ground.
2. **Ship and shot**: bright blue.
3. **Firing**: do not press fire in play; a fast shot launches
   automatically as soon as the slot frees.
4. **Shot speed**: watch `ShotY` step by 8 from `$41`.
5. **Aim assist**: move to a different column than the enemy; the
   vertical window still lands the hit.
6. **Lives**: let a bomb hit; the ship explodes but `Lives` stays `03`
   and the game never enters game over.
7. **Frame**: the debugger's scanline count stays at 262.

Use the recovered symbols; the `.sym` file next to the Deluxe ROM has
the same 305 names as the original because no address moved.

```text
break HitPlayer
watch Lives
break UpdateFire
watch ShotY
```

## Making your own patches

The patch engine is data-driven. To add a hack, add an entry to
`PATCHES` in `tools/patch_rom.py`:

```python
"my-hack": {
    "title": "My Hack",
    "blurb": "One sentence on what changes.",
    "edits": [
        edit(0xF0XX, "old bytes", "new bytes", "what the instruction did"),
    ],
},
```

Then:

1. Run `python3 tools/patch_rom.py info my-hack` and verify addresses,
   offsets, and expected bytes against `ghidra-listing.txt`.
2. Run `apply my-hack roms/SimpleInvaders.bin /tmp/test.bin`.
3. Break and watch in Stella; record the observed behavior.
4. Add an example directory with a Makefile if the hack becomes a
   chapter.
5. Run `verify.sh` to make sure nothing regressed.

The discipline from Preamble 8 applies to every new patch: same-length
where possible, expected bytes always checked, side effects written
down, timing verified in Stella.

## What you now know

You started with 4,096 unlabeled bytes. By the end of the book you can:

- import a raw 2600 ROM into Ghidra and disassemble it from the reset
  vector;
- recover all 28 functions, 61 variables, and 98 data labels from code
  and data evidence;
- recognize TIA/RIOT register use, frame structure, BCD arithmetic, the
  84-record enemy table, and the level table;
- drive Stella's debugger with recovered symbols to prove behavior;
- write checked, reproducible, same-length byte patches;
- compose hacks and verify every ROM from one reference hash.

That is the whole loop of 2600 ROM hacking. Swap in another cartridge
you are entitled to study, recover its frame and call graph, map its
variables and tables, and start patching.

## Checkpoint

1. Which six patches make up Deluxe, and how many byte regions do they
   touch?
2. Why is Laser Shield left out of Deluxe?
3. What does `verify.sh` run, in order?
4. What condition must hold for two overlapping edits to compose
   cleanly?
5. How does the Deluxe `.sym` file stay valid?

## What you learned

| Concept | Evidence |
|---------|----------|
| Patch composition | six patches, seven checked edits |
| Conflict reasoning | Laser Shield overlaps/pins shot; left out |
| Reproducible build | `patch_rom.py build-all` and `verify.sh` |
| Same-length guarantee | all routine/variable addresses unchanged |

## Exercises

1. Add one more single hack of your own to `patch_rom.py` and build it
   into `hacks/`.
2. Create a "Hard Mode" composite: One-Life Run + No Bombs + no other
   changes. Why would One-Life + No Bombs be easier than One-Life alone?
   Adjust your design.
3. Compose a "Shield Mode" from Laser Shield + Infinite Lives + Neon
   Arena and test it in Stella.
4. Write a short README for your new hack with the five-line finding
   card from Preamble 7.
5. Try modifying the free ROM at `$FB16` to add a new routine or table;
   what extra work does a length-changing hack require (symbol map,
   pointers, vectors)?

## Next

[Appendix 01 - Ghidra Reference](appendix-01-ghidra-reference.md)
