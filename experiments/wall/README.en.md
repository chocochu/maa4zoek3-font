# 開枱 · maa4zoek3 Wall

[廣東話](README.md)

Run `bun run build:experiments` at the repository root to create the local TTF and WOFF2.

Open [index.html](index.html) in Chrome or set a single, unbroken line of text in maa4zoek3 Wall (`maa4zoek3Wall.ttf`). Use three or six digits, including leading zeroes. Changing a digit changes the deal. Copying the record preserves it.

| Text | Result |
| --- | --- |
| `開枱852` | Deal 13 tiles. `開局八五二` works too. |
| `開枱852摸打東摸` | Draw the 14th tile, discard 東 and draw 白. |
| `開枱133摸暗槓五萬摸` | Declare a concealed kong and take 二索 from the back. |
| `開枱133摸暗槓五萬摸打二索摸` | Discard the supplement and draw 北 from the front. |
| `開牌133` | Reveal all 136 tiles in wall order. |
| `試牌133摸補摸` | Inspect the first, last and second tiles. The 137th request shows 錯. |

The font maps each digit to one of ten fixed permutations for that digit position. OpenType composes them right to left, then converts physical IDs 0–135 into 34 faces. Front and back requests share an exhaustion counter. The demo uses the same shaped line for every strip of the wall and measures candidate records to offer discards. Its buttons write plain text.

This is a solo, flowerless wall. It tracks a player's own draws and kong supplements. It does not simulate opponents' draws or remove tiles introduced by externally typed claims. Use the inspector for the entire wall and the game record for up to 24 discards. The seed is public and the deal is reproducible.

See [Contributing](../../CONTRIBUTING.en.md) to rebuild and verify the experimental fonts. The [artwork credits and licenses](../../README.en.md#artwork-and-credits) apply.
