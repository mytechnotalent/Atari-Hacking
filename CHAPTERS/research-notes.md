# Research Notes - Verified Facts

> Every fact in this file was verified against `roms/SimpleInvaders.bin`
> with the Ghidra recovery script and the patch engine, or traced to the
> documents in [`sources.md`](sources.md). When writing or editing a
> chapter, look the fact up here first; if it is not here, verify it
> before using it.

---

## 1. The reference binary

- File: `roms/SimpleInvaders.bin`
- Size: 4,096 bytes
- SHA-256: `8e9f65276e591cc68570c9be9507d5fc94c0f302c03bdcaf842aa7331eb8f4ce`
- File offset mapping: `offset = address - $F000`.
- Reset vector `$FFFC/$FFFD` = `$F000`; IRQ vector `$FFFE/$FFFF` = `$F000`.
- Regions: code `$F000-$F6FB` (1,788 bytes including 91-byte zero pad
  `$F2A5-$F2FF`), data `$F6FC-$FB15` (1,050 bytes including 118-byte
  zero pad `$FA8A-$FAFF`), free `$FB16-$FFFB` (1,254 bytes of `$FF`),
  vectors `$FFFC-$FFFF`.

## 2. Recovery statistics

- `LXA #$00` at `$F002` (`AB 00`) is undocumented; Ghidra stock 6502
  does not decode it; script skips two bytes to `$F004`.
- Decoded instructions: 874 (plus the skipped LXA).
- Functions: 28.
- Labels in `SimpleInvaders.labels.txt`: 303 total = 54 reg, 61 var,
  28 code, 62 loc, 98 data.
- Ghidra labels created by script: 275 (non-code labels; function symbols
  cover the 28 code entries).
- Symbol file `roms/SimpleInvaders.sym`: 305 lines including comment and
  blank line (303 labels plus header/blank).

## 3. Frame facts (`NextFrame` at `$F0CF`)

- `LSR SWCHB; BCS NextFrame_Run; JMP Start` resets on console reset.
- VSYNC sequence at `$F0D7-$F0DE`: `LDA #$0E; STA WSYNC; STA VSYNC;
  LSR A; BNE $F0D9`.
- VBLANK 37 lines: `LDA #$02; STA VBLANK`, `LDA #$2B; STA WSYNC;
  STA TIM64T`, `JSR VerticalBlank` (`$F114`), wait `LDA INTIM; BNE`.
- Visible: `STA WSYNC`, `LDA #$00; STA VBLANK`, `JSR VisibleFrame`
  (`$F300`).
- Overscan 29 lines: `LDA #$02; STA VBLANK`, `LDA #$22; STA WSYNC;
  STA TIM64T`, `JSR UpdateGame` (`$F403`), wait INTIM, `STA WSYNC`,
  `JMP NextFrame` (`$F0CF`).
- Frame is 262 NTSC scanlines. `[Stella]`

## 4. Function map (entry, size)

| Address | Size | Name |
|---------|-----:|------|
| `$F000` | 30 | Start |
| `$F01E` | 111 | Initialize |
| `$F08D` | 66 | BuildPlayfield |
| `$F0CF` | 69 | NextFrame |
| `$F114` | 93 | VerticalBlank |
| `$F171` | 158 | SelectSprites |
| `$F20F` | 124 | PrepareHud |
| `$F28B` | 26 | SetObjectXPos |
| `$F300` | 229 | VisibleFrame |
| `$F3E5` | 30 | DrawHudLine |
| `$F403` | 124 | UpdateGame |
| `$F47F` | 16 | UpdateRandom |
| `$F48F` | 30 | ReadInput |
| `$F4AD` | 31 | GameOverInput |
| `$F4CC` | 8 | SpawnWave |
| `$F4D4` | 76 | SpawnEnemy |
| `$F520` | 29 | UpdatePlayer |
| `$F53D` | 27 | UpdateFire |
| `$F558` | 17 | PlayPlayerShotSound |
| `$F569` | 33 | UpdateShot |
| `$F58A` | 76 | CheckEnemyHit |
| `$F5D6` | 23 | PlayEnemyExplSound |
| `$F5ED` | 54 | UpdateBomb |
| `$F623` | 24 | HitPlayer |
| `$F63B` | 17 | PlayPlayerExplSound |
| `$F64C` | 105 | UpdateEnemies |
| `$F6B5` | 21 | PlayEnemyShotSound |
| `$F6CA` | 50 | UpdateSound |

