# 麻雀體 · Commands and prompts

[廣東話](../commands.md)

A **command** is what you type. A **prompt** is what the font shows you. The whole line is your **game record**.

[Base mode and tile inputs](#tiles-and-hand-records) · [English game commands](#english-game-commands) · [Prompts](#read-the-table) · [Calls and kongs](#claim-a-tile) · [Undo and settlement](#inspect-undo-and-settle) · [Examples](#try-a-complete-example) · [Original deals](#the-nine-original-deals)

Use [maa4zoek3](../../fonts/maa4zoek3.ttf) **Regular** for tiles. Type `10k2p3s` to see 一萬、二筒、三索. For a game, choose **Wide** or **Board** for the whole line. [Compare the three styles](../../index.html#styles) or type a game in the [playground](../../index.html). It opens in Board. Select **Board** to switch to Wide without changing your record.

Keep the record together and append moves at the end. The font reads the commands, while your editor controls line spacing. If an app breaks at spaces, use `play033dx1m`. Apps that split the record or disable required OpenType substitutions may show partial output.

## Start a game

The playground opens with the tile keyboard visible. Use the keyboard icon beside the input to hide or show it. Tap a tile to add it to a hand, or to discard it during a game. To claim South’s discard, choose **Pung** then **South**. For **Chow**, pick North’s discard first, then the two tiles from your hand.

| Where you are | What to type |
| --- | --- |
| Beside a face-down tile in [Shuffled.rtf](../../examples/Shuffled.rtf) | Click just past the right edge of the green panel. Type `play d` or `開枱摸` to deal and draw. Each panel holds a different deal. |
| On a blank line | Type `play033` or `play123456`. The Chinese forms are `開枱033` and `開枱123456`. Use exactly three or six digits. Keep leading zeros. `開局零三三` also works. |
| On a blank line without an opening command | Type [tiles or a hand record](#tiles-and-hand-records) for automatic rendering and scoring. |

**Try one decision.** Type either line in a blank field. In TextEdit, use **Edit → Paste and Match Style**.

```text
play033 d x1m
開枱033摸打一萬
```

South discards 五索. The wall shows **82**. The two prompts are alternatives.

- Type `sp` (南碰) to take 五索, then `x9p` (打九筒) to discard.
- Type `pass` (過) to decline it. West and North play, leaving **80** tiles. Type `d` (摸) to draw.

## House rules

Start a line with any combination of settings, then type your game or hand. These two lines both open deal 033 with a three-faan minimum, an eight-faan cap and East as the prevailing wind.

```text
三番起糊八番封頂東圈開枱033摸打一萬
min3 cap8 roundE play033 d x1m
```

| Cantonese | English | Effect |
| --- | --- | --- |
| 一番起糊 · 二番起糊 · 三番起糊 | `min1` · `min2` · `min3` | Require at least that many 番 to win. Default 0. |
| 三番封頂 through 十三番封頂 | `cap3` through `cap13` | Limit the total and payment, including fixed hands. Default 13. |
| 東圈 · 南圈 · 西圈 · 北圈 | `roundE` · `roundS` · `roundW` · `roundN` | Add 1番 for a set of the prevailing wind. No round by default. |
| 東位 · 南位 · 西位 · 北位 | `seatE` · `seatS` · `seatW` · `seatN` | Assign a seat to a standalone hand or one-player record. At the table you always play East. |

Put one space after each English setting. Cantonese settings can touch. If you repeat a setting, the last value wins. After a face-down tile, type the settings before the opening, for example `min3 cap8 play d`. Keep one language per line in editors that split Chinese and Latin text.

**What changes during play.** A minimum applies to all four seats. The font skips 食糊 prompts below the minimum and still offers legal calls. A self-draw below the minimum shows 番不足. Discard to continue. A forced win or settlement shows 錯. Undo it with `u` or `返去`.

Try `min2 play088423 d xR`. West offers a 2番 win. Append `wwin b` for the receipt. Now try `min3 play088423 d xR`. The same discard falls short, so play moves on to North’s 上 offer.

**Saved games.** Setting a minimum switches the [nine original deals](playing.md#original-deals) to the live engine. The starting tiles and wall stay the same, but your rack appears in deal order and opponents play closed. Their responses can change. A cap or round alone retains the original engine. Changing a prefix replays the whole line.

## English game commands

The prompts on the board stay in Chinese. Each shortcut performs the same move as the Chinese command. Spaces between moves are optional.

| English | Chinese | Action |
| --- | --- | --- |
| `play033` | `開枱033` · `開局033` | Deal by number. Keep leading zeros. |
| `play` | `開枱` | Open a face-down tile in the shuffled pack. A blank line needs a number. |
| `d` | `摸` | Draw, skipping any remaining offers. |
| `x1m` · `x10k` | `打一萬` | Discard a tile you hold. |
| `pass` · `-` | `過` | Decline one offer. |
| `sp` · `wp` · `np` | `南碰` · `西碰` · `北碰` | Pung the indicated seat’s discard. |
| `sk` · `wk` · `nk` | `南槓` · `西槓` · `北槓` | Kong the discard and draw a replacement. |
| `swin` · `wwin` · `nwin` | `南食糊` · `西食糊` · `北食糊` | Win on a discard. |
| `c4m2m3m` | `上四萬二萬三萬` | Chow from North. Put the claimed tile first. |
| `ck2p` | `暗槓二筒` | Concealed kong. |
| `ak8m` | `加槓八萬` | Add a fourth tile to a pung. |
| `p` · `k` · `win` | `碰` · `槓` · `食糊` | Short calls on the nine original deals. On new deals these refer to North after a discard. `win` also confirms a self-draw. |
| `pE` · `kE` | `碰東` · `槓東` | Specify the tile instead of the seat. |
| `c` | `上` | Short chow on an original deal with only one possible run. |
| `o`, `sort`, `organize`, `organise` | `排牌` | Sort your loose tiles. |
| `v` | `睇牌` | Reveal the other hands. |
| `u` | `返去` | Undo a complete move. Use Delete for a partial word. |
| `b` | `埋單` | Show balances when settlement is available. |

Use `1m`–`9m` for 萬, `1p`–`9p` for 筒 and `1s`–`9s` for 索. Use these three suffixes for chow. For honours, use `E S W N R G Wh` for 東南西北中發白. In `sp`, South names the player. In `xS`, South names the tile. Long names such as `two dots` are for base mode.

Try `play088423 d xR wwin b` for a complete hand. Discard 中, win on West’s 三萬 and see all four balances.

After an explicit win command, the wall and score stay fixed. You can settle once with `b` or `埋單`. Further moves stay in the text and have no effect on the result. Undo removes one command at a time, including ignored moves. If a declaration was invalid, undo it before continuing.

## Read the table

The counter shows the tiles left in the wall and the current action. Look below your rack for **gold calls** and a **white pass or draw prompt**.

| What you see | What to do |
| --- | --- |
| 摸牌 | Type `摸`. The font supplies the tile. |
| 打牌 | Type `打` followed by a tile you hold, such as `打二筒`, `打2筒` or `打白`. |
| 南打, 西打 or 北打 beside a tile | That player just discarded it. Choose one of the options below your rack. |
| 過 | Type `過` to decline this offer and stop at the next decision. |
| 摸 | Type `摸` to skip all remaining offers this turn and draw. |
| 自摸 or 食糊 with your score | You won. Type `埋單` for all four balances. |
| An opponent's 自摸 or 食糊, or 流局 | The hand is over. After an opponent wins in the shuffled pack, typing `摸` or `埋單` keeps the result on screen. Start a new line to deal again. |
| 錯 | Finish the command if you're still typing. Otherwise use `返去` for a complete move or Delete for a partial one. |

## Claim a tile

On a live deal, draw once, then discard. After 碰 or 上, discard directly. A 槓 includes its own replacement draw. If you type `play033 d d`, the second draw shows 錯 and the wall stays at 83. An illegal discard or kong shows 錯. The board stays put even if you keep typing. Undo one command at a time with `u` or `返去` until 錯 clears. For example, `play033 d x9s d u u` restores the first draw with 83 tiles left.

For the shuffled pack and new numbered deals, **copy the seat shown in gold**. It identifies who discarded the tile. For example, `西碰` takes West's discard, whatever the tile is. Don't add the tile name.

| Command | When to use it | What happens next |
| --- | --- | --- |
| `南碰` · `西碰` · `北碰` | You hold two matching tiles. | Discard with `打` and a tile. |
| `南槓` · `西槓` · `北槓` | You hold three matching tiles. | The font draws a replacement from the back. |
| `南食糊` · `西食糊` · `北食糊` | The discard completes your hand. | The font shows your patterns and 番 total. |
| `上四萬二萬三萬` | North discarded 四萬 and you hold 二萬 and 三萬. | Discard next. Put the claimed tile first. The other two can go in either order. |
| `暗槓二筒` | You hold all four 二筒 on your turn. | Automatic replacement draw. |
| `加槓八萬` | You have an exposed 碰 of 八萬 and hold the fourth copy. | Automatic replacement draw. |

**Passing.** Each `過` declines one offer, including all the calls on that tile. You can still claim a later discard. Try `開枱009091摸打四萬`. South offers a 碰. Type `過` and West offers another. Now `西碰` works and `南碰` shows 錯. To go back to South, undo the invalid call and the pass with `返去返去`.

**蘇州過後無艇搭.** On shuffled and new numbered deals, once you let a winning tile pass, you cannot win on another copy of it before your next draw. For example, if South and North both discard 三筒, taking North’s 三筒 for 上 can still be legal. A different winning tile is still available.

**Last discard.** With zero tiles left, the final discard can only be claimed for 食糊. If it wins, accept the gold prompt or type `過` to let the hand end. A draw ends in 流局.

**食換.** After 碰 you cannot immediately discard the same tile. After 上 you cannot immediately discard any tile that would complete a run with the two tiles you used from your rack. For example, after `上四筒二筒三筒`, both 一筒 and 四筒 are off limits for that discard. This applies to both game engines and standalone hand records.

Use full Chinese tile names with `上`, `暗槓` and `加槓`. For example, `打2筒` works for a discard, but a concealed kong needs `暗槓二筒`. The gold `上` prompt needs all three tiles. After 上 or 碰 discard first. You can declare 暗槓 or 加槓 after your own draw or a kong replacement. After a kong, check for 自摸 before discarding. No extra `摸` is needed.

On these deals, bare `碰`, `槓` and `食糊` after a discard refer to **North**. The named forms `碰七筒` and `槓七筒` also refer to North. Using the full seat command avoids ambiguity.

## Inspect, undo and settle

| Command | Effect |
| --- | --- |
| `排牌` | Order loose tiles by 萬, 筒, 索, then 東南西北中發白. Declared sets stay put. |
| `睇牌` | Reveal all three opponents' hands. To hide them again, remove `睇牌` or undo it while it's the last command. |
| `返去` | Undo the last complete command. Repeat up to eight times in a row. To reconsider a pass, undo `過` first. |
| `埋單` | Show balances after your win. Self-draw scores automatically. You can also confirm it with `食糊`. See [how 番 are counted](scoring.md#counting-番). |

Try `開枱033摸打一萬排牌` or `play033 d x1m sort`. New draws stay sorted. You can still claim 五索 with `南碰` or `sp`. Remove the sort command to go back to deal order, or undo it while it is the last command. Sorting leaves the game and score unchanged. In the playground, **Sort** adds or removes the command for you.

To read the commands behind the board, copy the line into a plain text document. Edit the original line to replay it from an earlier move.

## Try a complete example

Each line below starts a separate game. Paste one into a blank paragraph. For a discard win, stop before the seat command to see the offer.

| Game record | What to look for |
| --- | --- |
| `開枱007摸打五萬上四萬二萬三萬` | Take North's 四萬 to make 二三四萬. |
| `開枱144摸打三萬北槓` | Kong 七筒 and draw 一索 from the back. |
| `開枱198摸暗槓二筒` | Concealed kong with a 三筒 replacement. |
| `開枱003256摸打一萬北碰打五萬摸加槓八萬` | Upgrade the 碰 of 八萬 and draw 北. |
| `開枱088423摸打中西食糊埋單` | Win on West's 三萬. 平糊 and 門前清 give 2番. West pays you 9. |
| `開枱024574摸打三索摸埋單` | Draw 六索 to win. Each opponent pays you 3. |

## The nine original deals

`852`, `134634`, `224`, `036`, `591633`, `002`, `006819`, `699124` and `114` keep their [original rules](playing.md#original-deals). The other players can call tiles here unless you set a [minimum](#house-rules).

- Follow the short prompts `碰`, `槓` and `食糊` without a seat. You can specify the tile, as in `碰東` or `槓東`. Try `開枱134634摸打白槓東`.
- Use the full three-tile `上` command. Bare `上` also works when the game has only one possible run.
- You can expose two sets. `暗槓` and `加槓` are unavailable. `埋單` also works after an opponent wins or the hand ends in a draw.

## Tiles and hand records

**Base mode is the default on a new line.** Select maa4zoek3 Regular and type `10k2p3s`. You should see 一萬、二筒、三索. Copy the line as plain text and you get the original `10k2p3s` back. The same font handles both modes.

| What you type | What the font does |
| --- | --- |
| Individual tiles or an incomplete hand | Draws the tiles in the order you typed them. |
| `中三索二筒一萬排牌` or `R 3s 2p 1m sort` | Shows 一萬、二筒、三索、中. You can also use `organize` or `organise`. The single letter `o` is for games only. |
| Exactly 14 tiles | Checks the hand automatically. A win shows 糊, all matching patterns and a total from 0 to 13番. A legal hand that does not win shows 未糊. |
| A hand followed by moves | Replays your moves. You supply every incoming tile, including replacements after a kong. There is no wall or opponent play in base mode. |

The fifth and later copies of a tile get a pink face and a **錯** stamp. Aliases count together. Try `R red R R green R R`. Only the last two red dragons are marked.

| Stamp | Meaning |
| --- | --- |
| 多過四隻 | A 14-tile hand contains more than four copies of one tile. |
| 大相公 | More than 14 hand slots. Each declared kong occupies three slots and uses four copies. |
| 小相公 | You asked to score a hand with fewer than 14 slots. |
| 未糊 | The tiles are legal, but the hand does not win. |

A 13-tile rack is normal between turns. To check a partial hand, append `計番` or ` score`, as in `一萬二萬計番` or `1m 2m score`. Remove the suffix to keep building. For illustrations, choose **Free-form tiles** in the playground or enable stylistic set 9 (`ss09`) in your editor. This hides stamps and scores while keeping the input intact.

### Numbered tiles

Type a Chinese name or any of the listed codes. For example, `一萬`, `1m` and `10k` all give the same tile. Amounts work only for 萬.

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

- **Amounts** accept a space before the k. `10 k` and `10K` both give 一萬. `3k` stays text. Use `30k` for 三萬.
- **Chinese** accepts either kind of digit and the names 餅 for 筒 and 條 for 索. For example, `二筒`, `2筒`, `二餅` and `2餅` give the same tile.
- **English and Cantonese** accept a digit with or without a space before a longer suit name, or a number word with a space. Try `2tung`, `2 dots` or `two dots`. Keep single-letter codes together, as in `2p`.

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

Use spaces between English honours, as in `E S W N R G Wh`. Standalone `S` means 南. Lowercase `s` alone stays text and `3s` gives 三索. Chinese names can run together, as in `東南西北中發白`.

### Score the same hand three ways

Start with these 13 tiles, then append one of the endings below with a space.

```text
1m 2m 3m 3p 4p 5p 1s 2s 3s R R R G
```

| Append | Result | Score |
| --- | --- | --- |
| `G` | A complete closed hand. The source of the last tile is unspecified. | 門前清 + 紅中 = 2番 |
| `draw green` | You drew 發 yourself. | 門前清 + 紅中 + 自摸 = 3番 |
| `claim green` | You won on someone else's 發. | 門前清 + 紅中 = 2番 |

In a Chinese record the three endings are `發`, `摸發` and `食發`. See [hand records and calls](scoring.md#replay-a-hand) for `打` (discard), `上` (chow), `碰` (pung), `槓` (kong), `暗槓` (concealed kong) and `加槓` (add kong).

**In a game opened with 開枱**, type `摸` alone and the wall supplies the tile. Use `打二筒` or `打2筒` in Chinese, or `x2p` in English. Keep to one script if your app splits mixed text.
