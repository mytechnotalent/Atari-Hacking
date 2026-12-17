# Atari Hacking Syllabus

This is the full chapter map for *Atari Hacking*. The numbering matches
the repository convention:

- Preambles: `preamble-00`, `preamble-01`, ...
- Chapters: `chapter-01`, `chapter-02`, ...
- Appendices: `appendix-01`, `appendix-02`, ...

**Status:** the book is complete: preambles 00-09 (10), chapters 01-22
(22), appendices 01-11 (11), examples ch10-ch22 (13), and hacks (13).

---

## Part 0 - Preambles (00-09)

Foundations for reverse engineering and patching.

| # | File | Focus |
|---:|------|-------|
| 0 | `preamble-00-setup.md` | Tools, reference hash, repository layout, legal note |
| 1 | `preamble-01-what-is-a-2600.md` | Chips, address space, TIA, frame, why hacking works |
| 2 | `preamble-02-the-6507.md` | Registers, flags, listing format, encodings, stack, LXA |
| 3 | `preamble-03-the-tia-and-riot.md` | Register map, aliases, timing as evidence |
| 4 | `preamble-04-the-rom-image.md` | File offsets, vectors, hashing, expected bytes |
| 5 | `preamble-05-ghidra.md` | Raw import at $F000, disassembly, labels, headless export |
| 6 | `preamble-06-stella.md` | Debugger commands, symbol file, proof sessions |
| 7 | `preamble-07-reverse-engineering-method.md` | Evidence, finding cards, side-effect rule |
| 8 | `preamble-08-patching-discipline.md` | NOP, immediates, branches, same-length patches |
| 9 | `preamble-09-tools-of-the-book.md` | Repository tour and commands |

---

## Part 1 - Recovering SimpleInvaders (Chapters 01-09)

| # | File | Focus |
|---:|------|-------|
| 1 | `chapter-01-first-look.md` | Hash, vectors, four regions, first Ghidra pass |
| 2 | `chapter-02-the-frame.md` | Frame loop and the five frame routines |
| 3 | `chapter-03-naming-the-routines.md` | 28-function map and naming evidence |
| 4 | `chapter-04-the-ram-map.md` | 61 variables/arrays in $80-$F4, stack budget |
| 5 | `chapter-05-the-code-data-boundary.md` | Data at $F6FC, tables, sprites, 84 enemy records, level data |
| 6 | `chapter-06-the-player-path.md` | Input, movement, fire, shot, hit test, BCD score |
| 7 | `chapter-07-the-enemy-and-game-state-path.md` | State machine, LFSR, spawn, bomb, HitPlayer, sounds |
| 8 | `chapter-08-the-screen-path.md` | VerticalBlank, sprites, HUD, positioning, kernel |
| 9 | `chapter-09-the-recovered-analysis.md` | Reproducible exports, symbol file, completeness checklist |

---

## Part 2 - Hacking SimpleInvaders (Chapters 10-22)

| # | File | Patch | Target |
|---:|------|-------|--------|
| 10 | `chapter-10-hack-01-infinite-lives.md` | `infinite-lives` | `$F62F` DEC Lives |
| 11 | `chapter-11-hack-02-invincible.md` | `invincible` | `$F616` JSR HitPlayer |
| 12 | `chapter-12-hack-03-one-life-run.md` | `one-life` | `$F03B` LDA #3 |
| 13 | `chapter-13-hack-04-auto-fire.md` | `auto-fire` | `$F541` fire BEQ |
| 14 | `chapter-14-hack-05-laser-shield.md` | `laser-shield` | `$F541`, `$F547` both gates |
| 15 | `chapter-15-hack-06-hyper-shot.md` | `hyper-shot` | `$F574`, `$F579` step/guard |
| 16 | `chapter-16-hack-07-sniper-shot.md` | `sniper-shot` | `$F59E` CMP #10 |
| 17 | `chapter-17-hack-08-score-x10.md` | `score-x10` | `$F5B7` ADC #1 |
| 18 | `chapter-18-hack-09-frozen-enemies.md` | `frozen-enemies` | `$F478` JSR UpdateEnemies |
| 19 | `chapter-19-hack-10-no-bombs.md` | `no-bombs` | `$F6AB`, `$F6AD` bomb drop |
| 20 | `chapter-20-hack-11-blue-ship.md` | `blue-ship` | `$F76B` color byte |
| 21 | `chapter-21-hack-12-neon-arena.md` | `neon-arena` | `$FB00-$FB15` level table |
| 22 | `chapter-22-capstone-deluxe.md` | `deluxe` | six patches composed |

---

## Appendices (01-11)

| # | File | Content |
|---:|------|---------|
| 1 | `appendix-01-ghidra-reference.md` | Import, headless, GUI, disassembly tips |
| 2 | `appendix-02-stella-reference.md` | Commands, symbols, verification sessions |
| 3 | `appendix-03-function-map.md` | 28 functions, call tree, patch addresses |
| 4 | `appendix-04-ram-map.md` | Complete variable map and reference index |
| 5 | `appendix-05-data-map.md` | Complete data map and formats |
| 6 | `appendix-06-undocumented-opcodes.md` | LXA and illegal opcodes in Ghidra/Stella |
| 7 | `appendix-07-patch-reference.md` | All patches, side effects, SHA-256 hashes |
| 8 | `appendix-08-opcode-cheat-sheet.md` | Encodings, branches, BCD, offsets |
| 9 | `appendix-09-glossary.md` | Terms |
| 10 | `appendix-10-sources.md` | References and further reading |
| 11 | `appendix-11-troubleshooting.md` | Common failures and fixes |
