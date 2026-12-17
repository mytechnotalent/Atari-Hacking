# Preamble 2 - The 6507

> **Before you start:** [Preamble 1 - What Is an Atari 2600?](preamble-01-what-is-a-2600.md)
>
> **Goal:** read 6502 machine code in a disassembler and know what each
> field of a listing means.

## Registers and flags

The 6507 has three 8-bit registers and a 16-bit program counter:

| Register | Role in hacking |
|----------|-----------------|
| `A` | accumulator: data, arithmetic, scores, compare operands |
| `X`, `Y` | index registers: table offsets and loop counters |
| `SP` | stack pointer, low byte of a stack address in page one |
| `PC` | program counter: the address of the next instruction |

The status register holds the flags `N V - B D I Z C`. The ones you will
watch in this book:

- `Z` - set when a result is zero. `BEQ`/`BNE` test it.
- `C` - carry/borrow. `BCS`/`BCC` test it; `ADC`/`SBC` update it.
- `D` - decimal mode. SimpleInvaders sets it with `SED` around the BCD
  score add and clears it with `CLD` immediately after. `[6502 Card]`

## Reading a listing

A disassembly line is:

```text
F62F  c6 82       DEC Lives
^     ^           ^
|     |           instruction and operand
|     machine bytes at F62F and F630
address
```

`DEC Lives` is a zero-page instruction: `C6` means decrement memory, and
`82` is the one-byte address of `Lives`. The whole instruction is two
bytes, so the next instruction begins at `F631`.

Multi-byte values are little-endian: low byte first. A `JSR` to `$F623`
assembles as `20 23 F6`:

```text
20  = JSR
23  = low byte of target
F6  = high byte of target
```

That is why the book always shows both sides: the address you reason
about (`$F623`) and the bytes you will patch (`20 23 F6`).

## Instruction families you will meet

| Bytes | Instruction | Hacking use |
|-------|-------------|-------------|
| `A9 nn` | `LDA #nn` | load an immediate constant, such as starting lives |
| `85 nn` | `STA nn` | store A into a zero-page variable |
| `20 lo hi` / `60` | `JSR target` / `RTS` | call and return from a routine |
| `4C lo hi` | `JMP target` | unconditional jump |
| `F0 xx` / `D0 xx` | `BEQ` / `BNE rel` | branch on zero / not zero |
| `90 xx` / `B0 xx` | `BCC` / `BCS rel` | branch on carry clear / set |
| `C9 nn` | `CMP #nn` | compare A with a constant; sets carry if A >= nn |
| `E9 nn` | `SBC #nn` | subtract immediate with borrow |
| `69 nn` | `ADC #nn` | add immediate with carry |
| `E6 nn` / `C6 nn` | `INC` / `DEC` zero page | increment/decrement a variable |
| `EA` | `NOP` | do nothing: the hacker's eraser |

Branch offsets are signed 8-bit values relative to the instruction after
the branch. The disassembler resolves them for you; the bytes still encode
the distance. When you patch a branch to two `EA` bytes, you remove the
test entirely and execution falls through to the next instruction.

## The stack and the `JSR` contract

`JSR` pushes the return address minus one onto page one (`$0100-$01FF`),
and `RTS` pulls it back and adds one. On the 2600 the stack shares RAM with
the game's variables: SimpleInvaders puts its variables at `$80-$F4` and
lets the stack use `$F5-$FF` downward. There is no protection if a call
chain grows too deep; part of this book's analysis is proving the stack
depth is safe. `[Stella]`

## The undocumented opcode in the ROM

The very first bytes of SimpleInvaders are:

```text
F000  78        SEI
F001  D8        CLD
F002  AB 00     LXA #$00
F004  A8        TAY
F005  CA        DEX
F006  9A        TXS
F007  48        PHA
F008  D0 FB     BNE $F005
```

`AB` is `LXA`, an undocumented 6507 opcode. The DASM `CLEAN_START` macro
uses it to set `A`, `X`, and `Y` to zero in fewer bytes than the documented
sequence. Stock Ghidra's 6502 module does not decode `AB`, so our recovery
script skips those two bytes and resumes at `F004`. You will meet this
again in [Chapter 1](chapter-01-first-look.md) and
[Appendix 6](appendix-06-undocumented-opcodes.md).

## Checkpoint

1. Decode `20 23 F6` into instruction and target.
2. Where does `Lives` live if `C6 82` is `DEC Lives`?
3. What does `BEQ` test, and what does `BCS` test?
4. Why is the first byte of a 16-bit address the low byte?
5. Why does Ghidra need help at `$F002`?

## Exercises

1. Open `ghidra/analysis/ghidra-listing.txt` and find three `JSR`
   instructions; write down each target address.
2. Convert the branch at `$F008` in `CLEAN_START` (`D0 FB`) into its
   target address by hand.
3. Explain why replacing a two-byte `JSR` with `EA EA` is not enough; how
   many bytes must be erased for a `JSR`?

## Next

[Preamble 3 - The TIA and RIOT](preamble-03-the-tia-and-riot.md)