## 5. RAM map (selected anchors)

- Score `$80`, ScoreHi `$81`, Lives `$82`, DigitColor `$86`.
- HUD arrays: HudPF0 `$87`, HudLPF1 `$8F`, HudRPF1 `$97`, HudColorRows
  `$9F` (8 bytes each).
- Kernel: Row `$A7`, BandIndex `$A8`, WriteBand `$A9`, NextPF0 `$AA`,
  RowsToBand `$AE`, BandLen `$AF`, BandPF0 `$B5`, BandPF1 `$BB`,
  BandPF2 `$C1`, BandCPF `$C7`, PfPtr `$CD`.
- Player: PlayerX `$D3`, PlayerColor `$D4`, PlayerGfxPtr `$D5`, JetExpl
  `$D7`, Respawn `$D8`, ShotX `$D9`, ShotY `$DA`.
- Enemy/bomb: EnemyX `$DB`, EnemyY `$DC`, EnemyDX `$DD`, EnemyCount
  `$DE`, EnemyMoveTimer `$DF`, EnemyType `$E0`, TypeCounter `$E1`,
  EnemyColor `$E2`, EnemyGfxPtr `$E3`, EnemyExpl `$E5`, BombX `$E6`,
  BombY `$E7`, BombTimer `$E8`, Temp `$E9`, Random `$EA`.
- Game/Sound: GameState `$EB`, ReleaseLock `$EC`, Level `$ED`,
  BackgroundColor `$EE`, GameOverTimer `$EF`, Input `$F0`, SoundTimer
  `$F1`, SoundTimer1 `$F2`, EnemyExpl1 `$F3`, Sound1Freq `$F4`.
- Stack `$F5-$FF` downward; deepest chain 5 JSRs = 10 bytes.
- `PrevX` absent because `PF_COLLISION` is 0; no `CXP0FB` read in
  `UpdatePlayer`.

## 6. Data map

- Digits `$F6FC` 60 bytes (10 x 6; first record `07 05 05 05 07 0E`).
- Times6 `$F738` 10 bytes (`00 06 0C 12 18 1E 24 2A 30 36`).
- Rev4 `$F742` 16 bytes.
- LivesBars `$F752` 8 bytes (4 pattern/color pairs; patterns `00 80 A0
  A8`; colors `0E`).
- BlankSprite `$F75A`, PlayerShip `$F763` (color `$1E` at `$F76B`),
  PlayerBlast1 `$F76C` (color `$0E` at `$F774`), PlayerBlast2 `$F775`
  (color `$46` at `$F77D`), all 9-byte records.
- EnemyDXTable `$F77E` = `FF 00 01 00`.
- EnemyShip0-83 `$F782` 756 bytes (84 x 9; record i color at
  `$F782 + 9*i + 8`; colors even `$02-$CE`; bound `$54` = 84 in
  `SpawnEnemy`).
- EnemyBlast1 `$FA76`, EnemyBlast2 `$FA7F`.
- LevelPtrLo/Hi `$FA88`/`$FA89` = `$00`/`$FB` -> `$FB00`.
- PlayfieldData `$FB00` 22 bytes: `00 49 00 00 00 00 02 00 18 24 32 02
  F0 FF FF C8 04 F0 FF FF 00 00`; four bands 73+2+2+4 = 81 rows.
- Free ROM `$FB16-$FFFB` = 1,254 bytes of `$FF`.

## 7. Key instruction facts

- `HitPlayer` `$F62F`: `C6 82` = `DEC Lives`; game over check at
  `$F419/$F41B`: `LDA Lives; BEQ UpdateGame_GameOver`.
