# Chapter 1 - First Look at the ROM

> **Before you start:** [Preamble 9 - The Tools of the Book](preamble-09-tools-of-the-book.md)
>
> **Goal:** open the unknown 4K image, find its entry point, draw the first
> map of code and data, and import it into Ghidra.

## What you'll learn

- how the 4,096 bytes divide into code, padding, data, free space, and
  vectors;
- how the reset vector at `$FFFC` points to `Start` at `$F000`;
- how the first routine, `CLEAN_START`, clears the machine;
- why Ghidra's stock 6502 module stops at `$F002` and how to get past it.

## The first bytes

The reference binary is 4,096 bytes with this identity:

```text
sha256 8e9f65276e591cc68570c9be9507d5fc94c0f302c03bdcaf842aa7331eb8f4ce
```

Read the end first, because the end names the beginning:

```sh
xxd -s 0x0ffc -l 4 roms/SimpleInvaders.bin
```

```text
00000ffc: 00 f0 00 f0
```

The 6507 reads a 16-bit little-endian word at `$FFFC` after reset. The
bytes `00 F0` are `$F000`. The next two bytes at `$FFFE` are the IRQ/BRK
vector and also point to `$F000`. The processor starts at the base of the
cartridge. `[6502 Card]`

Now read the first bytes:

```sh
xxd -l 32 roms/SimpleInvaders.bin
```

```text
00000000: 78d8 ab00 a8ca 9a48 d0fb 201e f0a9 0185  x......H.. .....
00000010: eb85 eca9 ff85 dca9 0085 de4c cff0 a900  ...........L....
```

Convert file offsets to ROM addresses by adding `$F000`:

| Offset | Address | Bytes | Instruction |
|--------|---------|-------|-------------|
| `$0000` | `$F000` | `78` | `SEI` |
| `$0001` | `$F001` | `D8` | `CLD` |
| `$0002` | `$F002` | `AB 00` | `LXA #$00` (undocumented) |
| `$0004` | `$F004` | `A8` | `TAY` |
| `$0005` | `$F005` | `CA` | `DEX` |
| `$0006` | `$F006` | `9A` | `TXS` |
| `$0007` | `$F007` | `48` | `PHA` |
| `$0008` | `$F008` | `D0 FB` | `BNE $F005` |
| `$000A` | `$F00A` | `20 1E F0` | `JSR $F01E` |
| `$000D` | `$F00D` | `A9 01` | `LDA #$01` |
| `$000F` | `$F00F` | `85 EB` | `STA $EB` |
| `$0011` | `$F011` | `85 EC` | `STA $EC` |
| `$0013` | `$F013` | `A9 FF` | `LDA #$FF` |
| `$0015` | `$F015` | `85 DC` | `STA $DC` |
| `$0017` | `$F017` | `A9 00` | `LDA #$00` |
| `$0019` | `$F019` | `85 DE` | `STA $DE` |
| `$001B` | `$F01B` | `4C CF F0` | `JMP $F0CF` |

This is the standard 2600 startup. `CLEAN_START` disables interrupts
(`SEI`), clears decimal mode (`CLD`), zeroes `A`, `X`, and `Y` through
the undocumented `LXA #$00`, sets the stack pointer to `$FF` in the loop,
and falls into a `JSR $F01E`. Then the program sets two bytes (`$EB` and
`$EC`) to 1, hides an object (`$DC = $FF`), zeroes `$DE`, and jumps to
`$F0CF`. You will recover every one of those names in the next two
chapters.

## The four regions of the 4K image

A quick statistical pass over the bytes gives the first rough map:

| ROM range | File range | Size | Kind |
|-----------|------------|------|------|
| `$F000-$F6FB` | `$0000-$06FB` | 1,788 | code (plus a 91-byte zero pad at `$F2A5-$F2FF`) |
| `$F6FC-$FB15` | `$06FC-$0B15` | 1,050 | data tables (plus 118-byte zero pad `$FA8A-$FAFF`) |
| `$FB16-$FFFB` | `$0B16-$0FFB` | 1,254 | free space, filled with `$FF` |
| `$FFFC-$FFFF` | `$0FFC-$0FFF` | 4 | reset and IRQ vectors |

