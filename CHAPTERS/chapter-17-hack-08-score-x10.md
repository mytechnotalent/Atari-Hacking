# Chapter 17 - Hack 08: Score x10

> **Before you start:** [Chapter 16 - Hack 07: Sniper Shot](chapter-16-hack-07-sniper-shot.md)
>
> **Goal:** change the one BCD add that scores a kill so each hit awards
> ten points instead of one.

## What you'll build

A ROM that awards 10 points per enemy kill in the same BCD score system,
so the HUD reads 010, 020, ... 090, 100, and wraps at 999 to 000 as
before.

Example: [`examples/ch17/`](examples/ch17/).
Built ROM: `hacks/SimpleInvaders-score-x10.bin`.

## The finding

The score update in `CheckEnemyHit` at `$F5B2` switches to decimal mode,
adds one to the low BCD byte, propagates carry to the high byte, and
switches back:

```text
F5B2  f8          SED
F5B3  18          CLC
F5B4  a5 80       LDA Score
F5B6  69 01       ADC #0x1
F5B8  85 80       STA Score
F5BA  a5 81       LDA ScoreHi
F5BC  69 00       ADC #0x0
F5BE  85 81       STA ScoreHi
F5C0  d8          CLD
F5C1  a5 81       LDA ScoreHi
F5C3  c9 10       CMP #0x10
F5C5  90 06       BCC CheckEnemyHit_ScoreDone
F5C7  a9 00       LDA #0x0
F5C9  85 81       STA ScoreHi
F5CB  85 80       STA Score
```

`Score` is a BCD byte: its high nibble is the tens digit and its low
nibble is the ones digit. `ScoreHi`'s low nibble is the hundreds digit.
`PrepareHud` extracts those fields with `LSR` four times for tens,
`AND #$0F` for ones and hundreds, and looks up each digit in `Digits`.
`[6502 Card]`

The add immediate is at `$F5B6`:

```text
Address:  $F5B6
Bytes:    69 01
Meaning:  ADC #1
Offset:   $05B6
Operand:  $F5B7  (file offset $05B7)
```

In decimal mode, the immediate is a BCD value. Changing `$01` to `$10`
changes "add one" to "add ten": `$10` is the BCD encoding of decimal 10
(one ten and zero ones).

## The edit

| Field | Value |
|-------|-------|
| Address | `$F5B7` |
| File offset | `$05B7` |
| Old byte | `01` |
| New byte | `10` |

## Apply it

```sh
cd CHAPTERS/examples/ch17
make
```

or:

```sh
python3 tools/patch_rom.py apply score-x10 \
    roms/SimpleInvaders.bin /tmp/SimpleInvaders-score.bin
```

Expected change:

```text
offset 05B7: 01 -> 10
```

Check the instruction:

```sh
xxd -s 0x5b6 -l 4 hacks/SimpleInvaders-score-x10.bin
```

```text
000005b6: 6910 8580
```

`69 10` is `ADC #$10`; `85 80` is the unchanged `STA Score`.

## Test it in Stella

```sh
stella hacks/SimpleInvaders-score-x10.bin
```

Break on the hit and watch the score bytes:

```text
break CheckEnemyHit
watch Score
watch ScoreHi
run
```

Kill one enemy and follow the debugger through the `SED` block:

1. Before the add: `Score = $00`, `ScoreHi = $00`.
2. After `ADC #$10`: `Score = $10` (BCD 10), carry clear, `ScoreHi`
   stays `$00`.
3. The HUD's next `PrepareHud` extracts tens `1`, ones `0`, hundreds `0`
   and draws `010`.

Kill more enemies and record the score transitions:

| Kills | `Score` | `ScoreHi` | HUD |
|------:|---------|-----------|-----|
| 1 | `$10` | `$00` | 010 |
| 5 | `$50` | `$00` | 050 |
| 9 | `$90` | `$00` | 090 |
| 10 | `$00` | `$01` | 100 |
| 99 | `$90` | `$09` | 990 |
| 100 | `$00` | `$00` | 000 |

The wrap at 999 -> 000 is unchanged: when `ScoreHi` becomes `$10`, the
`CMP #$10` reset clears both bytes. With ten points per kill, the score
wraps after 100 kills.

If you want a faster demonstration, use `Sniper Shot` plus `Frozen
Enemies` together with this patch; every frozen enemy in the vertical
window is an easy ten points.

## Why it is safe

Only the immediate byte changes; `SED`, `CLC`, `ADC`, `STA`, the carry
propagation, `CLD`, and the wrap check are all intact. BCD arithmetic
handles the tens digit correctly, including the carry into `ScoreHi` when
`$90 + $10` produces `$00` with carry. No instruction length changes, no
register is changed unexpectedly, and the HUD already knows how to render
any valid BCD score from 000 to 999. The side effect is purely in the
game's rules.

## Checkpoint

1. Which two variables hold the BCD score, and which digits live in each?
2. Why is `ADC #$10` ten points when decimal mode is set?
3. What happens to `Score` and `ScoreHi` on the tenth kill?
4. What condition wraps the score from 999 to 000?
5. Why does the HUD display `010` after one kill?

## What you learned

| Concept | Evidence |
|---------|----------|
| BCD encoding | `SED`/`CLD` around `ADC` in `CheckEnemyHit` |
| Decimal immediate | `01` -> `10` changes points from 1 to 10 |
| Carry propagation | `ADC #0` into `ScoreHi` handles the 99 -> 00 rollover |
| Display proof | `PrepareHud` uses nibbles and `Digits` |

## Exercises

1. Build a Score x5 patch (`01 -> 05`) and verify the HUD sequence
   `005, 010, 015`.
2. Write a small table of `Score`/`ScoreHi` after 20 kills for the x10
   patch.
3. What would `ADC #$99` do on the first kill? Try it in a scratch copy
   and explain the HUD result.
4. Find the rollover check and change it to wrap at 500 instead of 1000;
   what immediate would you compare `ScoreHi` against?
5. Combine Score x10 with Frozen Enemies and take the score to 100 in
   Stella; record the bytes at each milestone.

## Next

[Chapter 18 - Hack 09: Frozen Enemies](chapter-18-hack-09-frozen-enemies.md)
