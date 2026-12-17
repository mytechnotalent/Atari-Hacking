# Appendix 06 - Undocumented Opcodes

> **Part of:** the appendices, after [Appendix 05](appendix-05-data-map.md).
>
> **Purpose:** the illegal 6507 instruction in SimpleInvaders and how to
> handle undocumented opcodes in Ghidra and Stella.

## LXA in `CLEAN_START`

The first routine starts with:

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

`AB` is `LXA`, an unstable/undocumented 6507 opcode that loads both `A`
and `X` from an immediate value (with an AND of a magic constant on some
chips). On the 2600 the DASM `macro.h` `CLEAN_START` uses `LXA #0` when
`NO_ILLEGAL_OPCODES` is not defined; the intended result is `A = X = 0`.
The following `TAY` copies `A` to `Y`; the loop sets `SP = $FF` and
leaves the machine zeroed.

The shipped source does not define `NO_ILLEGAL_OPCODES`, so the
`CLEAN_START` macro expands with `LXA #0` and the bytes at `$F002` are
`AB 00`.

## Why Ghidra stops

Ghidra's stock `6502:LE:16:default` language implements the documented
6502 instruction set and leaves illegal opcodes undecoded. After `CLD`
at `$F001`, the next byte `AB` does not form a valid instruction, so a
naive "disassemble from `$F000`" stops after two instructions and all
following code stays undefined.

`Atari2600Recover.java` handles this explicitly: when the disassembler
creates no instruction at an address and the byte is `$AB`, it skips two
bytes and pushes `address + 2` back onto the worklist. The listing prints
the skipped pair as a comment:

```text
F002  ab 00       LXA #$00          ; undocumented, not in stock 6502.slaspec
```

`Start`'s function body is then set to `$F000-$F01D` so the gap belongs
to the routine.

## Doing it by hand in the GUI

1. Import and disassemble `$F000` and `$F001`.
2. Put the cursor at `$F004` and press `D` to resume normal disassembly.
3. Put the cursor at `$F002`, press `D`? Do not; instead create a byte
   data item or a comment: `Undocumented LXA #$00 (2 bytes)`.
4. Create `Start` at `$F000` with `F`, then edit the function body to
   cover `$F000-$F01D`.

If you create a function at `$F000` before resuming at `$F004`, Ghidra's
body will not cross the undefined bytes; use the Function editor's body
range or the script's `setBody` call.

## The common undocumented 6507 opcodes

| Opcode | Mnemonic | Length | Notes |
|--------|----------|-------:|-------|
| `$AB` | `LXA #imm` | 2 | loads A and X; unstable magic constant; used by `CLEAN_START` |
| `$A7` | `LAX zp` | 2 | loads A and X from memory |
| `$AF` | `LAX abs` | 3 | loads A and X from memory |
| `$BF` | `LAX abs,Y` | 3 | loads A and X indexed |
| `$B7` | `LAX zp,Y` | 2 | loads A and X indexed |
| `$A3` | `LAX (zp,X)` | 2 | loads A and X indirect indexed |
| `$B3` | `LAX (zp),Y` | 2 | loads A and X indirect indexed |
| `$87` | `SAX zp` | 2 | stores A AND X |
| `$8F` | `SAX abs` | 3 | stores A AND X |
| `$97` | `SAX zp,Y` | 2 | stores A AND X indexed |
| `$83` | `SAX (zp,X)` | 2 | stores A AND X indirect |
| `$C7` | `DCP zp` | 2 | decrement then compare |
| `$E7` | `ISB zp` | 2 | increment then subtract |
| `$07` | `SLO zp` | 2 | shift left then OR |
| `$27` | `RLA zp` | 2 | rotate left then AND |
| `$47` | `SRE zp` | 2 | shift right then XOR |
| `$67` | `RRA zp` | 2 | rotate right then add |

Ghidra's stock 6502 module does not decode any of these. If you hack
another homebrew ROM that uses them, extend the recovery script with a
small table of `(opcode, length)` fallbacks or add a 6502 language that
includes illegal opcodes. Do not let a disassembler's `??` make you
think the data is bad.

## Stella and undocumented opcodes

Stella emulates the undocumented 6507 opcodes, including `LXA`. The game
runs correctly in Stella from `$F000`; the only tool that needs the
special skip is the static disassembler. Step through `$F002` in Stella
and watch `A` and `X` both become `00` on `LXA #$00`.

## Hacking rule

Never patch an instruction you cannot read. If you meet `$AB` or another
undocumented opcode in a target ROM, annotate it first; if a patch needs
to remove it, replace it with the documented equivalent:

```text
LXA #0       (AB 00)
  ->  LDA #0     (A9 00)   ; 2 bytes
      TAX        (AA)      ; 1 byte  (or reorder with TAY)
```

That replacement is one byte longer, so it shifts code and requires a
rebuild or a free-byte trampoline. SimpleInvaders leaves `LXA` intact in
every book hack.

## Next

[Appendix 07 - Patch Reference](appendix-07-patch-reference.md)
