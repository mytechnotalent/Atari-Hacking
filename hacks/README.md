# Built Hacks

These ROMs are generated from `../roms/SimpleInvaders.bin` by:

```sh
python3 tools/patch_rom.py build-all roms/SimpleInvaders.bin hacks
```

Each `.bin` has a matching `.sym` file with the recovered names for
Stella. Every ROM is 4,096 bytes and matches the SHA-256 list in
`CHAPTERS/appendix-07-patch-reference.md`.

| ROM | Chapter | Patch |
|-----|---------|-------|
| `SimpleInvaders-infinite-lives.bin` | 10 | `infinite-lives` |
| `SimpleInvaders-invincible.bin` | 11 | `invincible` |
| `SimpleInvaders-one-life.bin` | 12 | `one-life` |
| `SimpleInvaders-auto-fire.bin` | 13 | `auto-fire` |
| `SimpleInvaders-laser-shield.bin` | 14 | `laser-shield` |
| `SimpleInvaders-hyper-shot.bin` | 15 | `hyper-shot` |
| `SimpleInvaders-sniper-shot.bin` | 16 | `sniper-shot` |
| `SimpleInvaders-score-x10.bin` | 17 | `score-x10` |
| `SimpleInvaders-frozen-enemies.bin` | 18 | `frozen-enemies` |
| `SimpleInvaders-no-bombs.bin` | 19 | `no-bombs` |
| `SimpleInvaders-blue-ship.bin` | 20 | `blue-ship` |
| `SimpleInvaders-neon-arena.bin` | 21 | `neon-arena` |
| `SimpleInvaders-deluxe.bin` | 22 | `deluxe` |

Run one with:

```sh
stella hacks/SimpleInvaders-deluxe.bin
```
