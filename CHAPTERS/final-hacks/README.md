# Final Hacks

This folder is the capstone of *Atari Hacking*. It holds the Deluxe ROM
build and points at the complete set of hacks in `../../hacks/`.

Build the Deluxe ROM here:

```sh
make
stella SimpleInvaders-deluxe.bin
```

Build every single hack and the Deluxe ROM from the reference binary:

```sh
python3 ../../tools/patch_rom.py build-all ../../roms/SimpleInvaders.bin ../../hacks
```

## The complete set

| Patch | Chapter | Title | Changes |
|-------|---------|-------|---------|
| `infinite-lives` | 10 | Infinite Lives | `DEC Lives` -> NOPs |
| `invincible` | 11 | Invincible | `JSR HitPlayer` -> NOPs |
| `one-life` | 12 | One-Life Run | starting lives 3 -> 1 |
| `auto-fire` | 13 | Auto-Fire | fire button branch -> NOPs |
| `laser-shield` | 14 | Laser Shield | both `UpdateFire` gates -> NOPs |
| `hyper-shot` | 15 | Hyper Shot | shot step/guard 3 -> 8 |
| `sniper-shot` | 16 | Sniper Shot | hit tolerance 10 -> 255 |
| `score-x10` | 17 | Score x10 | BCD add 1 -> `$10` |
| `frozen-enemies` | 18 | Frozen Enemies | `JSR UpdateEnemies` -> NOPs |
| `no-bombs` | 19 | No Bombs | skip `STA BombY` and drop sound |
| `blue-ship` | 20 | Blue Ship | color `$1E` -> `$8E` |
| `neon-arena` | 21 | Neon Arena | new 22-byte level table |
| `deluxe` | 22 | Deluxe Edition | six hacks composed |

## Verification

```sh
cd ..
./verify.sh
```

The script checks the book sources, builds every example, and rebuilds
all hacks into `../../hacks/`. The per-ROM SHA-256 list and side effects
are in `../appendix-07-patch-reference.md`.
