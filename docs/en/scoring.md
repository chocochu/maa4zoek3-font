# 麻雀體 · Hands and scoring

[廣東話](../scoring.md)

In **Regular**, the 14th tile triggers scoring. These hands finish on the same green dragon. Only the way it arrives changes.

<!-- maa4zoek3:score -->
| Last move | Full input | Score |
| --- | --- | --- |
| Add G | `1m 2m 3m 3p 4p 5p 1s 2s 3s R R R G G` | The concealed hand and red dragon triplet earn 1番 each. |
| Draw G | `1m 2m 3m 3p 4p 5p 1s 2s 3s R R R G draw green` | Drawing the winning tile adds 1番 for 自摸, bringing the total to 3番. |
| Claim G | `1m 2m 3m 3p 4p 5p 1s 2s 3s R R R G claim green` | Winning on a discard keeps 門前清 and 紅中 for 2番. |

## Set the winds and limits

A triplet of 東 can earn both wind bonuses. Compare the [rule prefixes](house-rules.md) on the same hand.

<!-- maa4zoek3:score -->
| Winds | Full input | Score |
| --- | --- | --- |
| No winds | `1m 2m 3m 3p 4p 5p 1s 2s 3s E E E G G` | Only 門前清 scores, for 1番. |
| East seat | `min3 seatE 1m 2m 3m 3p 4p 5p 1s 2s 3s E E E G G` | The seat wind brings the total to 2番. 番不足 means it falls short of 3番. |
| East seat and round | `min3 seatE roundE 1m 2m 3m 3p 4p 5p 1s 2s 3s E E E G G` | The round wind adds 1番. The hand now meets the minimum. |

## Replay a hand

Keep the record on one line. Start with 14 tiles and discard first, or start with 13 and draw or claim. In a record, name each tile you draw. During a game, `d` draws it for you.

<!-- maa4zoek3:score -->
| Replay | Full input | Result |
| --- | --- | --- |
| Draw and discard | `10k 2m 3m 4p 5p 6p 2s 3s 9s R R R G G discard 9s draw north discard north draw 4s` | Discard 九索, draw and discard 北, then complete the bamboo run with 四索. |
| Chow, pung and kong | `1m 2m 4m 5m 6m 7m R R E E E 5p 9s chow 3m 1m 2m discard 9s pung red discard 5p kong east draw 7m` | The kong replacement wins. Mixed one suit (3), red dragons (1) and 槓上自摸 (2) give 6番. |

### Calling tiles

Put the **incoming tile first**. For a chow, the two tiles from your hand can go in either order.

| Command | English | What happens |
| --- | --- | --- |
| `上三萬一萬二萬` | `chow 3m 1m 2m` | Claim 三萬 from the left for a run in one suit, then discard. |
| `碰中` | `pung red` | Add a discard to two matching tiles, then discard. |
| `槓東` | `kong east` | Claim a fourth copy, then draw a replacement. |
| `暗槓東` | `concealed kong east` | Declare four loose copies on your turn, then draw a replacement. |
| `加槓東` | `add kong east` | Add a loose 東 to your exposed 東 triplet, then draw a replacement. |
| `食七萬` | `claim 7m` | Finish on another player’s discard. Use `摸七萬` or `draw 7m` for self-draw. |

## Counting 番

Values follow the [HKMA rules (pp. 30–35)](https://static1.squarespace.com/static/69fb2e71e03eda79b41ed536/t/6a735a3d189a197d3a88a1ff/1785944637696/HKMA_Rules_Bilingual_2026_MegaMahj.pdf#page=30), except maa4zoek3 defaults to **0番 minimum and 13番 cap** instead of 3–10 (use `三番起糊十番封頂` or `min3 cap10` to match HKMA). Every matching pattern stays visible.

<!-- maa4zoek3:score -->
| Pattern | Full input | How to spot it |
| --- | --- | --- |
| 平糊 | `1m 2m 3m 3p 4p 5p 1s 2s 3s 7s 8s 9s G G` | Four runs and a pair of green dragons. 門前清 brings the total to 2番. |
| 清一色 | `1m 2m 3m 2m 3m 4m 5m 6m 7m 7m 8m 9m 9m 9m` | All characters. 清一色, 平糊 and 門前清 add up to 9番. |
| 大四喜 | `E E E S S S W W W N N N R R` | All four wind triplets. The fixed 13番 takes precedence over the other patterns. |
| 十三幺 | `1m 9m 1p 9p 1s 9s E S W N R G Wh Wh` | Every one, nine and honour, with a second white dragon to make the pair. |
| 九蓮寶燈 | `1m 1m 1m 2m 3m 4m 5m 5m 6m 7m 8m 9m 9m 9m` | Start with 1112345678999 in one suit. Here the extra tile is 五萬. |

| 番 | Pattern | What counts |
| --- | --- | --- |
| 1 | 平糊 | Four runs, including open runs, with any pair. |
| 1 | 門風 | A triplet or kong of your seat wind. A pair earns nothing. |
| 1 | 圈風 | A triplet or kong of the chosen round wind. |
| 1 | 門前清 | No 上, 碰 or 槓, including 暗槓. |
| 1 | 自摸 | Draw the winning tile. 槓上自摸 adds one more for an immediate kong replacement. |
| 1 each | 紅中, 發財, 白板 | Each dragon triplet or kong. |
| 3 | 對對糊 | Four triplets or kongs and a pair. |
| 3 | 混一色 | One numbered suit plus honours. |
| 3 | 混幺九 | Only numbered terminals and honours. Also count 對對糊. |
| 3 / 5 | 小三元 / 大三元 | Two dragon sets and a dragon pair, or all three sets. With the individual dragons these give 5 / 8. |
| 7 | 清一色 | One numbered suit without honours. |
| 8 | 坎坎糊 | Four concealed triplets, no kongs. A discard may complete the pair. |
| Fixed 10 | 字一色 | All honours. |
| Fixed 13 | 大四喜, 清幺九, 十八羅漢 | Four wind sets, only numbered terminals, or four kongs. |
| Fixed 13 | 十三幺 | All thirteen distinct terminals and honours plus a duplicate. |
| Fixed 13 | 九蓮寶燈 | Concealed 1112345678999 plus one more in the same suit. On a discard the original hand must have all nine waits. |

Add matching patterns unless a fixed hand applies. The highest fixed value replaces the sum (for example, 大四喜 beats 字一色), and the cap applies last. 小四喜 (three wind sets plus a wind pair) gets a seal with no extra 番.

## Which information counts

- **Played games.** Each seat scores its own wind once, exposed or concealed, plus any round prefix. In `開枱[516680]摸打南摸打六萬埋單`, South wins on North’s discard with a pung of 南 for 1番 門風.
- **Standalone hands and replays.** Without a seat prefix, wind sets earn no 門風 (so the 槓東 example stays 6番). Records check for a fifth copy across the deal, draws and claims even after discards, without double-counting held tiles named in 上, 暗槓 or 加槓.
- **Defaults.** 136 tiles, no flowers, 0番 minimum and 13番 cap. No flower, last-tile or opening-hand bonuses, and no robbing a kong or liability payments. See the [playing guide](playing.md#rules-and-limits) for payouts.
