# Chapter 9 - The Recovered Analysis

> **Before you start:** [Chapter 8 - The Screen Path](chapter-08-the-screen-path.md)
>
> **Goal:** make the whole recovery reproducible from the command line,
> understand every output the recovery script writes, and prepare the
> symbol file that Stella and the patch chapters will use.

## What you'll learn

- what `Atari2600Recover.java` does, step by step;
- how to read the three analysis exports;
- how the recovered label map becomes `roms/SimpleInvaders.sym`;
- how to use the Ghidra GUI project for deeper questions;
- the checklist that proves the analysis is complete.

## The recovery script

`ghidra/recover.sh` finds Ghidra's `analyzeHeadless` and runs one import
and one Java post-script:

```sh
"$ANALYZE" "$PROJECT_DIR" AtariHacking \
    -import roms/SimpleInvaders.bin \
    -loader BinaryLoader \
    -loader-baseAddr 0xf000 \
    -processor 6502:LE:16:default \
    -scriptPath ghidra/scripts \
    -postScript Atari2600Recover.java ghidra/symbols/SimpleInvaders.labels.txt ghidra/analysis \
    -overwrite
```

The Java script does six jobs:

1. **Create the address-space blocks**: `TIA` at `$0000` (length `$40`),
   `RAM` at `$0080` (length `$80`), `RIOT` at `$0280` (length `$20`).
2. **Read the reset vector** at `$FFFC` and get `$F000`.
3. **Disassemble recursively**: worklist from `$F000`, follow `JSR`,
   `JMP`, branch targets, and fall-through; skip the two bytes of `LXA
   #$00` at `$F002`; stop at `$F6FC`; report 874 instructions.
4. **Create 28 functions** at the `code` entries and set `Start`'s body
   across the `LXA` gap.
5. **Apply 303 labels**: registers, variables, routines, local branch
   targets, and data tables.
6. **Export** three files:
   - `ghidra-listing.txt`: symbolic code listing including the `LXA`
     comment line;
   - `ghidra-functions.txt`: the 28 functions with address and size;
   - `ghidra-symbols.txt`: the full symbol table after labeling.

The script is idempotent: `-overwrite` replaces the imported program, so
you can run it after editing the labels file.

## The three exports

### `ghidra-listing.txt`

The listing is the book's primary code evidence. Every line shows:

```text
address  bytes        instruction with recovered names
F62F     c6 82        DEC Lives
F616     20 23 f6     JSR HitPlayer
F59D     c9 0a        CMP #0xa
```

Immediates remain in Ghidra's `#0xNN` form; memory addresses and call
targets use recovered names when the label map has one. Data bytes below
the code region are not in this file; the data map is in
`ghidra/analysis/data-map.txt` and Chapter 5.

Some operands show raw addresses because they are the second byte of a
two-byte pointer or an offset inside an array. For example, `$00d6` is
`PlayerGfxPtr+1` and `$0099` is `HudRPF1+2`. The variable table in
Appendix 4 lists the base addresses; add the offset in your head.

### `ghidra-functions.txt`

This export is the call-graph skeleton. It answers:

- what are the function entry addresses?
- how large is each function body?
- which names correspond to routines when you set breakpoints in Stella?

The `Start` body is 30 bytes rather than 2 because the script sets its
body across the undecoded `LXA` bytes.

### `ghidra-symbols.txt`

This export includes every primary and non-primary symbol Ghidra knows,
sorted by address. It is the cross-check for `SimpleInvaders.sym`: if a
name is missing in Stella, compare the symbol file with this list.

## The label map

`ghidra/symbols/SimpleInvaders.labels.txt` is a plain ASCII file with 303
entries:

```text
# Format: ADDRESS KIND NAME
0002 reg  WSYNC
0082 var  Lives
F623 code HitPlayer
F62F loc  HitPlayer_Done
F6FC data Digits
```

Kinds are conventions for the script and the book:

| Kind | Count | Meaning |
|------|------:|---------|
| `reg` | 54 | TIA/RIOT registers and ports |
| `var` | 61 | zero-page variables and arrays |
| `code` | 28 | function entry points |
| `loc` | 62 | local branch labels inside functions |
| `data` | 98 | data table/sprite labels (84 enemy ships + 14 others) |

The map is the result of the evidence in Chapters 1-8. If you disagree
with a name, change it in the file, rerun `recover.sh`, and rebuild the
symbol file; the rest of the workflow does not change.

## The Stella symbol file

`roms/SimpleInvaders.sym` is generated from the label map in DASM's `.sym`
shape:

```text
Lives                    0082     (R )
HitPlayer                f623     (R )
PlayfieldData            fb00     (R )
```

Each line has the name, a lowercase four-digit hex address, and the
`(R )` access marker. Stella loads it automatically when it sits next to
the ROM with the same base name. Because every hack in this book is a
same-length byte patch, all routine and variable addresses remain valid,
so the same `.sym` file can be copied beside every patched ROM. The
example Makefiles do exactly that.

If you ever edit labels, regenerate the `.sym` file from your map with a
small script rather than editing two symbol sources by hand.

