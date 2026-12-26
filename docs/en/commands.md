# 麻雀體 · Commands and prompts

[廣東話](../commands.md)

Apply **Wide** or **Board** to the whole line. Append each command at the end. The prompts below your tiles show the next legal moves.

[Play a hand](playing.md) · [Tile inputs](tiles-and-hand-records.md) · [House rules](house-rules.md) · [Examples](#try-a-complete-example)

### English game commands

Board prompts stay in Chinese, and spaces between English moves are optional.

| English | Chinese | Action |
| --- | --- | --- |
| `play[852]` | `開枱[852]` | Replace `852` with your own [seed](#start-a-game). |
| `d` | `摸` | Draw, skipping any remaining offers. |
| `x1m` · `x10k` | `打一萬` | Discard a tile you hold. |
| `pass` · `-` | `過` | Decline one offer. |
| `sp` · `wp` · `np` | `南碰` · `西碰` · `北碰` | Pung the indicated seat’s discard. |
| `sk` · `wk` · `nk` | `南槓` · `西槓` · `北槓` | Kong the discard and draw a replacement. |
| `swin` · `wwin` · `nwin` | `南食糊` · `西食糊` · `北食糊` | Win on a discard. |
| `c4m2m3m` | `上四萬二萬三萬` | Chow from North. Put the claimed tile first. |
| `ck2p` | `暗槓二筒` | Concealed kong. |
| `ak8m` | `加槓八萬` | Add a fourth tile to a pung. |
| `p` · `k` · `win` | `碰` · `槓` · `食糊` | After a discard these refer to North. `win` also confirms a self-draw. |
| `pE` · `kE` | `碰東` · `槓東` | Specify the tile discarded by North. |
| `o`, `sort`, `organize`, `organise` | `排牌` | Sort your loose tiles. |
| `v` | `睇牌` | Reveal the other hands. |
| `u` | `返去` | Undo a complete move. Use Delete for a partial word. |
| `b` | `埋單` | Show all four balances after any win or draw. |

Every move accepts the same [Chinese tile names and short codes](tiles-and-hand-records.md). For example, `暗槓二餅` and `ck2t` mean the same thing. For a chow, put the claimed tile first. The other two can swap places, so `上四萬二萬三萬` and `c40k3w2c` are equivalent. Long English names like `two dots` are for standalone hands.

## Start a game

The text in brackets is the **seed**. Type a random string for a random deal. Repeat the exact seed to get the same opening hands and wall.

Use one or more printable ASCII characters. Letters, digits, spaces and punctuation all work except `[` and `]`. Case and spaces count.

<!-- maa4zoek3:wide -->
| Seed | Full input | Result |
| --- | --- | --- |
| Uppercase | `play[HK 42!]` | Your first three tiles are 西, 東 and 九筒. |
| Lowercase | `play[hk 42!]` | Changing the case gives you 二萬, 六筒 and 九索. |
| Digits | `play[852]` | Digits work the same way. Repeat this seed to start with 一筒, 發 and 五索 again. |

## Read the table

Check the wall counter and look below your rack for **gold calls** and a **white pass or draw prompt**.

| What you see | What to do |
| --- | --- |
| 摸牌 | Type `摸`. The font supplies the tile. |
| 打牌 | Type `打` plus a tile you hold, such as `打二筒`, `打2筒` or `打白`. |
| 南打, 西打 or 北打 beside a tile | That player just discarded it. Pick a prompt below your rack. |
| 過 | Decline this offer and stop at the next decision. |
| 摸 | Skip remaining offers this turn and draw. |
| 自摸 or 食糊 with your score | You won. Type `埋單` for all four balances. |
| An opponent’s 自摸 or 食糊, or 流局 | Hand over. Type `埋單` for balances, then start a new line. |
| 錯 | Finish typing if incomplete, or undo with `返去` (Delete for a partial word). |

## Claim a tile

Copy the **gold seat** without the tile name (for example `西碰`). Bare `碰`, `槓`, `食糊` and named forms like `碰七筒`, `槓七筒` all refer to **North**.

| Command | When to use it | What happens next |
| --- | --- | --- |
| `南碰` · `西碰` · `北碰` | You hold two matching tiles. | Discard with `打` and a tile. |
| `南槓` · `西槓` · `北槓` | You hold three matching tiles. | Draws a replacement from the back. |
| `南食糊` · `西食糊` · `北食糊` | The discard completes your hand. | Shows your patterns and 番 total. |
| `上四萬二萬三萬` | North discarded 四萬 and you hold 二萬 and 三萬. | Discard next. Claimed tile first, other two in either order. |
| `暗槓二筒` | You hold all four 二筒 on your turn. | Automatic replacement draw. |
| `加槓八萬` | Exposed 碰 of 八萬 plus the fourth copy. | Automatic replacement draw. |

- **Chow and kongs.** Use full Chinese tile names for `上`, `暗槓` and `加槓` (`打2筒` works for discards, but concealed kong needs `暗槓二筒`). Kongs draw automatically (check for 自摸 before discarding). Declare `暗槓` or `加槓` only after your own draw or a kong replacement.
- **食換.** Discard directly after 碰 or 上 with no draw. After 碰 you cannot immediately discard the same tile. After 上 you cannot discard any tile that completes a run with the two hand tiles you used (after `上四筒二筒三筒`, 一筒 and 四筒 are blocked). Also applies to standalone records.
- **Passing.** `過` declines all calls on that tile. Try `開枱[1006385]摸打四萬`. South offers a 碰, `過` moves to West’s 碰, so `西碰` works while `南碰` shows 錯 (`返去返去` undoes both).
- **蘇州過後無艇搭.** Passing a winning tile blocks winning on another copy before your next draw, though 上 or a different winning tile stays legal.
- **Last discard.** At zero tiles left, the final discard can only be claimed for 食糊, otherwise the hand ends in 流局.
- **Errors.** An illegal move, such as drawing twice, freezes the table and shows 錯. Append `u` or `返去` once per move until 錯 clears.

## Inspect, undo and settle

| Command | Effect |
| --- | --- |
| `排牌` | Sort loose tiles by 萬, 筒, 索, then 東南西北中發白. New draws stay sorted and declared sets stay put. |
| `睇牌` | Reveal opponents’ hands. Remove `睇牌` or undo while it’s last to hide them again. |
| `返去` | Undo the last complete command, up to eight times in a row. Undo `過` to reconsider a pass. |
| `埋單` | Show balances after any win or draw. Self-draw scores automatically, or confirm with `食糊`. See [how 番 are counted](scoring.md#counting-番). |

Append `sort` to keep your draws sorted. Remove it or undo it to restore deal order. After a win, settle once with `b` and undo any extra commands one at a time.

## Try a complete example

Each line starts a separate game. For a discard win, stop before the seat command to see the offer.

<!-- maa4zoek3:wide -->
| Move | Game record | Result |
| --- | --- | --- |
| Pung | `play[864] d x1s p8b` | Take North’s 八索 to make a pung with the two in your hand. |
| Chow | `play[0165] d x5m c4m2m3m` | Take North’s 四萬 to make 二三四萬. |
| Kong | `play[046576] d x3m nk` | Kong 七筒 and draw 一索 from the back. |
| Concealed kong | `play[669639] d ck2p` | Concealed kong with a 三筒 replacement. |
| Added kong | `play[1074423] d x1m np x5m d ak8m` | Upgrade the 碰 of 八萬 and draw 北. |
| Discard win | `play[176667] d xR wwin b` | Win on West’s 三萬. 平糊 and 門前清 give 2番. West pays you 9. |
| Self-draw | `play[1473943] d x3s d b` | Draw 六索 to win. Each opponent pays you 3. |
| Settlement | `play[516680] d xS d x6m b` | South wins on North’s discard with an exposed pung of 南. North pays 6. |
