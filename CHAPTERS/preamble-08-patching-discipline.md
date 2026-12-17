# Preamble 8 - Patching Discipline

> **Before you start:** [Preamble 7 - The Reverse-Engineering Method](preamble-07-reverse-engineering-method.md)
>
> **Goal:** make every hack small, checked, and reproducible.

## The smallest useful edit

A ROM hack is a sequence of byte edits. The best edits are one or two
bytes long and change one decision. Three moves cover most of this book:

### 1. Erase with NOP

`EA` is the 6502 `NOP`. Replace an unwanted instruction's bytes with `EA`
and the CPU does nothing while the program counter advances.

```text
C6 82   DEC Lives     ->  EA EA   NOP / NOP
20 23 F6  JSR HitPlayer -> EA EA EA  NOP / NOP / NOP
```

Rules:

- Replace exactly as many bytes as the instruction occupied.
- Do not leave half an instruction behind; a 3-byte `JSR` needs three
  `EA` bytes.
- Remember that flags and registers are now left at their previous values.

### 2. Change an immediate

An immediate operand is the byte after the opcode:

```text
F03A  A9 03   LDA #3    ->  A9 01   LDA #1
F59D  C9 0A   CMP #10   ->  C9 FF   CMP #255
```

Only the operand byte changes. That is one byte for a one-decision hack,
and every instruction length stays the same.

### 3. Neutralize a branch

A branch is a conditional skip. Replace its two bytes with two NOPs to
make execution always fall through:

```text
F541  F0 14   BEQ UpdateFire_Done  ->  EA EA
F547  D0 0E   BNE UpdateFire_Done  ->  EA EA
```

Or change the branch opcode: `F0` (`BEQ`) and `D0` (`BNE`) are opposites,
`90` (`BCC`) and `B0` (`BCS`) are opposites. Changing the opcode flips the
condition without changing the code that follows. The branch's relative
offset byte stays the same.

## What not to do

- **Do not write patches by hand into a hex editor without keeping the
  expected old bytes.** You will forget which revision you patched.
- **Do not shift code.** Inserting or deleting bytes moves every address
  after the edit and requires rebuilding the symbol map. Every hack in
  this book is same-length, so addresses and the `.sym` file stay valid.
- **Do not patch data that another table shares.** Check the table bounds
  before enlarging a value.
- **Do not trust what you see in text output alone.** Intel HEX, S-record,
  and binary dumps differ; this book patches raw 4K `.bin` files only.

## The patch record

Every hack in this book is recorded in `tools/patch_rom.py` as:

```text
name       short identifier
title      human title
blurb      one-sentence description
edits      address, offset, expected bytes, replacement bytes, note
```

Applying a patch does three things:

1. Compute the reference SHA-256 and refuse a different input.
2. Check the expected bytes at every edit before writing.
3. Write the patched ROM, print the changed offsets, and print the new
   SHA-256.

Composition is checked too: if two patches touch the same bytes with the
same replacement, applying them together is harmless; if they conflict,
the expected-byte check fails loudly.

## A note on distribution

A patched ROM contains the original game plus your edits. When sharing
your work, share the patch list (offsets, expected bytes, replacement
bytes), not a modified copy of someone else's copyrighted cartridge.
SimpleInvaders is MIT-licensed, so modified copies of the book's ROM are
fine. For other ROMs, a patch tool that takes the user's own legally
obtained file is the clean approach.

## Checkpoint

1. What is the opcode for `NOP`?
2. How many bytes does a `JSR` occupy, and how many NOPs does it take to
   erase one?
3. Why does a same-length patch keep the `.sym` file valid?
4. What does the patcher check before writing?
5. Which two pairs of branch opcodes are opposites?

## Exercises

1. Use `python3 tools/patch_rom.py info hyper-shot` and explain why two
   immediates changed for one speed hack.
2. Take a copy of the original ROM, change byte `$F62F` from `C6` to `EA`
   by hand, and run the `infinite-lives` patch on it. What error do you
   get?
3. Explain what happens if you patch only the first two bytes of the
   `JSR HitPlayer` at `$F616`.

## Next

[Preamble 9 - The Tools of the Book](preamble-09-tools-of-the-book.md)
