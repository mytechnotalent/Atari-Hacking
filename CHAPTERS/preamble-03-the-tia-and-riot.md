# Preamble 3 - The TIA and RIOT

> **Before you start:** [Preamble 2 - The 6507](preamble-02-the-6507.md)
>
> **Goal:** recognize the hardware registers that appear in SimpleInvaders'
> disassembly and know what each access tells you about the code.

## The TIA register alphabet

SimpleInvaders touches only a slice of the TIA, but it is the slice every
hacking session meets first:

| Address | Write name | Read name | Evidence in the ROM |
|---------|------------|-----------|---------------------|
| `$00` | `VSYNC` | - | frame sync in `NextFrame` |
| `$01` | `VBLANK` | - | beam blanking in `NextFrame` |
| `$02` | `WSYNC` | - | scanline timing everywhere |
| `$04`/`$05` | `NUSIZ0`/`NUSIZ1` | - | missile width `$10` set in `VerticalBlank` |
| `$06`/`$07` | `COLUP0`/`COLUP1` | - | ship/shot and enemy/bomb colors |
| `$08` | `COLUPF` | - | playfield and HUD colors |
| `$09` | `COLUBK` | - | background color |
| `$0A` | `CTRLPF` | - | playfield mode / HUD score mode |
| `$0C` | - | `INPT4` | fire button, read in `ReadInput` |
| `$0D` | `PF0` | `INPT5` | write PF0; read player 2 fire |
| `$0E`/`$0F` | `PF1`/`PF2` | - | playfield patterns |
| `$10`/`$11` | `RESP0`/`RESP1` | - | coarse object positioning |
| `$15`/`$16` | `AUDC0`/`AUDC1` | - | sound control |
| `$17`/`$18` | `AUDF0`/`AUDF1` | - | sound frequency |
| `$19`/`$1A` | `AUDV0`/`AUDV1` | - | sound volume |
| `$1B`/`$1C` | `GRP0`/`GRP1` | - | player and enemy graphics |
| `$1D`/`$1E` | `ENAM0`/`ENAM1` | - | shot and bomb enables |
| `$20-$23` | `HMP0-HMP1`/`HMM0-HMM1` | - | fine horizontal motion |
| `$2A` | `HMOVE` | - | apply horizontal motion |

The RIOT appears at `$280` upward:

| Address | Name | Read/write | Use |
|---------|------|------------|-----|
| `$0280` | `SWCHA` | read | joysticks |
| `$0282` | `SWCHB` | read | console switches; `LSR` tests reset |
| `$0284` | `INTIM` | read | timer value; `BNE` waits for it |
| `$0296` | `TIM64T` | write | set the 64-clock interval timer |

The complete maps are in the companion book's appendices. For hacking,
the table is a Rosetta stone: a write to `$19` (`AUDV0`) means a sound
volume change; a read from `$0C` means the fire button; a write to
`$02` (`WSYNC`) marks scanline-timed kernel code. `[Stella]` `[TIA]`

## Aliasing: one address, two meanings

The TIA is a write-register machine with separate read ports mapped over
the same low addresses. Two aliases matter in SimpleInvaders:

- `$0C` is `REFP1` on write and `INPT4` on read. The game never writes
  `REFP1`, so our recovered listing labels `$0C` as `INPT4`.
- `$0D` is `PF0` on write and `INPT5` on read. The game does both: it
  writes playfield bits with `STA PF0` and reads player 2's trigger with
  `BIT INPT5`. Our listing primary label is `PF0`; the recovery script
  labels `BIT $0D` as `INPT5` so the listing stays readable.

When you see an address that looks like the wrong register, check the
opcode: a store writes one register, a load/bit reads another.

## Zero-page RAM is not zero-page registers

The 6507's zero page (`$00-$FF`) is split:

- `$00-$3F`: TIA write/read ports (mirrored through `$7F` on the real bus)
- `$80-$FF`: RIOT RAM, 128 bytes including the stack

So `$80` in a listing is `Score`, not a hardware register. This is easy to
misread when moving from a 6502 computer to the 2600: on this machine the
zero page is mostly I/O, and the game's variables live above `$80`.
`[Stella]`

## Timing is behavior

The TIA has no memory, so writes matter not only in what value they carry
but when they happen. Two patterns in the disassembly give the game away:

```asm
    sta WSYNC        ; wait for the start of the next scanline
    sta COLUPF       ; change color for the next line
```

and the two-line kernel loop that writes `WSYNC` twice per row. The
companion book explains the timing from the hardware side; in this book,
timing is evidence. A routine full of `STA WSYNC` inside a loop is a
kernel. A routine that writes `COLUP0`/`COLUP1` and `RESP0` is a vertical
blank preparation routine. `[Stella]` `[TIA Notes]`

## Checkpoint

1. Which TIA address is written to start a new scanline?
2. Which address reads the fire button?
3. Why can `$0D` mean both `PF0` and `INPT5`?
4. What is the difference between `STA $02` and `LDA $02` in a listing?
5. Where does SimpleInvaders keep its variables?

## Exercises

1. In the listing, find every instruction that writes `WSYNC`. Which
   functions contain more than one?
2. Find the two `BIT` reads in `ReadInput`. Which addresses do they use?
3. Write the TIA address for each symbol: `COLUBK`, `GRP0`, `AUDV1`,
   `ENAM0`.

## Next

[Preamble 4 - The ROM Image](preamble-04-the-rom-image.md)
