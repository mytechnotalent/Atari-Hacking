# Appendix 01 - Ghidra Reference

> **Part of:** the appendices, after [Chapter 22](chapter-22-capstone-deluxe.md).
>
> **Purpose:** the Ghidra settings, commands, and operations used in this
> book, in one place.

## Import settings for SimpleInvaders.bin

| Setting | Value |
|---------|-------|
| Format | `Raw Binary` |
| Language | `6502:LE:16:default` |
| Compiler | `default` |
| Base address | `0xf000` |
| Block name | `ROM` |
| File size | 4,096 bytes |

Also create three uninitialized blocks so operands can resolve labels:

| Block | Start | Length |
|-------|-------|--------|
| `TIA` | `0x0000` | `0x40` |
| `RAM` | `0x0080` | `0x80` |
| `RIOT` | `0x0280` | `0x20` |

## Headless recovery

```sh
./ghidra/recover.sh
```

Equivalent command:

```sh
/Applications/ghidra_12.1.4_PUBLIC/support/analyzeHeadless \
    ghidra/project AtariHacking \
    -import roms/SimpleInvaders.bin \
    -loader BinaryLoader \
    -loader-baseAddr 0xf000 \
    -processor 6502:LE:16:default \
    -scriptPath ghidra/scripts \
    -postScript Atari2600Recover.java \
        ghidra/symbols/SimpleInvaders.labels.txt \
        ghidra/analysis \
    -overwrite
```

Set `GHIDRA_HOME` or `GHIDRA_ANALYZE` if `analyzeHeadless` is elsewhere.

## Script arguments and outputs

`Atari2600Recover.java` takes two arguments:

1. the label map (`ghidra/symbols/SimpleInvaders.labels.txt`);
2. the output directory (`ghidra/analysis`).

It reports:

```text
Reset vector: $F000
Instructions disassembled: 874
Functions: 28
Labels created: 275
```

The 874 instructions exclude the undocumented `LXA #$00` at `$F002`; the
listing prints that instruction as a comment line. The 275 labels created
plus the 28 function symbols equal the 303 entries in the map.

Outputs:

| File | Contents |
|------|----------|
| `ghidra/analysis/ghidra-listing.txt` | symbolic disassembly of the code region |
| `ghidra/analysis/ghidra-functions.txt` | 28 functions: entry, size |
| `ghidra/analysis/ghidra-symbols.txt` | sorted symbol table dump |
| `ghidra/analysis/data-map.txt` | hand-checked data table summary |

## GUI operations

| Task | Action |
|------|--------|
| Go to address | `G`, type hex or symbol |
| Disassemble one instruction | `D` at the cursor |
| Create function | `F` at the entry address |
| Rename label | `L` |
| Add plate comment | `;` |
| Toggle comment | `/` |
| References to current label | right-click > References > Show References to |
| References from current instruction | right-click > References > Show References from |
| Memory blocks | Window > Memory Map |
| Run a script | Window > Script Manager |
| Search for bytes | Search > Memory |
| Save project | File > Save Project |

## Disassembling past `$F002`

The stock 6502 language does not decode `$AB` (`LXA #$00`). After
disassembling `$F000` (`SEI`) and `$F001` (`CLD`):

1. Put the cursor at `$F004` (`TAY`) and press `D`.
2. Continue following the code.
3. Create `Start` at `$F000` with `F`.
4. Extend `Start`'s body in the function editor to `$F01D`, or let the
   script set the body across the two-byte gap.
5. Add a comment at `$F002`: `LXA #$00 (undocumented CLEAN_START)`.

## Disassembly tips

- **Follow `JSR` targets first.** Every call target is a routine; every
  routine is a paragraph of the game.
- **Use the register names.** Label `$02` as `WSYNC`, `$06` as `COLUP0`,
  `$0C` as `INPT4`, and so on before reading code; a listing full of
  `STA 0x0006` is much harder than `STA COLUP0`.
- **Name RAM early.** Once `$82` is `Lives`, references become obvious.
- **Check the opcode when an address has two names.** `$0D` is `PF0` on
  store and `INPT5` on read; `$0C` is `INPT4` on read and `REFP1` on
  write.
- **Treat decompiler output as a sketch.** It hides `WSYNC` timing,
  decimal mode (`SED`), and hardware side effects.

## Headless troubleshooting

| Symptom | Fix |
|---------|-----|
| `Could not find analyzeHeadless` | Set `GHIDRA_HOME` or `GHIDRA_ANALYZE` |
| Java version error | Install Java 21 (Ghidra 12 requires a recent JDK) |
| Script not found | Run from the repository root; `-scriptPath ghidra/scripts` is relative |
| Wrong addresses in listing | Check `-loader-baseAddr 0xf000` and the ROM hash |
| Only two instructions decoded | You are not using the recovery script; see the `LXA` section above |
| `-overwrite` refused | Close the project in the Ghidra GUI, or delete `ghidra/project` and rerun |

## Next

[Appendix 02 - Stella Reference](appendix-02-stella-reference.md)
