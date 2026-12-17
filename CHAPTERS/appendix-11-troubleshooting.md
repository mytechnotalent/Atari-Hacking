# Appendix 11 - Troubleshooting

> **Part of:** the appendices, after [Appendix 10](appendix-10-sources.md).
>
> **Purpose:** fix the common failures in the tools, the book checks, the
> Ghidra recovery, Stella sessions, and the patches.

## Reference ROM problems

**`patch_rom.py` says "is not the reference SimpleInvaders.bin".**
The file's size or SHA-256 differs from
`8e9f65276e591cc68570c9be9507d5fc94c0f302c03bdcaf842aa7331eb8f4ce`.
Use the exact file from `roms/SimpleInvaders.bin`; do not patch a stale
build from `bin/` of another repository.

**`xxd` offsets do not match the book.**
Remember file offset = ROM address - `$F000`. `$F62F` is offset `$062F`,
not `$F62F`.

## Ghidra problems

**Only two instructions disassembled at `$F000`.**
Ghidra stopped at the undocumented `LXA #$00` at `$F002`. Use
`./ghidra/recover.sh`, or in the GUI place the cursor at `$F004` and
press `D`; see Appendix 6.

**Listing shows raw addresses like `STA 0x0082` instead of names.**
The labels were not applied. Run the recovery script, or import the label
map with `Atari2600Recover.java`; make sure the `RAM` block `$0080-$00FF`
exists.

**`Could not find analyzeHeadless`.**
Set `GHIDRA_HOME` to the unpacked Ghidra directory:

```sh
GHIDRA_HOME=/path/to/ghidra_12.1.4_PUBLIC ./ghidra/recover.sh
```

or set `GHIDRA_ANALYZE=/path/to/support/analyzeHeadless`.

**`analyzeHeadless` fails on Java.**
Check `java -version`; Ghidra 12 needs a recent JDK (Java 21 works). Set
`JAVA_HOME` to that JDK if needed.

**Project is locked or `-overwrite` fails.**
Close the project in the Ghidra GUI, or remove `ghidra/project/` and run
`recover.sh` again. The directory is ignored by git and can be rebuilt.

**Function body for `Start` is 2 bytes.**
The two undecoded `LXA` bytes break Ghidra's automatic body. The script
sets the body to `$F000-$F01D`; in the GUI edit the function body range
or create the function again after disassembling `$F004`.

## Stella problems

**`break HitPlayer` says unknown symbol.**
The `.sym` file is missing or not beside the ROM, or its base name does
not match. For example, `SimpleInvaders-infinite-lives.bin` needs
`SimpleInvaders-infinite-lives.sym`. The `hacks/` and example builds copy
the file; if you build manually, copy `roms/SimpleInvaders.sym` beside
your ROM and rename it to match the base name. You can also use numeric
addresses: `break $f623`, `watch $82`.

**A breakpoint never fires in the hack.**
That may be the proof. For example, Invincible removes `JSR HitPlayer`,
so `break HitPlayer` never stops; Frozen Enemies removes the call to
`UpdateEnemies`, so `break UpdateEnemies` never stops. Check the patch
table in Appendix 7.

**The screen looks wrong after a level or color patch.**
Check the data edit. For Neon Arena, the four band lengths must sum to
81 and the terminator must remain `$00`. For Blue Ship, confirm you
edited `$F76B`, not the graphics row at `$F763`.

**`stella --version` opens the GUI.**
Stella 7.0 prints its version with `stella --version` only if the
arguments parse; `stella --help` prints the full usage and feature list.
The GUI opening on an invalid argument is normal.

## Book and script problems

**`check_book.py` reports non-ASCII.**
Edit the file to replace curly quotes, em dashes, or other non-ASCII
characters with plain ASCII (`'`, `"`, `-`, `...`). The project
convention is ASCII only, and the checker enforces it.

**`check_book.py` reports a heredoc marker `< <` (written as two less-than
characters).**
The convention forbids heredocs in repository files. Replace the shell
heredoc with a Python script file or plain commands. (The checker looks
for two consecutive less-than characters.)

**`check_book.py` reports missing `## Checkpoint`, `## Exercises`, or
`## Next`.**
Book chapters must contain those sections. Add the missing heading; the
checker's rules are in `tools/check_book.py`.

**`verify.sh` fails in an example directory.**
Run the failing command by hand to see the patcher's message:

```sh
cd CHAPTERS/examples/chXX
make clean
make
```

If the error is an expected-byte mismatch, the input ROM is wrong or
the patch definition was edited without updating the expected bytes.

**Python `ModuleNotFoundError` or syntax error.**
The tools use only the standard library and need Python 3.10 or newer.
Check `python3 --version`; the Makefiles call `python3`.

## Patch debugging checklist

When a patched ROM behaves unexpectedly:

1. **Recheck the hash** of the input ROM and the output ROM.
2. **Run `python3 tools/patch_rom.py info NAME`** and compare every
   address and old byte with `ghidra/analysis/ghidra-listing.txt`.
3. **Verify the bytes in the output** with `xxd -s OFFSET -l LENGTH`.
4. **Confirm instruction lengths:** a `JSR` needs three NOPs; a `DEC zp`
   needs two; a branch needs two.
5. **Check flags and registers** at the patched site in Stella with
   `step`.
6. **Check side effects** listed in Appendix 7 (data bounds, sound
   timers, shot state, enemy state).
7. **Check frame timing:** the debugger status should stay near 262
   scanlines; all book patches are same-length and stay within overscan.

If all seven pass and the behavior still surprises you, you have found a
new side effect worth documenting. That is a contribution to the book,
not a failure.

## Next

Return to the [book table of contents](README.md).
