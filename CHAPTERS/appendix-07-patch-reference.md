# Appendix 07 - Patch Reference

> **Part of:** the appendices, after [Appendix 06](appendix-06-undocumented-opcodes.md).
>
> **Purpose:** every byte patch in the book, its checked old bytes, its
> built ROM hash, and its side effects.

## Reference identity

```text
file:   roms/SimpleInvaders.bin
size:   4096 bytes
sha256: 8e9f65276e591cc68570c9be9507d5fc94c0f302c03bdcaf842aa7331eb8f4ce
```

File offset = address - `$F000`. Every patch checks its old bytes and
refuses any ROM whose size or SHA-256 differs from the reference.

## Single hacks

| Patch | Ch | Address | Offset | Old -> New | Effect |
|-------|----|---------|--------|------------|--------|
| `infinite-lives` | 10 | `$F62F` | `$062F` | `c6 82` -> `ea ea` | `DEC Lives` -> `NOP NOP`; lives never drop |
| `invincible` | 11 | `$F616` | `$0616` | `20 23 f6` -> `ea ea ea` | `JSR HitPlayer` -> NOPs; no bomb damage |
| `one-life` | 12 | `$F03B` | `$003B` | `03` -> `01` | `LDA #3` -> `LDA #1` in `Initialize` |
| `auto-fire` | 13 | `$F541` | `$0541` | `f0 14` -> `ea ea` | fire-button `BEQ` -> NOPs |
| `laser-shield` | 14 | `$F541`, `$F547` | `$0541`, `$0547` | `f0 14` -> `ea ea`; `d0 0e` -> `ea ea` | both `UpdateFire` gates NOPed; pinned shot |
| `hyper-shot` | 15 | `$F574`, `$F579` | `$0574`, `$0579` | `03` -> `08` twice | `CMP #3`/`SBC #3` -> `#8`/`#8` |
| `sniper-shot` | 16 | `$F59E` | `$059E` | `0a` -> `ff` | `CMP #10` -> `CMP #255` horizontal tolerance |
| `score-x10` | 17 | `$F5B7` | `$05B7` | `01` -> `10` | `ADC #1` -> `ADC #$10` in BCD |
| `frozen-enemies` | 18 | `$F478` | `$0478` | `20 4c f6` -> `ea ea ea` | `JSR UpdateEnemies` -> NOPs |
| `no-bombs` | 19 | `$F6AB`, `$F6AD` | `$06AB`, `$06AD` | `85 e7` -> `ea ea`; `20 b5 f6` -> `ea ea ea` | skip `STA BombY` and drop sound |
| `blue-ship` | 20 | `$F76B` | `$076B` | `1e` -> `8e` | `PlayerShip` color gold -> blue |
| `neon-arena` | 21 | `$FB00-$FB15` | `$0B00-$0B15` | 22-byte level table replacement | new background and 4 bands |

## Side effects at a glance

| Patch | Side effects to know |
|-------|----------------------|
| `infinite-lives` | ship still explodes and respawns; game over unreachable |
| `invincible` | no explosion or explosion sound; bomb passes through to ground |
| `one-life` | one HUD bar; game over after one hit; `Lives > 3` would break HUD table bounds |
| `auto-fire` | fires without button whenever shot slot is free; button ignored |
| `laser-shield` | shot pinned at row 62; cannot hit high enemies; continuous shot sound |
| `hyper-shot` | step 8 equals hit window; `CMP` guard must change with `SBC` |
| `sniper-shot` | horizontal check always passes; vertical window still applies |
| `score-x10` | 10 points per kill; wraps at 999 to 000 after 100 kills |
| `frozen-enemies` | enemies never weave, descend, drop bombs, or ground-explode; spawns still work |
| `no-bombs` | enemy movement and ground explosions stay; `BombTimer` still cycles silently |
| `blue-ship` | ship and shot become blue; explosion frames keep their own colors |
| `neon-arena` | 55+2+20+4 rows must sum to 81; pointer stays `$FB00` |

## Composite: `deluxe`

Chapter 22 composes six leaf patches with seven byte edits:

```text
infinite-lives  $F62F  c6 82 -> ea ea
auto-fire       $F541  f0 14 -> ea ea
hyper-shot      $F574  03 -> 08
                $F579  03 -> 08
sniper-shot     $F59E  0a -> ff
blue-ship       $F76B  1e -> 8e
neon-arena      $FB00  original 22 bytes -> neon 22 bytes
```

Laser Shield is intentionally not in Deluxe; it overlaps `$F541` with
Auto-Fire and would pin the shot, negating Hyper Shot and Sniper Shot.
Invincible, No Bombs, and Frozen Enemies are left out as separate
challenge modes.

## Built ROM SHA-256 hashes

| ROM | SHA-256 |
|-----|---------|
| `SimpleInvaders.bin` (original) | `8e9f65276e591cc68570c9be9507d5fc94c0f302c03bdcaf842aa7331eb8f4ce` |
| `SimpleInvaders-infinite-lives.bin` | `169421ff1e1de29a9525ff9588b33e36c846b90d20e8c6af5d6a47c39755f08d` |
| `SimpleInvaders-invincible.bin` | `a7fbca97deac9af165025eb8cd1bfcb14f221ff063c452b72e073135adea88b7` |
| `SimpleInvaders-one-life.bin` | `d699f6afd7723bcb06d0425ecf9a3e2fde12cdb30b47a40317467bfb8961e3b6` |
| `SimpleInvaders-auto-fire.bin` | `d16797f16d03a6979de29ca7cc48e418b2e273f6bd0b972008a9105832830501` |
| `SimpleInvaders-laser-shield.bin` | `cb706d1a9009ae2b407176b8ff4e7d6b2d9694005d3df1615692dd83dff1f65c` |
| `SimpleInvaders-hyper-shot.bin` | `e137ea669ce377cdd194cd304ceea34fb1647af9985e734dd4521856ba688e74` |
| `SimpleInvaders-sniper-shot.bin` | `7229d4eb800dc4581f9b62b0f0adad445981e7978f8a03b60d8736068f6c4a4e` |
| `SimpleInvaders-score-x10.bin` | `8edfa616f46815224429f5abab239e1422f42b152494e19ac2f544b364bb806b` |
| `SimpleInvaders-frozen-enemies.bin` | `19b34f7f44efdd2dd97e44918e319889f55484c7fe3a0b8e9f45a69b3c3370ed` |
| `SimpleInvaders-no-bombs.bin` | `c110ba1fd0b4ac8a2aad739a43919b1aaff73584c332881112a2378cecbe75d9` |
| `SimpleInvaders-blue-ship.bin` | `50f8d6cef1712fa6d7f9b1403b7a178220ec7674a54d310216e58e196a3f8be5` |
| `SimpleInvaders-neon-arena.bin` | `5df0ae204282689564c3b10b5e824e735ce7dc686d8d11365eb9c6e52d38974f` |
| `SimpleInvaders-deluxe.bin` | `8510ee088a66d3059d809ae5c2994080ad5232b65035aa6279fd308f16f6db1d` |

## Quick commands

```sh
python3 tools/patch_rom.py list
python3 tools/patch_rom.py info deluxe
python3 tools/patch_rom.py apply infinite-lives roms/SimpleInvaders.bin out.bin
python3 tools/patch_rom.py build-all roms/SimpleInvaders.bin hacks
```

## Next

[Appendix 08 - Opcode Cheat Sheet](appendix-08-opcode-cheat-sheet.md)
