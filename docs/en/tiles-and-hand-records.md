# 麻雀體 · Tile inputs

[廣東話](../tiles-and-hand-records.md)

Choose **Regular** and type `10k2p3s` to get 一萬、二筒、三索. A tile name and its codes are interchangeable.

### Numbered tiles

| 萬 · Characters | 筒 · Dots | 索 · Bamboo |
| --- | --- | --- |
| **一萬** `1m` `1w` `1c`<br>`10k` `10000` `10,000` | **一筒** `1p` `1d` `1t` | **一索** `1s` `1b` |
| **二萬** `2m` `2w` `2c`<br>`20k` `20000` `20,000` | **二筒** `2p` `2d` `2t` | **二索** `2s` `2b` |
| **三萬** `3m` `3w` `3c`<br>`30k` `30000` `30,000` | **三筒** `3p` `3d` `3t` | **三索** `3s` `3b` |
| **四萬** `4m` `4w` `4c`<br>`40k` `40000` `40,000` | **四筒** `4p` `4d` `4t` | **四索** `4s` `4b` |
| **五萬** `5m` `5w` `5c`<br>`50k` `50000` `50,000` | **五筒** `5p` `5d` `5t` | **五索** `5s` `5b` |
| **六萬** `6m` `6w` `6c`<br>`60k` `60000` `60,000` | **六筒** `6p` `6d` `6t` | **六索** `6s` `6b` |
| **七萬** `7m` `7w` `7c`<br>`70k` `70000` `70,000` | **七筒** `7p` `7d` `7t` | **七索** `7s` `7b` |
| **八萬** `8m` `8w` `8c`<br>`80k` `80000` `80,000` | **八筒** `8p` `8d` `8t` | **八索** `8s` `8b` |
| **九萬** `9m` `9w` `9c`<br>`90k` `90000` `90,000` | **九筒** `9p` `9d` `9t` | **九索** `9s` `9b` |

- **Amounts.** `10 k` and `10K` give 一萬. `3k` stays text, so use `30k` for 三萬.
- **Chinese.** Accepts Arabic or Chinese digits, 餅 for 筒 and 條 for 索 (`二筒`, `2筒`, `二餅`, `2餅`).
- **English and Cantonese.** Digit with or without a space, or a number word plus space (`2tung`, `2 dots`, `two dots`). Keep single-letter codes joined (`2p`).

| Suit | Longer spellings after a rank from 1 to 9 |
| --- | --- |
| 萬 | `character` `characters` `char` `chars` `crack` `cracks` `wan` `maan` `man` |
| 筒 | `dot` `dots` `circle` `circles` `tong` `tung` `pin` |
| 索 | `bamboo` `bamboos` `bam` `bams` `sok` `sou` |

### Winds and dragons

| Tile | Code | English | Chinese |
| --- | --- | --- | --- |
| **東** | `E` | `east` `east wind` | `東` |
| **南** | `S` | `south` `south wind` | `南` |
| **西** | `W` | `west` `west wind` | `西` |
| **北** | `N` | `north` `north wind` | `北` |
| **中** | `R` | `red` `red dragon` | `中` `紅中` |
| **發** | `G` | `green` `green dragon` | `發` `發財` |
| **白** | `Wh` | `white` `white dragon` | `白` `白板` |

Separate English honours with spaces (`E S W N R G Wh`). Standalone `S` is 南, lowercase `s` alone stays text, and `3s` is 三索. Chinese names can touch (`東南西北中發白`).

## <a id="sort-a-hand"></a>Sort a hand

<!-- maa4zoek3:tiles -->
| Order | Input | Result |
| --- | --- | --- |
| As typed | `R 3s 2p 1m` | The tiles follow the text from left to right. |
| Sorted | `R 3s 2p 1m sort` | Characters, dots, bamboo, then honours. Copying the text preserves your original order. |

`排牌`, `organize` and `organise` also work. The shortcut `o` is for games only.

## <a id="hand-warnings"></a>Hand warnings

<!-- maa4zoek3:tiles -->
| Check | Input | Result |
| --- | --- | --- |
| Extra tiles | `R red R R green R R` | R and red both count as 中. The fifth and sixth copies turn pink and show 錯. |

| Stamp | Meaning |
| --- | --- |
| 多過四隻 | A 14-tile hand contains more than four copies of one tile. |
| 大相公 | More than 14 hand slots. Each declared kong occupies three slots and uses four copies. |
| 小相公 | You asked to score a hand with fewer than 14 slots. |
| 未糊 | The tiles are legal, but the hand does not win. |

The font checks 14 tiles automatically. To check sooner, append `score` or `計番`. For illustrations, enable the `ss09` stylistic set to hide stamps and scores.

[How to score a hand](scoring.md) · [Play against three opponents](playing.md)
