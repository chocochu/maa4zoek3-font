# 麻雀體 · Hands and scoring

[廣東話](../scoring.md)

Exactly 14 tiles in any order trigger the font’s hand check. A winning hand gets a 糊 seal, its matching patterns and a gold total. The hand `一萬二萬三萬三筒四筒五筒一索二索三索中中中發發` scores **2番** for 門前清 and 紅中. Incomplete and non-winning hands show no score.

With no moves specified, all sets count as concealed and there is no self-draw bonus. Use `摸發` (`draw green`) for **3番**, or `食發` (`claim green`) to specify a discard. These commands also tell the font which tile completed a triplet or a nine-way wait.

## Set the winds and limits

Try the same tiles with different [rule prefixes](commands.md#house-rules). Each matching wind triplet or kong earns 1番. When the seat and round are both East, a single set of 東 earns both bonuses.

```text
一萬二萬三萬三筒四筒五筒一索二索三索東東東發發
三番起糊東位一萬二萬三萬三筒四筒五筒一索二索三索東東東發發
三番起糊東位東圈一萬二萬三萬三筒四筒五筒一索二索三索東東東發發
```

The first line gets 1番 for 門前清. The second adds 門風 but falls short of three, so the font shows 番不足 and withholds the win and total. The third adds 圈風 and wins with 3番. Its English equivalent is `min3 seatE roundE 1m 2m 3m 3p 4p 5p 1s 2s 3s E E E G G`.

## Replay a hand

Open [牌譜重溫](../../examples/record.html) or set a single line of text in maa4zoek3. Start with 14 tiles, then alternate 打 (discard) and 摸 (draw). With 13 tiles, draw or claim first. These records produce the same hand.

```
一萬二萬三萬四筒五筒六筒二索三索九索中中中發發打九索摸北打北摸四索
10k 2m 3m 4p 5p 6p 2s 3s 9s R R R G G discard 9s draw north discard north draw 4s
```

Move the slider to replay a prefix. Tap a discard or winning draw to play a variation. **Draw blind** samples the unseen copies from a 136-tile set. **Back to record** restores the original text and position. Copy a variation before switching examples.

### Calling tiles

These two records each finish with 混一色 and 槓上自摸. Each command uses the **incoming tile first**. For 上, either order of the two tiles already in the hand works.

```
一萬二萬四萬五萬六萬七萬中中東東東五筒九索 上三萬一萬二萬打九索 碰中打五筒 槓東摸七萬
1m 2m 4m 5m 6m 7m R R E E E 5p 9s chow 3m 1m 2m discard 9s pung red discard 5p kong east draw 7m
```

| Command | English | What happens |
| --- | --- | --- |
| 上三萬一萬二萬 | `chow 3m 1m 2m` | Claim 三萬 from the left for a run in one suit, then discard. |
| 碰中 | `pung red` | Add a discard to two matching tiles, then discard. |
| 槓東 | `kong east` | Claim a fourth copy, then draw a replacement. |
| 暗槓東 | `concealed kong east` | Declare four loose copies on your turn, then draw a replacement. |
| 加槓東 | `add kong east` | Add a loose 東 to your exposed 東 triplet, then draw a replacement. |
| 食七萬 | `claim 7m` | Finish on another player's discard. A final `摸七萬` or `draw 7m` tests self-draw instead. |

### Counting 番

The gold seal shows the total. The example above scores **6番** from 混一色 (3), 紅中 (1) and 槓上自摸 (2 including 自摸). By default, wins start at **0番** and cap at **13番**. These house limits replace the three-faan minimum and ten-faan ceiling in the [Hong Kong Mahjong Association rules, pp. 30–35](https://static1.squarespace.com/static/69fb2e71e03eda79b41ed536/t/6a735a3d189a197d3a88a1ff/1785944637696/HKMA_Rules_Bilingual_2026_MegaMahj.pdf#page=30).

Every matching pattern stays visible. Add the following values unless a fixed hand applies.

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

The highest matching fixed value replaces the sum. The selected cap applies last. For example, 大四喜 beats 字一色. 小四喜 (three wind sets and a pair of the fourth) gets a seal without a separate bonus.

## Which information counts

**Played games.** Each seat scores its own wind once, including an exposed set. A round prefix sets the prevailing wind for this hand. Fixed scores still take precedence. For example, in `開枱699124摸打三索摸打一萬埋單`, South wins on North’s discard with a pung of 南. South gets 1番 for 門風.

**Standalone hands and replays.** Without a seat, a triplet of 東 earns no wind bonus. The example above with 槓東 therefore stays at 6番. A record assumes a legal source for each claim. The font checks for a fifth copy across the deal, draws and incoming claims, even if you discarded a copy earlier. Naming held tiles as part of 上, 暗槓 or 加槓 does not acquire them again.

**Defaults.** The game uses 136 tiles, no flowers, no minimum and a 13番 cap. The [playing guide](playing.md#rules-and-limits) describes payments. There are no flower, last-tile or opening-hand bonuses. The game does not implement robbing a kong or liability payments.
