# Chapter 4 - The RAM Map

> **Before you start:** [Chapter 3 - Naming the Routines](chapter-03-naming-the-routines.md)
>
> **Goal:** map every variable SimpleInvaders keeps in `$80-$F4` from
> instruction operands alone, and prove where the stack can live safely.

## What you'll learn

- why 2600 variables start at `$80`, not `$00`;
- how to find a variable's role from its readers and writers;
- the complete SimpleInvaders RAM layout: score/HUD, kernel, player,
  enemy, game state, and sound;
- what the missing `PrevX` variable teaches about build flags.

## The two halves of page zero

On the 2600, `$00-$7F` is the TIA's address space; `$80-$FF` is the RIOT's
128 bytes of RAM. The stack pointer starts at `$FF` and grows downward,
which means variables and stack share one page. SimpleInvaders solves the
collision by placing variables from `$80` upward and keeping the top
eleven bytes (`$F5-$FF`) free for the deepest call chain. `[Stella]`

A variable is just a label on an address, recovered the same way as a
routine label:

1. Look at `STA $XX` / `LDA $XX` operands in the listing.
2. The instruction that writes it reveals its type (counter, pointer,
   flag, array).
3. The instructions that read it reveal its role.
4. `LDX`/`LDY` indexed accesses reveal arrays.

Ghidra's `ghidra-symbols.txt` lists the result. Here is the evidence
behind each group.

## Score and HUD variables: `$80-$A6`

| Address | Size | Name | Evidence |
|---------|-----:|------|----------|
| `$80` | 1 | `Score` | BCD low byte; incremented under `SED` in `CheckEnemyHit`, printed as tens/ones |
| `$81` | 1 | `ScoreHi` | hundreds digit; incremented on carry, reset above `$10` |
| `$82` | 1 | `Lives` | set to 3 in `Initialize`, decremented in `HitPlayer`, tested for game over |
| `$83` | 1 | `TensOff` | `Times6` offset for tens digit in `PrepareHud` |
| `$84` | 1 | `OnesOff` | `Times6` offset for ones digit |
| `$85` | 1 | `HundredsOff` | `Times6` offset for hundreds digit |
| `$86` | 1 | `DigitColor` | color byte copied from `Digits + TensOff + 5` |
| `$87` | 8 | `HudPF0` | one playfield-left pattern byte per HUD row (only rows 2-6 used) |
| `$8F` | 8 | `HudLPF1` | left/score `PF1` pattern per HUD row |
| `$97` | 8 | `HudRPF1` | right/lives `PF1` pattern per HUD row |
| `$9F` | 8 | `HudColorRows` | `COLUPF` color for each HUD row |

The HUD arrays are filled by `PrepareHud` (`$F20F`) and read by
`VisibleFrame`'s HUD loop (`$F30A`) and `DrawHudLine` (`$F3E5`). The
indexed stores (`STA HudPF0+2,X`, `STA HudLPF1+2,X`) are the tell: eight
bytes each, contiguous.

## Kernel state: `$A7-$CE`

| Address | Size | Name | Evidence |
|---------|-----:|------|----------|
| `$A7` | 1 | `Row` | counts visible kernel rows 0..`$51` (81) |
| `$A8` | 1 | `BandIndex` | indexes `BandLen`, `BandPF0/1/2`, `BandCPF` |
| `$A9` | 1 | `WriteBand` | flag telling the next kernel row to load a new band |
| `$AA` | 1 | `NextPF0` | staged playfield `PF0` for band change |
| `$AB` | 1 | `NextPF1` | staged `PF1` |
| `$AC` | 1 | `NextPF2` | staged `PF2` |
| `$AD` | 1 | `NextCPF` | staged playfield color |
| `$AE` | 1 | `RowsToBand` | countdown of rows left in current band |
| `$AF` | 6 | `BandLen` | per-band row counts, filled by `BuildPlayfield` |
| `$B5` | 6 | `BandPF0` | per-band `PF0` patterns |
| `$BB` | 6 | `BandPF1` | per-band `PF1` patterns |
| `$C1` | 6 | `BandPF2` | per-band `PF2` patterns |
| `$C7` | 6 | `BandCPF` | per-band playfield colors |
| `$CD` | 2 | `PfPtr` | 16-bit pointer into `PlayfieldData` |

`BuildPlayfield` fills these arrays from the level table; `VisibleFrame`
reads them band by band. The six-element arrays match
`PLAYFIELD_BANDS = 6` though the shipped level uses four bands and a
terminator.

## Current-row staging and player: `$CF-$DA`

| Address | Size | Name | Evidence |
|---------|-----:|------|----------|
| `$CF` | 1 | `CurGRP0` | next `GRP0` byte staged in the kernel |
| `$D0` | 1 | `CurGRP1` | next `GRP1` byte |
| `$D1` | 1 | `CurENAM0` | next shot enable |
| `$D2` | 1 | `CurENAM1` | next bomb enable |
| `$D3` | 1 | `PlayerX` | ship horizontal position, moved by `UpdatePlayer` |
| `$D4` | 1 | `PlayerColor` | color loaded from `PlayerGfxPtr` record |
| `$D5` | 2 | `PlayerGfxPtr` | 16-bit pointer to ship or blast sprite record |
| `$D7` | 1 | `JetExpl` | player explosion countdown (0 = alive) |
| `$D8` | 1 | `Respawn` | post-death invulnerability countdown |
| `$D9` | 1 | `ShotX` | shot column, set to `PlayerX + 3` |
| `$DA` | 1 | `ShotY` | shot row; `$FF` means hidden |

