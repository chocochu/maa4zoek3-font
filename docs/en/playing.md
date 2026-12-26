# 麻雀體 · Play a hand

[廣東話](../playing.md)

[Commands and prompts](commands.md) lists what to type for each turn, with examples you can paste into TextEdit.

[Install maa4zoek3](installation.md) and select Regular in a rich text document. **[Tiles are the default](commands.md#tiles-and-hand-records).** Type `一萬`, `10k` or a whole hand. A winning 14-tile hand shows its patterns and total automatically.

[Compare the three styles](../../examples/web.html). **Wide** puts all three opponents above your hand. **Board** seats them around the table. In your editor, apply either style to the whole line. Regular reserves only one tile’s height, so a game can overlap nearby text.

Type **`play033 d x1m`** in your document or the [playground](../../README.en.md#playground). South offers 五索. Append `sort` or `o` to arrange your hand, then `sp` to take 五索 or `pass` to decline. New draws stay sorted. To try the same position with sorting already on, open either game in the style comparison. See [English game commands](commands.md#english-game-commands) for every shortcut.

**Resume in the playground.** The `?game=` parameter holds your moves. Bookmark or copy the URL to continue from that point. After switching to Tiles or Score, select **Resume**. After opening a different deal, use your browser’s **Back** button. Anyone with the link can read the record.

## <a id="game-limits"></a>What are the game limits?

Play is experimental. **Each line plays one hand with you as East.** The dealer stays fixed and scores reset between hands. The set has 136 tiles without flowers. Robbing a kong and liability payments are unsupported.

You can discard up to 24 times and declare four sets. Each opponent can expose one set and can claim your discards or another opponent’s. Try [a chain of three calls](#see-the-opponents-call). Every seat can win by self-draw or on a discard. Type `b` after any win or draw for the four balances.

**Want a random deal?** Choose Play, then Shuffle in the playground. In a blank document, the font needs three or six digits after `play` or `開枱`. You can also open a [pre-shuffled hand](#play-a-surprise-hand).

## Play a surprise hand

1. Open [Shuffled.rtf](../../examples/Shuffled.rtf) in TextEdit with maa4zoek3 installed.
2. Click just past the right edge of a green panel. Type `開枱` to reveal your hand.
3. Type `摸` to draw, then `打` and the name of a tile you hold. Follow the prompts beneath your rack. Save as RTF to resume.

Each of the 24 panels holds a different six-digit number picked when the file was created. The font displays it as a face-down tile. Opening the same panel always gives the same deal. Pick an unused panel for a fresh hand.

To make another pack, run `bun run shuffle` from the project root. It creates a separate numbered RTF and leaves existing games alone. You only need the font and the document to play.

## Play in a blank document

**Type `play041` on a new line.** You’re East. Append ` d x9s` to draw and discard 九索. West takes South’s 三筒 for a chow. North draws and discards, leaving 81 tiles in the wall. Append ` d` for your next draw.

Keep each game on one line in the same font. Spaces between moves are optional. If pasting, use **Edit → Paste and Match Style**. Allow about 430 points of width at 36 pt. In TextEdit the selected style sets the height, even before you type the opening command. The browser specimen adjusts the height as you type.

## Choose house rules

Type `三番起糊八番封頂東圈開枱033` or `min3 cap8 roundE play033` for a 3番 minimum, 8番 cap and East round. On a face-down tile, omit the number. See [all settings](commands.md#house-rules) before editing a saved game.

## Deal a new hand

Type `開枱` and **any three or six digits**, including leading zeros. `開局一二三` also works. Within one font version, the same number and moves reproduce the same game.

Try **`開枱033摸打一萬`**. South discards 五索 and the table pauses with 82 tiles left. Type the gold command **`南碰`**, then discard with `打九筒`. Or type **`過`** instead of taking the 五索. West and North play and the wall drops to 80. Append `摸` for your next draw.

| Try on a new line | What happens |
| --- | --- |
| `開枱043摸打七萬西碰` | Take West's 北. North skips this turn. |
| `開枱007摸打五萬上四萬二萬三萬` | Take North's 四萬 to make 二三四萬. Put the discard first. |
| `開枱144摸打三萬北槓` | Claim North's discard and draw 一索 from the back. |
| `開枱198摸暗槓二筒` | Declare a concealed kong and draw 三筒. |

For 碰, 槓 and 食糊 on a discard, **include the seat shown in gold**, such as `西食糊`. This records whose discard you took so the font can replay the turn. For 上, type all three tiles. To extend a 碰, type `加槓` and the tile. Use `睇牌` to see the other hands and `返去` to undo a command.

See [passing and 食換](commands.md#claim-a-tile) for which claims and immediate discards are legal.

### Table rules

Each seat starts with 13 tiles, leaving 84 in the wall. Opponents can win with four sets and a pair or 十三幺.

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

## See the opponents call

Try each record on a separate line. The sideways tile came from a discard. Append `睇牌` or ` v` to see everyone’s loose tiles.

| Record | What happens |
| --- | --- |
| `play041 d x9s` | West takes South’s 三筒 for a chow. Your 九索 stays in your river. |
| `play000482 d xN` | North pungs 北. South pungs North’s 白, then West and North both draw. |
| `play008003 d x6m` | South chows 六萬. North kongs South’s 二索 and draws a replacement from the back. |
| `play698983 d x2m` | South chows 二萬, North pungs 白, then West pungs 西. Play comes back to North for a draw. The wall shows 82. |

**When opponents call.** South keeps 萬, West keeps 筒 and North keeps 索. Each looks for an exposed kong, a pung of their seat wind or a dragon, or the middle tile of a run in their suit from the previous seat. For a pung or chow they discard their last dealt tile, so they pass if they need it for the set or cannot legally discard it.

Opponents consider your discard and the first reply, including each immediate discard after a call. After a reply stands, they resume drawing in seat order until your next discard. They pass on uncertain claims that might interrupt your choices. They still check every discard for a win.

A closed opponent who keeps a draw discards their oldest tile and stops calling for sets. After exposing a set, they discard each subsequent draw unless it wins.

### Rules and limits

Type `埋單` or `b` after any win or draw. If a claim is still open, settling early shows 錯 and leaves the choice in place. Undo with `u` or `返去`.

One share is the [winner’s 番](scoring.md#counting-番) plus one. Each other seat pays one share on a self-draw. On a discard the discarder pays all three shares. A draw settles at zero.

Try `play002414 d xS d x6m b`. South pungs 南 and wins on North’s discard. South earns 1番 for the seat wind, so North pays 6 points. Prefix the line with `roundS ` to count the round wind too. North now pays 9.