The boundary at `$F6FC` is visible in the disassembly: the last routine
ends with `RTS` at `$F6FB`. There are no reachable instructions after it.
The boundary at `$FB16` is visible in hex: from there to the vectors every
byte is `$FF`, the erased EPROM fill. Almost a third of the cartridge is
unused. `[6502 Card]`

## Import into Ghidra

Whether you use the GUI or the headless script, the import settings are
the same:

| Setting | Value |
|---------|-------|
| Format | `Raw Binary` |
| Language | `6502:LE:16:default` |
| Base address | `$F000` |
| Block name | `ROM` |

In the GUI, open **File > Import File**, set those values, and accept.
Then create uninitialized blocks for `TIA` (`$0000`, `$40`), `RAM`
(`$0080`, `$80`), and `RIOT` (`$0280`, `$20`) so the rest of the address
space can hold labels. Put the cursor at `$F000` and press `D` to
disassemble.

Ghidra's stock 6502 instruction decoder disassembles `SEI` and `CLD` and
then stops at `$F002`: `$AB` is not in the standard 6502 language. In the
GUI, put the cursor at `$F004` and press `D` to resume. In the headless
script, those two bytes are skipped explicitly and the listing shows them
as a comment:

```text
F002  ab 00       LXA #$00          ; undocumented, not in stock 6502.slaspec
F004  a8          TAY
```

The script then follows every `JSR`, `JMP`, branch, and fall-through from
`$F000`. It finds 874 decoded instructions across the code region and
creates the 28 functions you will meet in Chapter 3.

## Run the headless recovery

From the repository root:

```sh
./ghidra/recover.sh
```

The important lines of its output are:

```text
Reset vector: $F000
Instructions disassembled: 874
Functions: 28
Labels created: 275
Wrote .../ghidra/analysis/ghidra-listing.txt
```

Open `ghidra/analysis/ghidra-listing.txt` and read the first eighty lines.
The addresses, bytes, and symbolic operands are all there, in order.

## Test it in Stella

Start the original ROM and open the debugger with the backtick key:

```sh
stella roms/SimpleInvaders.bin
```

```text
break Start
```

Press `run` and reset the console. The debugger stops at `$F000`. Step
through `SEI`, `CLD`, `LXA #$00`, and the stack-clear loop. Watch the
stack pointer settle at `$FF`, then step into `JSR Initialize`. You have
just watched the first three instructions you found in the binary execute
on the emulated 6507.

Because the `.sym` file sits next to the ROM, `break Start` works by name.

## The map so far

```text
$F000  Start
        CLEAN_START: SEI, CLD, LXA #0, TAY, DEX/TXS/PHA loop
        JSR $F01E          ; Initialize, name recovered later
        set $EB=1, $EC=1
        $DC = $FF, $DE = 0
        JMP $F0CF          ; NextFrame, name recovered later
...
$F6FB  RTS                  ; last code byte
$F6FC  data begins
...
$FB15  last data byte
$FB16-$FFFB  free $FF bytes
$FFFC  $F000  reset vector
$FFFE  $F000  IRQ vector
```

This is enough to begin reading the frame. The rest of Part 1 fills in
the names.

## Checkpoint

1. What are the reset and IRQ vectors, and where do they point?
2. Why does the code region end at `$F6FB`?
3. What does `CLEAN_START` do, and which instruction is undocumented?
4. How many bytes are free in the cartridge, and what fills them?
5. Which Ghidra language and base address do you choose for this ROM?

## What you learned

| Idea | Evidence |
|------|----------|
| Entry point | `$FFFC` holds `$F000` |
| Startup | `SEI`, `CLD`, `LXA`, stack-clear loop |
| Code/data split | last `RTS` at `$F6FB`, data starts `$F6FC` |
| Free space | 1,254 bytes of `$FF` from `$FB16` to `$FFFB` |
| Ghidra quirk | stock 6502 does not decode `$AB` |

## Exercises

1. Recompute the sizes of the four regions from the table and confirm
   they sum to 4,096.
2. Find the `JSR $F01E` at `$F00A` and the `JMP $F0CF` at `$F01B` in the
   Ghidra listing.
3. In Stella, step through the `BNE $F005` loop and record the values of
   `X`, `SP`, and `A` on the last pass.
4. Add a comment at `$F000` in Ghidra describing `CLEAN_START`.
5. Use `xxd` to find the first `$FF` byte after `$FB15`.

## Next

[Chapter 2 - The Frame](chapter-02-the-frame.md)
