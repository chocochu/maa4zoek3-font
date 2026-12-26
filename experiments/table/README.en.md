# 四方城 · Four seats in one line

[廣東話](README.md)

Run `bun run build:experiments` at the repository root to create the local TTF and WOFF2.

Open [maa4zoek3 Table](index.html) or use the separate variable font (`maa4zoek3Table.ttf`). Try **Play**, drag the turn slider, change seats or enable **Reveal all**. The sample is a scripted 84-turn record. Press **Deal** for a new table, starting with East.

Each turn, press **Draw** to preview the next tile from the current seat. Tap a tile along the bottom to discard it and put the draw in its place. **Discard draw** throws the new tile instead. Changing an earlier discard keeps all later slot choices. **Restore** returns to the original line and turn.

```
開枱852①⑭⑤⑫
```

The seed is three or six digits, including leading zeroes. Here East replaces the leftmost tile, South throws the draw, West replaces the fifth tile and North replaces the twelfth. Each circled number ①–⑭ encodes one draw and discard. The font deals 13 tiles per player in three rounds of four followed by one each. Its four inner rows show the remaining 84 tiles as individual backs. The red wind marks the next player. The number in the centre counts unused tiles.

| Font control | Values |
| --- | --- |
| `TURN` | 0 for the deal through 84 for the full record. Stops at the end of a shorter line. |
| `SEAT` | 0 East, 1 South, 2 West, 3 North. Puts that player's hand at the bottom. |
| `OPEN` | 0 hides the other three hands, 1 reveals them. |
| `ss01` | Shows just the next draw. Empty at wall exhaustion. |

The page supplies text and axis values. OpenType shuffles the [same wall](../wall/README.en.md), routes tiles between hands and discard piles, and positions the board. Outside the demo use one unbroken shaping run with extra space above and below the baseline. The board is 10.8 em square. The seed and moves are public, so hidden hands are for replay only.

This experiment covers ordinary draws and discards. It has no autonomous opponents, calls, flowers or win detection. The original specimen and replay editor still handle calls and scoring.

See [Contributing](../../CONTRIBUTING.en.md) to rebuild and verify the experimental fonts.
