# Appendix 10 - Sources and Further Reading

> **Part of:** the appendices, after [Appendix 09](appendix-09-glossary.md).
>
> **Purpose:** the documents and tools the book's claims rest on.

## Primary hardware and CPU references

These live in the companion Atari Development repository under
`ATARI Manuals & Notes/` (https://github.com/mytechnotalent/Atari-Development).
The citation keys used in the book match that repository's `sources.md`.

| Key | Document |
|-----|----------|
| `[Stella]` | *Stella Programmer's Guide*, Steve Wright, 1979; reconstructed 1993 |
| `[Stella 1979]` | *Stella Programmer's Guide*, original 1979-1988 scan |
| `[TIA]` | *2600 TIA Manual (Confidential)* |
| `[TIA Notes]` | *TIA Hardware Notes*, Andrew Towers, 2003 |
| `[6502 Card]` | *6502 (65xx) Microprocessor Instant Reference Card* |
| `[Leventhal]` | *6502 Assembly Language Programming*, Lance A. Leventhal, 1979 |
| `[FSM 1983]` | *Atari 2600/2600A Field Service Manual*, 1983 |
| `[Determinism]` | *The Impact of Determinism on Learning Atari 2600 Games*, Hausknecht & Stone, 2015 |

## What each source supports in this book

### `[Stella]` - the 2600 programmer's reference

- The three-chip console and the 4K cartridge window.
- The 262-line NTSC frame: VSYNC, VBLANK, visible picture, overscan.
- `WSYNC`, `TIM64T`, `INTIM`, and the frame timing used in Chapter 2.
- TIA register names, colors, collision/input/sound registers, and RIOT
  behavior used in Preamble 3.
- The zero-page split between TIA registers and RIOT RAM.

### `[TIA]` and `[TIA Notes]`

- TIA register bit layouts and the write/read alias behavior.
- `RESP0` / `HMP0` positioning and `HMOVE` timing for `SetObjectXPos`.
- Playfield score mode and `DrawHudLine`'s mid-line split.
- The 128-color palette encoding used in Chapter 20's color math.

### `[6502 Card]` and `[Leventhal]`

- Instruction bytes, flags, addressing modes, and cycle counts.
- The reset vector at `$FFFC` and the `JSR`/`RTS` stack contract.
- `ADC`/`SBC` carry/borrow behavior and decimal (BCD) mode.
- The 6502 instruction patterns identified in Chapters 6-8.

### `[FSM 1983]`

- The console hardware context: 6507, 6532, TIA, power-on/reset behavior.

### `[Determinism]`

- LFSR random generation and the deterministic seed/sequence behavior
  recognized in `UpdateRandom` and `Initialize`.

## Tool documentation

| Tool | Where to read more |
|------|--------------------|
| Ghidra | https://ghidra-sre.org/ and the Ghidra help in the application |
| Stella | https://stella-emu.github.io/ and the Stella user's guide |
| DASM | https://dasm-assembler.github.io/ (the `vcs.h`/`macro.h` headers) |
| Python | https://docs.python.org/3/ |

The official Stella debugger documentation covers the full command set
beyond the book's core commands (`break`, `watch`, `step`, `frame`,
`dump`, `run`, `reset`, `list`).

## The companion book

*Atari Development* (https://github.com/mytechnotalent/Atari-Development)
builds SimpleInvaders forward from source in 33 preambles, 36 chapters,
and 20 appendices. This book is its follow-on: it starts from the
finished `SimpleInvaders.bin` and recovers the same design backward.
Reading Atari Development first is helpful but not required; everything
needed to follow this book is restated here.

## Verification statement

Every address, byte value, and function size in this book was verified
against the reference ROM with SHA-256
`8e9f65276e591cc68570c9be9507d5fc94c0f302c03bdcaf842aa7331eb8f4ce`
using the repository's Ghidra recovery script and built with
`tools/patch_rom.py`. Claims about runtime behavior are stated as
expected debugger observations and are written to be checked in Stella.

## Next

[Appendix 11 - Troubleshooting](appendix-11-troubleshooting.md)