## Opening the project in the GUI

`ghidra/recover.sh` leaves a project at `ghidra/project/AtariHacking.gpr`.
Open it in Ghidra (**File > Open Project**) to ask questions that are
easier interactively:

- **Who writes `Lives`?** Put the cursor on `DEC Lives` at `$F62F`, then
  **References > Show References to** `Lives`.
- **What calls `UpdateRandom`?** Right-click the label and inspect
  cross-references.
- **Where is `PlayerGfxPtr+1` written?** Go to `STA 0x00d6` and set a
  label `PlayerGfxPtr_hi` or a comment.
- **What does `SelectSprites` look like as C?** Open the decompiler for
  the function, but read the disassembly for timing and flags.

Useful Ghidra operations for this ROM:

| Operation | Shortcut / action |
|-----------|-------------------|
| Go To address | `G` |
| Disassemble | `D` |
| Create function | `F` |
| Rename label | `L` |
| Add comment | `;` |
| Show references | right-click > References |
| Show memory map | Window > Memory Map |
| Run a script | Window > Script Manager |

## The completeness checklist

The analysis is complete when these checks pass:

1. **Hash check**: `roms/SimpleInvaders.bin` matches the reference
   SHA-256.
2. **Entry check**: `$FFFC` and `$FFFE` both hold `$F000`.
3. **Disassembly check**: `recover.sh` reports 874 instructions, 28
   functions, 303 labels, and the only undecoded opcode is `LXA` at
   `$F002`.
4. **Code/data check**: all 874 instructions live in `$F000-$F6FB`; the
   first data label is `Digits` at `$F6FC`; no instruction crosses
   `$F6FC`; `$FB16-$FFFB` is all `$FF`.
5. **Function check**: every `JSR` target in the listing has a function
   label; every function has at least one tail `RTS`.
6. **RAM check**: every `$80-$F4` address accessed by an instruction has
   a label in the map; `$F5-$FF` is untouched or is stack storage.
7. **Symbol check**: `roms/SimpleInvaders.sym` contains `HitPlayer`,
   `Lives`, `Score`, `ShotY`, `EnemyX`, `BombY`, and `PlayfieldData`.
8. **Dynamic check**: in Stella, `break Start`, `break HitPlayer`,
   `watch Lives`, and `watch ShotY` all work by name and stop where the
   map says.

Run checks 1, 3, and 7 with the repository tools:

```sh
shasum -a 256 roms/SimpleInvaders.bin
./ghidra/recover.sh
grep -c '^F' ghidra/analysis/ghidra-listing.txt
grep -E '^(HitPlayer|Lives|Score|ShotY|EnemyX|BombY|PlayfieldData)' roms/SimpleInvaders.sym
```

## Porting the method to a new cartridge

The same workflow handles any 4K 2600 ROM:

1. Hash and size it; confirm a 4K image or adapt for bankswitching.
2. Import raw 6502 at `$F000` (or the bank base for other schemes).
3. Read `$FFFC` and `$FFFD` for the entry point.
4. Disassemble recursively, handling any undocumented opcodes
   (`LXA`, `LAX`, `SAX`, `DCP`, `ISB`, `SLO`, `RLA`, `SRE`, `RRA`).
5. Create functions at `JSR` targets and name them from TIA/RIOT access
   signatures.
6. Map variables by cross-referencing `$80-$FF` operands.
7. Split data from code at the last reachable instruction and label
   tables by their callers.
8. Build a `.sym` file and verify the map in Stella with breakpoints and
   watchpoints.
9. Only then write byte patches with expected-byte checks.

Bankswitched cartridges add hotspots that switch banks during execution;
you would analyze each 4K bank separately and annotate the hotspots.
SimpleInvaders is the simplest case, and the method scales outward from
it.

## Checkpoint

1. What are the six jobs of `Atari2600Recover.java`?
2. What are the five label kinds and their counts?
3. Where do the symbols in `roms/SimpleInvaders.sym` come from?
4. Why does the same `.sym` file work with every patch?
5. Name four items on the completeness checklist.

## What you learned

| Artifact | Use |
|----------|-----|
| `ghidra/analysis/ghidra-listing.txt` | line-by-line code evidence |
| `ghidra/analysis/ghidra-functions.txt` | function addresses and sizes |
| `ghidra/analysis/ghidra-symbols.txt` | label cross-check |
| `ghidra/analysis/data-map.txt` | table boundaries and formats |
| `roms/SimpleInvaders.sym` | live names in Stella's debugger |

## Exercises

1. Change one label in a copy of the label map, run the script, and
   observe the three exports change.
2. In the Ghidra GUI, add comments to `ReadInput`, `UpdateFire`, and
   `HitPlayer`; save the project.
3. Use `grep` on `ghidra-listing.txt` to count every `JSR`; join the
   targets against the function map and confirm none are missing.
4. Export a new `.sym` from your own renamed map and test `break` on one
   renamed routine in Stella.
5. Run the completeness checklist on the original ROM and write down each
   answer.

## Next

[Chapter 10 - Hack 01: Infinite Lives](chapter-10-hack-01-infinite-lives.md)
