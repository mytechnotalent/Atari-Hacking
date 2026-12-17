# Sources

Every technical claim in this book traces to the reference ROM
`roms/SimpleInvaders.bin`, to the documents listed below, or to a
recorded observation in Stella. The hardware and CPU documents live in
the companion Atari Development repository under
`ATARI Manuals & Notes/`.

---

## Citation keys

| Key | Document |
|-----|----------|
| `[Stella]` | *Stella Programmer's Guide*, Steve Wright, 1979; reconstructed 1993 |
| `[Stella 1979]` | *Stella Programmer's Guide*, original 1979-1988 scan |
| `[TIA]` | *2600 TIA Manual (Confidential)* |
| `[TIA Notes]` | *TIA Hardware Notes*, Andrew Towers, 2003 |
| `[6502 Card]` | *6502 (65xx) Microprocessor Instant Reference Card* |
| `[Leventhal]` | *6502 Assembly Language Programming*, Lance A. Leventhal, 1979 |
| `[FSM 1983]` | *Atari 2600/2600A Field Service Manual*, 1983 |
| `[Det]` | *The Impact of Determinism on Learning Atari 2600 Games*, Hausknecht & Stone, 2015 |

Companion book: *Atari Development*, https://github.com/mytechnotalent/Atari-Development

Tool documentation:

- Ghidra: https://ghidra-sre.org/
- Stella: https://stella-emu.github.io/
- DASM: https://dasm-assembler.github.io/

---

## What each source gives the book

### `[Stella]` - the canonical 2600 reference

- The 6507, 6532 RIOT, TIA, cartridge window, and memory map.
- The 262-line NTSC frame, VSYNC/VBLANK/visible/overscan timing, and the
  76-cycle scanline.
- `WSYNC`, the kernel concept, and two-line updates.
- The RIOT timer (`TIM64T`, `INTIM`), RAM at `$80-$FF`, and the stack.
- TIA registers, colors, input, collisions, and sound register roles.

Used in: Preambles 1-3; Chapters 2, 4, 6-8; Appendix 4.

### `[TIA]` and `[TIA Notes]`

- TIA register bit layouts and write/read address aliasing.
- Playfield register layout and score mode (`CTRLPF`).
- `RESP0` reset strobe, `HMP0` fine motion, and `HMOVE` timing.
- Six NOP padding after `RESP` in `SetObjectXPos`.
- The 128-color palette encoding used in Chapter 20.

Used in: Preambles 3-4; Chapters 5, 6, 8, 20-21.

### `[6502 Card]` and `[Leventhal]`

- Instruction byte encodings, addressing modes, flags, and cycle counts.
- Reset vector at `$FFFC` and `JSR`/`RTS` stack semantics.
- `ADC`/`SBC` carry/borrow and decimal mode (BCD).
- Branch opcodes and relative offset semantics.

Used in: Preamble 2; Chapters 1-2, 6-7, 15-17, 22; Appendix 8.

### `[FSM 1983]`

- Atari 2600 hardware architecture and reset behavior.

Used in: Preamble 1.

### `[Det]`

- LFSR pseudo-random generation and deterministic seeding behavior.

Used in: Chapter 7 (`UpdateRandom`, `Initialize`).

### The binary itself

All addresses, bytes, sizes, table boundaries, variable roles, and patch
values in this book are observations from the exact reference ROM:

```text
roms/SimpleInvaders.bin
sha256 8e9f65276e591cc68570c9be9507d5fc94c0f302c03bdcaf842aa7331eb8f4ce
```

The companion source
`Atari-Development/CHAPTERS/final-game/SimpleInvaders.asm` was used only
to cross-check names and roles after recovery. A lesson from working on
both repositories: the `bin/` listing artifacts in the companion
repository do not match the shipped `SimpleInvaders.bin` bytes (their
addresses differ), which is why this book regenerates every listing from
the shipped binary with `ghidra/recover.sh` and hashes every input.

---

## Verification rule

If a claim is not in one of the documents above or in the recovered
binary evidence, it is either marked as an observation to verify in
Stella or removed. Every patch in this book is checked by
`tools/patch_rom.py` against the reference SHA-256 and expected bytes.