Notice the address gap: the source's optional `PrevX` variable does not
exist in the shipped ROM because `PF_COLLISION` is 0. The next variable
takes `$D4` directly. Ghidra's disassembly has no `CXP0FB` access in
`UpdatePlayer`, confirming the compile-time flag from the binary alone.

## Enemy and bomb: `$DB-$EA`

| Address | Size | Name | Evidence |
|---------|-----:|------|----------|
| `$DB` | 1 | `EnemyX` | masked from `Random` in `SpawnEnemy`, moved in `UpdateEnemies` |
| `$DC` | 1 | `EnemyY` | masked from `Random`, incremented every move tick |
| `$DD` | 1 | `EnemyDX` | signed horizontal step from `EnemyDXTable` |
| `$DE` | 1 | `EnemyCount` | enemies left in wave; decremented on kill/ground hit |
| `$DF` | 1 | `EnemyMoveTimer` | every fourth frame advances `EnemyX`/`EnemyY` |
| `$E0` | 1 | `EnemyType` | 0..83 index into the 84 enemy ship records |
| `$E1` | 1 | `TypeCounter` | seed for `EnemyType` sequence |
| `$E2` | 1 | `EnemyColor` | color byte from chosen enemy record |
| `$E3` | 2 | `EnemyGfxPtr` | 16-bit pointer to enemy ship/blast record |
| `$E5` | 1 | `EnemyExpl` | explosion countdown for the enemy |
| `$E6` | 1 | `BombX` | bomb column |
| `$E7` | 1 | `BombY` | bomb row; `$FF` means hidden |
| `$E8` | 1 | `BombTimer` | countdown until the next bomb drop |
| `$E9` | 1 | `Temp` | scratch byte in `ReadInput` |
| `$EA` | 1 | `Random` | 8-bit LFSR state |

`EnemyX`/`EnemyY`/`EnemyDX` behave like a signed-position system:
`EnemyDX` holds `$FF` (-1) or `$01` (+1) from `EnemyDXTable`. The bomb
variables are reset whenever a new enemy spawns.

## Game state and sound: `$EB-$F4`

| Address | Size | Name | Evidence |
|---------|-----:|------|----------|
| `$EB` | 1 | `GameState` | `0` = playing, `1` = game-over/start gate |
| `$EC` | 1 | `ReleaseLock` | keeps fire held from restarting immediately |
| `$ED` | 1 | `Level` | indexes `LevelPtrLo/Hi` (always 0 here) |
| `$EE` | 1 | `BackgroundColor` | copied from the level header byte |
| `$EF` | 1 | `GameOverTimer` | 60-frame lockout at game over |
| `$F0` | 1 | `Input` | bit `$40` left, `$80` right, `$08` fire |
| `$F1` | 1 | `SoundTimer` | channel 0 sound duration |
| `$F2` | 1 | `SoundTimer1` | channel 1 sound duration |
| `$F3` | 1 | `EnemyExpl1` | selects enemy explosion vs enemy shot sound |
| `$F4` | 1 | `Sound1Freq` | rising frequency for enemy explosion |

## The stack budget

Variables end at `$F4`. The stack starts at `$FF` and grows down, using
`$FF, $FE, ...`. The deepest call chain in the game is:

```text
NextFrame
  UpdateGame
    GameOverInput
      Initialize
        SpawnEnemy
```

Each `JSR` pushes two bytes (the return address). Five nested calls need
ten bytes: `$FF` through `$F6`. The stack never touches `$F4` or `$F5`.
That is why the variable layout stops where it does, and why a patch
that adds a new nested call should be checked against this budget.

## Verify the map in Stella

Load `roms/SimpleInvaders.bin` with its `.sym` file and use `watch` on a
few variables to prove the layout:

```text
watch Lives
watch PlayerX
watch ShotY
watch BombY
watch Random
```

- `Lives` changes from `03` to `02` on a hit.
- `PlayerX` follows joystick movement.
- `ShotY` falls from `$41` to `$00` in steps of 3.
- `BombY` appears only after `BombTimer` reaches zero.
- `Random` changes every frame because `UpdateGame` calls
  `UpdateRandom` before `ReadInput`.

The `dump` command shows the same bytes directly at `$80-$FF`.

## Checkpoint

1. Why does RAM start at `$80`?
2. Which variable is the BCD low score byte, and which holds the
   hundreds digit?
3. What is stored at `$CD` and `$D5` and `$E3`?
4. Why is there no `PrevX` in the shipped ROM?
5. How many bytes can the stack safely use before touching variables?

## What you learned

| Technique | Example |
|-----------|---------|
| Role from writer | `Lives` decremented only in `HitPlayer` |
| Role from reader | `BombTimer` gates `BombY` creation |
| Array recognition | `HudPF0` 8 bytes, `BandLen` 6 bytes |
| Pointer pairs | `PfPtr`, `PlayerGfxPtr`, `EnemyGfxPtr` |
| Compile-time absence | no `PrevX`, no `CXP0FB` read |

## Exercises

1. Use Ghidra references to list every reader and writer of `Score`.
2. Find the instruction that initializes `Random` to `$D4`; why only when
   `Random` is zero?
3. Follow `Temp` from `ReadInput` to `Input`; describe the bit merge.
4. Write the variable layout as a memory dump diagram from `$80` to
   `$FF`, marking each group.
5. Use Stella to watch `GameState` and prove that it becomes `01` at game
   over and `00` after restart.

## Next

[Chapter 5 - The Code/Data Boundary](chapter-05-the-code-data-boundary.md)
