# 麻雀體 · Play a hand

[廣東話](../playing.md)

Apply [Wide or Board](../../examples/web.html) to the whole line. You sit East. Append each move on the same line.

Type `play[205854]` to practise a pung on South’s 五索. The text in brackets is the [seed](commands.md#start-a-game). Use a random ASCII string to shuffle, or repeat the seed for the same deal.

<!-- maa4zoek3:steps -->
| Step | Append | Result |
| --- | --- | --- |
| Deal | `play[205854]` | Each player gets 13 tiles. The wall has 84 left. |
| Draw | `d` | You draw a second 五索. |
| Discard | `x1m` | You discard 一萬. South discards 五索. Look for 南碰 and 過 below your hand. |
| Pung | `sp` | Your three 五索 form an exposed set. Discard without drawing. |
| Discard again | `x9p` | You discard 九筒. After all three opponents play, 79 tiles remain. Draw again with d. |

To pass instead, append `pass d` after `x1m`. Use `u` to undo. Save the line to resume with the same font version.

[Commands](commands.md) · [House rules](house-rules.md)

## Table rules

Each seat starts with 13 tiles (84 in the wall), and opponents can win with four sets plus a pair or 十三幺. [食換, repeated winning tiles and the final discard](commands.md#claim-a-tile) follow the [HKMA rules](https://static1.squarespace.com/static/69fb2e71e03eda79b41ed536/t/6a735a3d189a197d3a88a1ff/1785944637696/HKMA_Rules_Bilingual_2026_MegaMahj.pdf#page=17). The last wall tile is always drawn.

## Competing claims

食糊 beats 碰 and 明槓, which beat 上, with one win per discard. Ties go to the first legal winner in turn order (East → South → West → North). Earlier offers you can claim pause play before a later opponent win. Below, North discards 一筒 with 32 tiles left and both East and West can win.

```text
開枱[084121]摸打四索摸打八索摸打六筒摸打五索摸打二萬摸打東摸打五萬摸打九索摸打九萬摸打五萬摸打七筒摸打九索摸打二索
```

| Prefix before 開枱 | Result |
| --- | --- |
| None | You’re next after North. Type `北食糊` for 1番 or `過` to let West win. |
| `二番起糊` | Only West qualifies and wins on 一筒. |
| `三番起糊` | Neither qualifies. You can type `上一筒二筒三筒`. |

## See the opponents call

The sideways tile came from a discard. Append `v` or `睇牌` to reveal everyone’s hands.

<!-- maa4zoek3:wide -->
| Call | Full input | Result |
| --- | --- | --- |
| Chow | `play[48254] d x9s` | West chows South’s 三筒. Your 九索 stays in your river. |
| Two pungs | `play[0093660] d xN` | North pungs 北, South pungs North’s 白, then West and North draw. |
| Kong | `play[503464] d x6m` | South chows 六萬. North kongs South’s 二索 and draws a replacement. |
| Three calls | `play[1017510] d x2m` | South chows 二萬, North pungs 白 and West pungs 西. Play returns to North at wall 82. |

**When opponents call.** South keeps 萬, West 筒 and North 索. They declare exposed kongs, pung their seat wind or a dragon, or chow the middle tile of a run in their suit from the previous seat. After a pung or chow they discard their last dealt tile, passing if they need it or cannot legally discard it.

Opponents check your discard, the first reply and any chained calls, resuming normal draws once a discard stands until your next discard. They skip uncertain calls to avoid blocking your choices, but always check every discard for a win. A closed opponent who keeps a draw discards their oldest tile and stops calling. After exposing a set, they discard each draw unless it wins.

## <a id="rules-and-limits"></a>Settle a hand

Type `埋單` or `b` after any win or draw. Settling while a claim is open shows 錯 and keeps the choice open. Undo with `u` or `返去`. One share is the [winner’s 番](scoring.md#counting-番) plus one. On a self-draw each other seat pays one share, on a discard the discarder pays all three, and draws settle at zero.

<!-- maa4zoek3:wide -->
| Round | Full input | Payment |
| --- | --- | --- |
| No round | `play[516680] d xS d x6m b` | South wins on North’s discard. The pung of 南 earns 1番 for seat wind. North pays 3 × 2 = 6. |
| South round | `roundS play[516680] d xS d x6m b` | The same pung also earns 1番 for round wind. North pays 3 × 3 = 9. |

## <a id="game-limits"></a>What are the game limits?

Play is experimental. **Each line plays one hand with you fixed as East**, with no dealer rotation and scores resetting between hands. The set has 136 tiles without flowers, and robbing a kong and liability payments aren’t supported. You get up to 24 discards and four declared sets. Each opponent can expose one set and [claim from you or another opponent](#see-the-opponents-call). Every seat can win by self-draw or discard. Type `b` (`埋單`) after a win or draw for balances.