- `UpdateBomb` `$F616`: `20 23 F6` = `JSR HitPlayer`.
- `Initialize` `$F03A`: `A9 03; 85 82` = `LDA #3; STA Lives`.
- `UpdateFire` `$F541`: `F0 14` = `BEQ UpdateFire_Done`; `$F547`:
  `D0 0E` = `BNE UpdateFire_Done`; launch sets `ShotX = PlayerX + 3`
  and `ShotY = $41` (65), calls `PlayPlayerShotSound`.
- `UpdateShot` `$F573`: `C9 03` = `CMP #3` (operand `$F574`); `$F578`:
  `E9 03` = `SBC #3` (operand `$F579`).
- `CheckEnemyHit` horizontal `CMP #$0A` at `$F59D` (operand `$F59E`);
  vertical `CMP #$08` at `$F5A6`; BCD add `ADC #$01` at `$F5B6`
  (operand `$F5B7`); score wrap check `CMP #$10` at `$F5C3`.
- `UpdateGame` calls `UpdateEnemies` via `20 4C F6` at `$F478`.
- `UpdateEnemies_DropBomb` `$F6AB`: `85 E7` = `STA BombY`; `$F6AD`:
  `20 B5 F6` = `JSR PlayEnemyShotSound`; `BombTimer` reload #$3C (60).
- `PlayerShip` color byte at `$F76B` = `$1E`; `$8E` is bright blue.
- Playfield band record = length, PF0, PF1, PF2, COLUPF; zero length
  terminates; max 6 bands; lengths must sum to 81.

## 8. Patch outputs (SHA-256)

- infinite-lives: `169421ff1e1de29a9525ff9588b33e36c846b90d20e8c6af5d6a47c39755f08d`
- invincible: `a7fbca97deac9af165025eb8cd1bfcb14f221ff063c452b72e073135adea88b7`
- one-life: `d699f6afd7723bcb06d0425ecf9a3e2fde12cdb30b47a40317467bfb8961e3b6`
- auto-fire: `d16797f16d03a6979de29ca7cc48e418b2e273f6bd0b972008a9105832830501`
- laser-shield: `cb706d1a9009ae2b407176b8ff4e7d6b2d9694005d3df1615692dd83dff1f65c`
- hyper-shot: `e137ea669ce377cdd194cd304ceea34fb1647af9985e734dd4521856ba688e74`
- sniper-shot: `7229d4eb800dc4581f9b62b0f0adad445981e7978f8a03b60d8736068f6c4a4e`
- score-x10: `8edfa616f46815224429f5abab239e1422f42b152494e19ac2f544b364bb806b`
- frozen-enemies: `19b34f7f44efdd2dd97e44918e319889f55484c7fe3a0b8e9f45a69b3c3370ed`
- no-bombs: `c110ba1fd0b4ac8a2aad739a43919b1aaff73584c332881112a2378cecbe75d9`
- blue-ship: `50f8d6cef1712fa6d7f9b1403b7a178220ec7674a54d310216e58e196a3f8be5`
- neon-arena: `5df0ae204282689564c3b10b5e824e735ce7dc686d8d11365eb9c6e52d38974f`
- deluxe: `8510ee088a66d3059d809ae5c2994080ad5232b65035aa6279fd308f16f6db1d`

## 9. Source notes

- Hardware and CPU facts: `[Stella]`, `[TIA]`, `[TIA Notes]`,
  `[6502 Card]`, `[Leventhal]`, `[FSM 1983]`, `[Determinism]`.
- Stella 7.0 commands: `break`, `watch`, `step`, `frame`, `dump`,
  `reset`, `run`, `list`; `-debug`, `-break`, `-help`.
- Ghidra 12.1.4 `6502:LE:16:default` has no undocumented opcodes.
- Companion source: `Atari-Development/CHAPTERS/final-game/SimpleInvaders.asm`
  was used only to cross-check names and roles; all addresses in this
  book come from the shipped `SimpleInvaders.bin` and its fresh build.
