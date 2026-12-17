# Preamble 7 - The Reverse-Engineering Method

> **Before you start:** [Preamble 6 - Stella](preamble-06-stella.md)
>
> **Goal:** turn "I think this routine does X" into evidence you can show
> another person.

## The loop

Every chapter in Parts 1 and 2 follows the same loop:

```text
  hash the ROM
      |
  find the entry point       (vector -> Start)
      |
  follow the call graph      (JSR targets -> routines)
      |
  read the data flow         (what each routine reads and writes)
      |
  name the evidence          (Ghidra labels and comments)
      |
  test in Stella             (break, watch, step, frame)
      |
  patch the byte             (expected bytes -> replacement)
      |
  test the new behavior      (same breakpoints, new result)
```

Nothing in the loop depends on having the original source. The source is
a convenient final check for the book's author, not an input to the method.

## Evidence from static analysis

Ghidra produces four kinds of evidence. Rank them from strongest to
weakest:

1. **Unambiguous instruction semantics**: `DEC $82` always decrements the
   byte at `$82`. If `$82` is read to decide game over, `$82` is lives.
2. **Register access**: a routine that writes `COLUP0`, `RESP0`, `GRP0`
   is drawing player 0. A routine that writes `AUDV0`/`AUDF0` is making
   sound.
3. **Constants and masks**: `CMP #$10`, `AND #$03`, `SBC #3`. These are
   the designer's intent in plain numbers.
4. **Call-site context**: a `JSR` inside the overscan update loop is a
   per-frame update; a `JSR` inside vertical blank is preparation.

## Evidence from dynamic analysis

Stella turns a static hypothesis into an observed fact:

- **Reachability**: a breakpoint proves the routine runs, and when.
- **Values**: a watchpoint shows the old and new value at the exact
  instruction that changed it.
- **Timing**: stepping frames shows how many times per frame something
  happens.
- **Absence**: a breakpoint that never fires proves a code path is not
  taken (or that your patch removed it).

## Recording a finding

Write findings in a fixed shape. The book uses this one:

```text
Address:  $F62F
Bytes:    C6 82
Meaning:  DEC Lives
Evidence: HitPlayer reads JetExpl and Respawn as guards; decrements $82;
          PlayPlayerExplSound follows; UpdateGame compares $82 with zero
          to enter game over. Stella watch on $82 changes 03 -> 02 on a hit.
Patch:    EA EA (NOP / NOP) = Infinite Lives.
```

If you cannot fill in the Evidence line, you have a guess, not a finding.

## The rule of side effects

Every patch has side effects. Before shipping one, ask:

1. **What flags does the replaced instruction set?** A `BEQ` tests a flag;
   removing it leaves the next instruction to run with whatever flag the
   previous instruction produced.
2. **What registers did the removed call leave behind?** `JSR HitPlayer`
   returns with some accumulator value and flags; NOPs leave the original
   values untouched.
3. **Does another routine depend on the old state?** Removing the life
   decrement keeps `Lives` nonzero, which also keeps `UpdateGame` from
   entering the game-over state.
4. **Does timing change?** NOPs are shorter than `JSR` on real hardware;
   SimpleInvaders' overscan budget has slack, and the patched code stays
   inside the frame. Step a frame in Stella and confirm the scanline count.
5. **Does data stay in bounds?** Changing starting lives above three
   makes `PrepareHud` index past `LivesBars` into whatever follows.

The book calls out side effects in every hack chapter instead of hiding
them under "works great".

## When to stop analyzing and start patching

You do not need a complete map of SimpleInvaders to hack it. You need the
routine and variable involved in one behavior, plus enough of the frame
loop to understand when it runs. Part 1 builds the complete map anyway,
because the map makes the hacks obvious and gives you the skills to
attack an unknown cartridge later.

## Checkpoint

1. What are the four kinds of static evidence?
2. What four kinds of evidence does Stella provide?
3. What belongs in the Evidence line of a finding?
4. Name two side effects to check after replacing a `JSR`.
5. Why is "it works on my screen" weaker than a recorded finding?

## Exercises

1. Pick one instruction in `ghidra/analysis/ghidra-listing.txt` and write
   a five-line finding card for it.
2. In Stella, prove the instruction you chose actually executes.
3. Find an instruction you cannot explain; list the questions you would
   need to answer to name it.

## Next

[Preamble 8 - Patching Discipline](preamble-08-patching-discipline.md)
