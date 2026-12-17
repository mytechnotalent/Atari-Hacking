# Chapter 3 - Naming the Routines

> **Before you start:** [Chapter 2 - The Frame](chapter-02-the-frame.md)
>
> **Goal:** recover all 28 functions, give each a defensible name, and
> apply the labels inside Ghidra.

## What you'll learn

- how to turn `JSR` targets into a complete function map;
- the evidence that names each routine without reading the source;
- how the recovered label map is applied by `Atari2600Recover.java`.

## From `JSR` targets to functions

Every `JSR` has a three-byte encoding: `20 lo hi`. The target is a
function entry point. In a 4K 2600 game there are no indirect calls, no
overlays, and no dynamic linking, so one pass over the code finds every
routine:

1. Start at the reset vector `$F000`.
2. Follow `JSR` targets, `JMP` targets, branch targets, and fall-through.
3. Record every `JSR` target as a function candidate.
4. Find the end of each candidate at its `RTS` (or before the next
   function's entry / an unconditional `JMP`).
5. Name each function from what it reads, writes, and calls.

The headless script does steps 1-4 mechanically. You do step 5.
`ghidra/analysis/ghidra-functions.txt` lists the result: 28 functions.

## The 28 functions

The addresses below are the recovered entries. Sizes are the Ghidra
function bodies, including local tail blocks; `Start` includes the
two-byte `LXA` gap.

| Address | Size | Name | Role |
|---------|-----:|------|------|
| `$F000` | 30 | `Start` | Reset entry: clear machine, initialize, set start gate, enter frame loop |
| `$F01E` | 111 | `Initialize` | Reset score, lives, positions, sounds, build playfield, HUD, first enemy |
| `$F08D` | 66 | `BuildPlayfield` | Read level pointer, copy band records into per-band arrays |
| `$F0CF` | 69 | `NextFrame` | The 262-line frame loop |
| `$F114` | 93 | `VerticalBlank` | Clear sprites, select graphics, build HUD, position objects |
| `$F171` | 158 | `SelectSprites` | Choose ship/enemy/blast graphics and colors from state |
| `$F20F` | 124 | `PrepareHud` | Convert score and lives to HUD bit patterns and colors |
| `$F28B` | 26 | `SetObjectXPos` | Divide an X coordinate by 15 into `RESP` + `HMP` |
| `$F300` | 229 | `VisibleFrame` | Draw HUD rows and the playfield/sprite kernel |
| `$F3E5` | 30 | `DrawHudLine` | Draw one HUD scanline |
| `$F403` | 124 | `UpdateGame` | Per-frame game logic: explosions, spawn, input, movement, sound |
| `$F47F` | 16 | `UpdateRandom` | 8-bit LFSR step |
| `$F48F` | 30 | `ReadInput` | Merge joystick and fire inputs into one byte |
| `$F4AD` | 31 | `GameOverInput` | Wait for fire-to-restart gate |
| `$F4CC` | 8 | `SpawnWave` | Reload enemy count and spawn first enemy of wave |
| `$F4D4` | 76 | `SpawnEnemy` | Pick random X, Y, type, direction; reset bomb state |
| `$F520` | 29 | `UpdatePlayer` | Move player left/right within bounds |
| `$F53D` | 27 | `UpdateFire` | Launch a shot if fire pressed and slot free |
| `$F558` | 17 | `PlayPlayerShotSound` | Set channel 0 registers for the shot |
| `$F569` | 33 | `UpdateShot` | Move the shot up, hide it at top, test for hit |
| `$F58A` | 76 | `CheckEnemyHit` | Distance test, explosion, BCD score, next-enemy count |
| `$F5D6` | 23 | `PlayEnemyExplSound` | Set channel 1 registers for enemy explosion |
| `$F5ED` | 54 | `UpdateBomb` | Move bomb down; test player row; hide at ground |
| `$F623` | 24 | `HitPlayer` | Start player explosion, decrement lives, clear shots/bomb |
| `$F63B` | 17 | `PlayPlayerExplSound` | Set channel 0 registers for player explosion |
| `$F64C` | 105 | `UpdateEnemies` | Weave enemy, descend, ground explosion, drop bombs |
| `$F6B5` | 21 | `PlayEnemyShotSound` | Set channel 1 registers for bomb drop |
| `$F6CA` | 50 | `UpdateSound` | Count sound timers, clear/steepen audio registers |

## How each name was earned

Names are not guesses. Here is the evidence chain for each group.

### Frame and setup

`Start`, `NextFrame`, `VerticalBlank`, `VisibleFrame`, `UpdateGame` come
from Chapter 2's frame loop and hardware writes. `Initialize` is the
callee directly beneath `Start`; it clears every state variable, loads
`START_LIVES = 3`, sets positions, calls `BuildPlayfield`, `PrepareHud`,
`SelectSprites`, and `SpawnEnemy`, and returns. The constants it writes
are its signature.

### Screen preparation

`VerticalBlank` calls three helpers in order:

- `SelectSprites` (`$F171`) reads `JetExpl` and `EnemyExpl` to choose
  `PlayerGfxPtr` / `EnemyGfxPtr`, then reads a color byte at offset 8 of
  the chosen nine-byte record. Names follow the pointer destinations:
  `PlayerShip`, `PlayerBlast1/2`, `EnemyBlast1/2`, `BlankSprite`.
- `PrepareHud` (`$F20F`) clears four 8-byte HUD arrays and fills digits
  from `Score`/`ScoreHi` through `Times6`, `Digits`, `Rev4`, and
  `LivesBars`. The index arithmetic is the proof.
- `SetObjectXPos` (`$F28B`) is a `sec`/`sbc #15`/`bcs` divide loop that
  ends with `STA RESP0,Y` and `STA HMP0,Y`; the `Y` register selects the
  object (`0` player, `1` enemy, `2` shot, `3` bomb).

`VisibleFrame` and `DrawHudLine` are named from their `WSYNC` rhythm and
their writes to `COLUPF`/`PF0`/`PF1`/`PF2`; `VisibleFrame` runs a row
loop from 0 to `$51` (81) and draws `GRP0`/`GRP1` windows around
`PlayerGfxPtr` and `EnemyGfxPtr`.

### Player and shot

- `ReadInput` (`$F48F`) reads `SWCHA` and `INPT4`/`INPT5`, producing one
  byte with `$40` left, `$80` right, and `$08` fire.
- `UpdatePlayer` (`$F520`) tests those bits and increments/decrements
  `PlayerX` between `$01` and `$98` (152).
- `UpdateFire` (`$F53D`) tests fire, checks `ShotY == $FF`, sets
  `ShotX = PlayerX + 3`, `ShotY = $41` (65), and calls
  `PlayPlayerShotSound`.
- `UpdateShot` (`$F569`) subtracts 3 from `ShotY`, hides it at the top,
  and calls `CheckEnemyHit`.
- `CheckEnemyHit` (`$F58A`) compares `ShotX`/`ShotY` with `EnemyX`/
  `EnemyY`, sets `EnemyExpl = $18` (24), adds to the BCD score, and
  decrements `EnemyCount`.

`PlayPlayerShotSound` and `PlayPlayerExplSound` are channel-0 sound
setters: `AUDC0`/`AUDF0`/`AUDV0` plus `SoundTimer`. The enemy sound
helpers do the same on channel 1.

### Enemy, bomb, and game state

- `UpdateGame` (`$F403`) is a dispatcher: `UpdateRandom`, `ReadInput`,
  then `GameState` selects `GameOverInput` or the playing phase.
- `UpdateRandom` (`$F47F`) is the textbook 8-bit LFSR: three `ASL`/`EOR`
  pairs and a final `ASL`/`ROL Random`.
- `SpawnEnemy` (`$F4D4`) masks `Random` for `EnemyX` (`#$70` plus 16)
  and `EnemyY` (`#$07` plus 8), builds `EnemyType` modulo 84 (`$54`),
  computes `EnemyDX` from `EnemyDXTable`, and resets the bomb.
- `UpdateEnemies` (`$F64C`) increments `EnemyMoveTimer`, moves
  `EnemyX` every fourth frame, increments `EnemyY`, checks the ground,
  counts `BombTimer` down, and sets `BombY`.
- `UpdateBomb` (`$F5ED`) moves `BombY` down, compares rows with the
  player window (`$42`..`$49`), tests `BombX`/`PlayerX` within 10, and
  calls `HitPlayer`.
- `HitPlayer` (`$F623`) guards on `JetExpl`/`Respawn`, sets
  `JetExpl = $18`, decrements `Lives`, hides `ShotY`/`BombY`, and calls
  `PlayPlayerExplSound`.
- `SpawnWave` (`$F4CC`) sets `EnemyCount = 3` and calls `SpawnEnemy`.
- `GameOverInput` (`$F4AD`) counts down `GameOverTimer`, tests fire, and
  calls `Initialize` when the restart gate opens.
- `UpdateSound` (`$F6CA`) counts `SoundTimer`/`SoundTimer1` down and
  updates `AUDV0`/`AUDF1`/`AUDV1`.

## Applying the labels in Ghidra

The label map is a plain text file:

```text
F62F code ...
0082 var  Lives
F623 code HitPlayer
F6FC data Digits
```

The kinds are:

| Kind | Meaning |
|------|---------|
| `reg` | TIA/RIOT hardware register or port name |
| `var` | zero-page RAM variable |
| `code` | function entry point (top-level label) |
| `loc` | local branch target inside a function |
| `data` | table, sprite, vector, or other data label |

`Atari2600Recover.java` reads the file and applies every `code` entry as a
Ghidra function, every other entry as a label. It creates the functions
after recursive disassembly, sets `Start`'s body across the `LXA` gap, and
then exports the listing, function table, and symbol table.

To do the same by hand in the GUI:

1. Press `G` (**Go To**) and enter an address.
2. Press `L` and type the name.
3. At a routine entry press `F` to create the function first; then the
   name belongs to the function, not to a plain label.
4. Add a plate comment (`;`) with the evidence summary.

Cross-references are your index. In the listing, put the cursor on a
label and use **References > Show References to**. For example, the
references to `Lives` show exactly one writer (`HitPlayer`) and two
readers (`Initialize`, `UpdateGame`), which is all the proof the life
mechanic needs.

## One label can be an alias

At `$0D` the TIA has two names: `PF0` on a store and `INPT5` on a read.
The label file keeps `PF0` as the primary symbol and the export script
prints `INPT5` on the `BIT` instruction in `ReadInput`. Remember that
Ghidra labels an address, not an access direction; the opcode tells you
which hardware register is in play.

## Test the names in Stella

Because `roms/SimpleInvaders.sym` is generated from the same map, the
debugger speaks the recovered names:

```text
break UpdateFire
break CheckEnemyHit
watch Lives
```

Run the game, fire a shot, and watch the debugger stop at `$F53D` and
then at `$F58A` if the shot reaches an enemy. Every name on those stops
can be traced back to a line in `SimpleInvaders.labels.txt` and a line of
evidence in the listing.

## Checkpoint

1. How many functions did the recovery find?
2. What identifies `SetObjectXPos` as a positioning routine?
3. What identifies `UpdateRandom` as an LFSR?
4. Where is `ReadInput`'s merged input byte stored?
5. Which two routines write the game's sound registers, and on which
   channels?

## What you learned

| Technique | Routine used as example |
|-----------|-------------------------|
| Hardware access signature | `SetObjectXPos`, `DrawHudLine` |
| Constant pattern signature | `UpdateRandom`, `CheckEnemyHit` |
| Call/callee structure | `VerticalBlank`, `Initialize` |
| Data destination | `SelectSprites`, `PrepareHud` |

## Exercises

1. Open `ghidra/analysis/ghidra-functions.txt` and pick three functions
   to rename yourself in a GUI project; compare against the book's names.
2. Find all callers of `UpdateRandom`; explain why `SpawnEnemy` calls it
   after using the previous random value.
3. Find every `JSR` inside `UpdateGame` in call order.
4. Add a one-line plate comment to each of the 12 routines called by
   `UpdateGame`.
5. Use `break` on `PlayPlayerShotSound` and `PlayEnemyExplSound` to prove
   which channel each one drives.

## Next

[Chapter 4 - The RAM Map](chapter-04-the-ram-map.md)
