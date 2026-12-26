# 麻雀體 · House rules

[廣東話](../house-rules.md)

Combine settings before any hand or game. For a 3番 minimum, 8番 cap and East round, start with `min3 cap8 roundE` or `三番起糊八番封頂東圈`.

| Cantonese | English | Effect |
| --- | --- | --- |
| 一番起糊 · 二番起糊 · 三番起糊 | `min1` · `min2` · `min3` | Require at least that many 番 to win. Default 0. |
| 三番封頂 through 十三番封頂 | `cap3` through `cap13` | Limit the total and payment, including fixed hands. Default 13. |
| 東圈 · 南圈 · 西圈 · 北圈 | `roundE` · `roundS` · `roundW` · `roundN` | Add 1番 for a set of the prevailing wind. No round by default. |
| 東位 · 南位 · 西位 · 北位 | `seatE` · `seatS` · `seatW` · `seatN` | Assign a seat to a standalone hand or one-player record. At the table you always play East. |

Separate English settings with spaces. Chinese settings can touch. If a setting repeats, the last value applies. Editing a prefix replays the hand.

Change just the minimum. Your hand is worth 2番 on West’s discard.

<!-- maa4zoek3:wide -->
| Minimum | Full input | Result |
| --- | --- | --- |
| 2番 | `min2 play[176667] d xR` | West discards 三萬. You can win with wwin. |
| 3番 | `min3 play[176667] d xR` | The same win falls short. Play continues to North’s discard, which you can chow. |

## <a id="minimum-faan"></a>What if a hand falls short?

The font hides wins below the minimum. You can still chow, pung or kong. If a draw shows 番不足, discard and continue. An attempted win or settlement shows 錯. Append `u` to undo.

[See how winds affect scoring](scoring.md#set-the-winds-and-limits)
