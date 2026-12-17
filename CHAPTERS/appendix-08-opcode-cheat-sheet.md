# Appendix 08 - Opcode Cheat Sheet

> **Part of:** the appendices, after [Appendix 07](appendix-07-patch-reference.md).
>
> **Purpose:** the 6502 encodings, branches, arithmetic, and conversion
> facts used in the book's patches.

## Instructions used in the book's code

| Mnemonic | Bytes | Flags | Notes |
|----------|-------|-------|-------|
| `NOP` | `EA` | - | do nothing; the hacker's eraser |
| `LDA #nn` | `A9 nn` | N Z | load immediate; operand patch target |
| `LDA zp` | `A5 nn` | N Z | load variable |
| `STA zp` | `85 nn` | - | store variable |
| `STA abs` | `8D lo hi` | - | store TIA/RIOT register, e.g. `8D 96 02` = `STA TIM64T` |
| `STA abs,Y` | `99 lo hi` | - | indexed store, e.g. `STA RESP0,Y`, `STA HMP0,Y` |
| `LDX #nn` / `LDY #nn` | `A2 nn` / `A0 nn` | N Z | load index immediate |
| `LDX zp` | `A6 nn` | N Z | load X from variable |
| `LDY zp` | `A4 nn` | N Z | load Y from variable |
| `LDA (zp),Y` | `B1 nn` | N Z | indirect indexed load; sprite tables |
| `LDA abs,X` / `LDA abs,Y` | `BD lo hi` / `B9 lo hi` | N Z | table load |
| `LDA zp,X` | `B5 nn` | N Z | zero-page array load |
| `STA zp,X` | `95 nn` | - | zero-page array store |
| `JSR abs` | `20 lo hi` | - | call; pushes return address |
| `RTS` | `60` | - | return |
| `JMP abs` | `4C lo hi` | - | jump |
| `CMP #nn` | `C9 nn` | N Z C | compare A with immediate; `A >= nn` sets carry |
| `CMP abs` | `CD lo hi` | N Z C | compare A with memory |
| `CPX #nn` | `E0 nn` | N Z C | compare X with immediate |
| `BIT zp` | `24 nn` | N V Z | test bits; `INPT4`/`INPT5` |
| `AND #nn` | `29 nn` | N Z | mask A |
| `ORA #nn` | `09 nn` | N Z | merge bits into A |
| `EOR #nn` | `49 nn` | N Z | toggle bits |
| `ADC #nn` | `69 nn` | N V Z C | add immediate with carry; BCD when D set |
| `SBC #nn` | `E9 nn` | N V Z C | subtract immediate with borrow |
| `ASL A` | `0A` | N Z C | shift A left; multiply by 2 |
| `LSR A` | `4A` | 0 Z C | shift A right |
| `ROL zp` | `26 nn` | N Z C | rotate memory left through carry |
| `INC zp` | `E6 nn` | N Z | increment variable |
| `DEC zp` | `C6 nn` | N Z | decrement variable |
| `INX`/`DEX` | `E8`/`CA` | N Z | increment/decrement X |
| `INY`/`DEY` | `C8`/`88` | N Z | increment/decrement Y |
| `TAY`/`TYA`/`TAX`/`TXA` | `A8`/`98`/`AA`/`8A` | N Z | register moves |
| `TXS`/`TSX` | `9A`/`BA` | - | stack pointer moves |
| `PHA`/`PLA` | `48`/`68` | - | push/pull A |
| `SEC`/`CLC` | `38`/`18` | C | set/clear carry |
| `SED`/`CLD` | `F8`/`D8` | D | set/clear decimal mode |
| `SEI` | `78` | I | disable interrupts |
| `BRK` | `00` | - | software break |

## Branches

All branches are two bytes: opcode plus signed 8-bit displacement
relative to the address after the branch (`target - (branch_addr + 2)`).

| Opcode | Mnemonic | Condition |
|--------|----------|-----------|
| `F0` | `BEQ` | Z = 1 |
| `D0` | `BNE` | Z = 0 |
| `B0` | `BCS` | C = 1 |
| `90` | `BCC` | C = 0 |
| `10` | `BPL` | N = 0 |
| `30` | `BMI` | N = 1 |
| `50` | `BVC` | V = 0 |
| `70` | `BVS` | V = 1 |

Opposite pairs: `BEQ`/`BNE`, `BCS`/`BCC`, `BPL`/`BMI`, `BVC`/`BVS`.

Example: `F0 14` at `$F541` goes to `$F543 + $14 = $F557`
(`UpdateFire_Done`). Replacing it with `EA EA` removes the branch;
execution always falls through to `$F543`.

## Common code patterns

| Pattern | Meaning |
|---------|---------|
| `CMP #n; BCC label` | if A < n, branch (unsigned) |
| `CMP #n; BCS label` | if A >= n, branch (unsigned) |
| `CMP #n; BEQ label` | if A == n, branch |
| `AND #mask; BEQ label` | if none of mask bits set, branch |
| `LSR A` four times | extract high nibble |
| `AND #$0F` | extract low nibble |
| `ASL A` four times | move low nibble to high nibble |
| `EOR #$FF; ADC #1` | two's complement negate A |
| `SEC; SBC v` then borrow fix | 8-bit absolute difference |
| `SED; CLC; ADC #1; CLD` | BCD increment |

## BCD quick reference

In decimal mode (`SED`), `ADC` adds each nibble as a decimal digit:

```text
$00 + $01 = $01
$00 + $10 = $10   (10 decimal)
$90 + $10 = $00 with carry 1
$99 + $01 = $00 with carry 1
```

SimpleInvaders' `Score` holds two BCD digits and `ScoreHi`'s low nibble
holds the hundreds digit. The rollover check `CMP #$10` catches the
invalid hundreds value after 999.

## Offset and address arithmetic

```text
file offset = address - $F000
address     = file offset + $F000

$F62F - $F000 = $062F
$FB00 - $F000 = $0B00
```

Little-endian 16-bit operand: low byte first.

```text
JSR $F623  ->  20 23 F6
LDA $FA88  ->  AD 88 FA (absolute) or B9 88 FA,X (indexed)
```

## TIA/RIOT addresses used in listings

`WSYNC $02`, `VSYNC $00`, `VBLANK $01`, `NUSIZ0 $04`, `COLUP0 $06`,
`COLUP1 $07`, `COLUPF $08`, `COLUBK $09`, `CTRLPF $0A`, `INPT4 $0C`,
`PF0 $0D`, `PF1 $0E`, `PF2 $0F`, `RESP0 $10`, `AUDC0 $15`, `AUDC1 $16`,
`AUDF0 $17`, `AUDF1 $18`, `AUDV0 $19`, `AUDV1 $1A`, `GRP0 $1B`,
`GRP1 $1C`, `ENAM0 $1D`, `ENAM1 $1E`, `HMP0 $20`, `HMOVE $2A`,
`SWCHA $280`, `SWCHB $282`, `INTIM $284`, `TIM64T $296`.

`$0D` is `PF0` on store and `INPT5` on read.

## Next

[Appendix 09 - Glossary](appendix-09-glossary.md)
