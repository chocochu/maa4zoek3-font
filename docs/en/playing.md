# 麻雀體 · Play a hand

[廣東話](../playing.md)

[Commands and prompts](commands.md) lists what to type for each turn, with examples you can paste into TextEdit.

[Install maa4zoek3](installation.md) and select Regular in a rich text document. **[Tiles are the default](commands.md#tiles-and-hand-records).** Type `一萬`, `10k` or a whole hand. A winning 14-tile hand shows its patterns and total automatically.

[Compare the three styles](../../index.html#styles). **Wide** puts all three opponents above your hand. **Board** seats them around the table. In your editor, apply either style to the whole line. Regular reserves only one tile’s height, so a game can overlap nearby text.

Type **`play033 d x1m`** in your document or the [playground](../../index.html). South offers 五索. Append `sort` or `o` to arrange your hand, then `sp` to take 五索 or `pass` to decline. New draws stay sorted. To try the same position with sorting already on, open either game in the style comparison. See [English game commands](commands.md#english-game-commands) for every shortcut.

To continue an older Maajeuk Play game, select its entire record, apply maa4zoek3 Wide or Board, then save a copy. The seed and moves stay the same. A correction to illegal discards after 上 changes some opponent responses in `114` and `699124`. Keep the original font and file for an exact replay. In plain text files the moves survive, but you must select the style again.

## <a id="game-limits"></a>What are the game limits?

Play is experimental. **Each line plays one hand with you as East.** The dealer stays fixed and scores reset between hands. The set has 136 tiles without flowers. Robbing a kong and liability payments are unsupported.

- **Most deals**, including `play033`, allow up to 24 discards and four declared sets for you. Opponents play closed. They can win by self-draw or on anyone’s discard, but only your wins show a score and allow settlement (`b`).
- **[Nine original deals](#original-deals)**, including `play852`, let opponents chow, pung and kong. Each opponent can expose one set and you can expose two. You can settle after any win or a draw. Setting a [minimum score](commands.md#house-rules) switches these deals to the rules above. The wall stays the same, but opponents may play differently.

**Want a random deal?** Choose Play, then Shuffle in the playground. In a blank document, the font needs three or six digits after `play` or `開枱`. You can also open a [pre-shuffled hand](#play-a-surprise-hand).

## Play a surprise hand

1. Open [Shuffled.rtf](../../examples/Shuffled.rtf) in TextEdit with maa4zoek3 installed.
2. Click just past the right edge of a green panel. Type `開枱` to reveal your hand.
3. Type `摸` to draw, then `打` and the name of a tile you hold. Follow the prompts beneath your rack. Save as RTF to resume.

Each of the 24 panels holds a different six-digit number picked when the file was created. The font displays it as a face-down tile. Opening the same panel always gives the same deal. Pick an unused panel for a fresh hand. The pack uses the experimental rules below.

To make another pack, run `python3 tools/shuffle.py` from the project root. It creates a separate numbered RTF and leaves existing games alone. You only need the font and the document to play.

## Play in a blank document

**Type `開枱852` on a new line.** You're East, at the bottom. Append `摸打二筒`. South discards 發, West discards 東 and North discards 白. There are 80 tiles left. Type `摸` for your next draw. Choose Regular on a fresh line for ordinary tile spacing.

Keep each game on one line in the same font. Spaces between moves are optional. If pasting, use **Edit → Paste and Match Style**. Allow about 430 points of width at 36 pt. In TextEdit the selected style sets the height, even before you type the opening command. The browser specimen adjusts the height as you type.

## Choose house rules

Type `三番起糊八番封頂東圈開枱033` or `min3 cap8 roundE play033` for a 3番 minimum, 8番 cap and East round. On a face-down tile, omit the number. See [all settings](commands.md#house-rules) before editing a saved game.

## Deal a new hand

Type `開枱` and **any three or six digits**, including leading zeros. `開局一二三` also works. Within one font version, the same number and moves reproduce the same game. The nine original numbers below use their original engine unless you [set a minimum](commands.md#house-rules). All other numbers use the experimental engine.

Try **`開枱033摸打一萬`**. South discards 五索 and the table pauses with 82 tiles left. Type the gold command **`南碰`**, then discard with `打九筒`. Or type **`過`** instead of taking the 五索. West and North play and the wall drops to 80. Append `摸` for your next draw.

| Try on a new line | What happens |
| --- | --- |
| `開枱043摸打七萬西碰` | Take West's 北. North skips this turn. |
| `開枱007摸打五萬上四萬二萬三萬` | Take North's 四萬 to make 二三四萬. Put the discard first. |
| `開枱144摸打三萬北槓` | Claim North's discard and draw 一索 from the back. |
| `開枱198摸暗槓二筒` | Declare a concealed kong and draw 三筒. |

For 碰, 槓 and 食糊 on a discard, **include the seat shown in gold**, such as `西食糊`. This records whose discard you took so the font can replay the turn. For 上, type all three tiles. To extend a 碰, type `加槓` and the tile. Use `睇牌` to see the other hands and `返去` to undo a command.

See [passing and 食換](commands.md#claim-a-tile) for which claims and immediate discards are legal.

### Experimental rules

- You can make up to four sets and discard up to 24 times. Each deal starts with 13 tiles per seat and 84 draws left. There are no flowers.
- South keeps new 萬, West keeps 筒 and North keeps 索. When keeping a draw they discard their oldest tile. Otherwise they discard the draw. They play closed, so only you call 碰, 上 or 槓.
- Opponents can win with four sets and a pair or 十三幺 on their own draw or anyone’s discard. Only your wins get a 番 total and `埋單`. Appending a draw or settlement after an opponent wins preserves the result. You can still edit the earlier moves.

These games apply the [HKMA call and win rules](https://static1.squarespace.com/static/69fb2e71e03eda79b41ed536/t/6a735a3d189a197d3a88a1ff/1785944637696/HKMA_Rules_Bilingual_2026_MegaMahj.pdf#page=17) for [食換, repeated winning tiles and the final discard](commands.md#claim-a-tile). The game always draws the last wall tile when it reaches that turn. The tournament option to decline it is unavailable.

### Competing claims

食糊 takes priority over 碰 or 明槓, which take priority over 上. Only a legal call counts. The font awards one win per discard. If multiple players qualify, the first in turn order after the discarder gets the choice. Turn order runs East → South → West → North → East. An earlier discard that you can claim still pauses play before a later opponent win.

Try this line. North discards 一筒 with 32 tiles left. Both East and West can win.

```text
開枱001106摸打四索摸打八索摸打六筒摸打五索摸打二萬摸打東摸打五萬摸打九索摸打九萬摸打五萬摸打七筒摸打九索摸打二索
```

| Prefix before 開枱 | Result |
| --- | --- |
| None | You're next after North. Type `北食糊` for 1番 or `過` to let West win. |
| `二番起糊` | Only West qualifies. West wins on 一筒. |
| `三番起糊` | Neither qualifies. You can type `上一筒二筒三筒`. |

## Original deals

The following examples and rules apply to `852`, `036`, `224`, `134634`, `591633`, `002`, `006819`, `699124` and `114`. These keep the original short commands and opponent calls. They do not track the missed-win restriction on repeated tiles across opponent turns.

### See the opponents call

Try each line in a fresh paragraph. The sideways tile in an exposed set is the discard the opponent took. Append `睇牌` to inspect the remaining tiles.

| Type | What to look for |
| --- | --- |
| `開枱006819摸打三筒` | North calls 碰 on your 三筒, skipping South and West. North discards 四筒 with 83 tiles left. |
| `開枱699124摸打七萬` | South takes 七萬 to make 六七八萬 and discards 三索. Type `碰` to take it or `過` to let play continue. |
| `開枱114摸打一索摸打東摸打西摸打三筒摸打九萬摸打五筒` | South calls 槓 on your 五筒, takes 三萬 from the back of the wall and discards 七筒. |
| `開枱002摸打七索摸打白摸打五萬摸打二萬` | All three opponents have called. South has a 碰 of 中, West a 槓 of 九索 and North a run of 二三四索. |

### Your turn

Opponents keep playing until someone wins, the wall runs out, you can claim a discard or it's your turn to draw. Gold text under your rack shows your options. A 碰 or 槓 can change the turn order. Follow the white 過 or 摸 prompt to decline a call.

| Type | What happens |
| --- | --- |
| `開枱852` | Deal the starter hand. |
| `摸` | Draw. If someone has discarded, pass on the remaining opponents' offers and advance straight to your draw, unless a bot wins first. |
| `打二筒` | Discard a tile from your hand. You can also use names such as `打發`, `打紅中` or `打3索`. |
| `過` | Decline the current offer and continue to the next decision. |
| `碰` or `碰三筒` | Take the latest discard with two matching tiles. Discard next. |
| `上三索四索五索` | Take North's 三索 using your 四索 and 五索. Name the claimed tile first. Bare `上` works when the compiled position has one possible run. |
| `槓東` | Take the discarded 東 with three held copies. The font draws the replacement from the back automatically. |
| `食糊` | Claim the latest discard and check your hand. Self-draw wins score automatically. |
| `埋單` | Show all four balances after a win or a draw. |
| `睇牌` | Turn the other hands face up for the rest of the line. |
| `返去` | Cancel one complete command. Repeat up to eight times in a row. Use Delete to correct a partial word. |

If **錯** appears, the displayed move is invalid. Append `返去` or delete the offending command before continuing. Save as RTF to resume. To inspect the source moves, copy the game line to a plain text document.

### Two ways to win

After a fresh `開枱852`, append the following. South throws 九索 on the fifth turn. This scores **2番** for 平糊 and 門前清. Append `埋單` to see East +9 and South −9.

```
摸打二筒摸打七筒摸打八筒摸打發摸打白食糊
```

For a **3番 self-draw**, put this entire line in a new paragraph set to Wide or Board. The last draw is 一萬. Try changing one discard.

```
開枱591633摸打九筒摸打四索摸打北摸打白摸打四索摸
```

To try a kong immediately, use `開枱134634摸打白槓東`. Your replacement is 一索.

### Rules and limits

- Each line plays a single flowerless hand with 136 tiles. There is no dealer rotation or running match total. The walls use the same digit permutations and deal order as [四方城](../../experiments/table/README.en.md).
- South favours pairs, West favours runs and North favours a dominant suit. Each opponent can expose one set. They take 碰 or 槓 before 上, and only the next seat can 上. They call selectively. On your discards, they take an available 槓 and reserve 碰 or a middle-tile 上 for a hand that will be waiting to win after discarding. They can win by self-draw or on a discard. They take priority if another bot discards a tile that both you and a bot could claim to win.
- East can expose up to two sets, with no concealed or added kongs. The wall runs to the last tile. There are no flowers or dead wall. Seat winds count automatically. Add a round prefix to score the prevailing wind.
- The [existing pattern scores](scoring.md#counting-番) default to no minimum and a 13番 cap. Settlement uses **house points**. One share equals 番 + 1. On self-draw each opponent pays one share. On a discard the discarder pays all three shares. A draw pays zero.
- Stop at the score or append `埋單`. Changing the text changes the game.
