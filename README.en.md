# 麻雀體 · maa4zoek3

[廣東話](README.md)

Play Hong Kong mahjong in an OpenType font. Type in Cantonese or English to build a hand, count 番 or play against three opponents. Save the line to resume.

[Try it online](https://maa4zoek3.chocology.dev/en.html) · [Desktop TTF](fonts/maa4zoek3.ttf) · [Web WOFF2](fonts/maa4zoek3.woff2) · [Installation](docs/en/installation.md)

[Tile inputs](docs/en/tiles-and-hand-records.md) · [Play a hand](docs/en/playing.md) · [Commands](docs/en/commands.md) · [House rules](docs/en/house-rules.md) · [Scoring](docs/en/scoring.md)

![maa4zoek3 Wide showing South’s 五索 discard with 82 tiles left and the choices 南碰 and 過](docs/maa4zoek3.png)

## Start a game

Choose **Wide** or **Board**. Type `play[HK 42!] d` to deal and draw. The text in brackets is the [seed](docs/en/commands.md#start-a-game). Type a random printable ASCII string for a random deal. Reuse the exact seed to play the same hand again.

**Try a pung.** Type `play[205854] d x1m` or `開枱[205854]摸打一萬`. South discards 五索. Append a move on the same line.

| Move | English | Cantonese |
| --- | --- | --- |
| Pung 五索 and discard 九筒 | `sp x9p` | `南碰打九筒` |
| Pass | `pass` | `過` |
| Keep tiles sorted | `sort` or `o` | `排牌` |
| Undo | `u` | `返去` |

## [Three styles](examples/web.html)

| Style | `MODE` | Use |
| --- | ---: | --- |
| **Regular** | 0 | `10k2p3s` draws 一萬、二筒、三索. A winning 14-tile hand shows patterns and 番. |
| **Wide** | 0.5 | All three opponents sit above your rack. |
| **Board** | 1 | Four seats around a square table, with you at the bottom. |

Apply Wide or Board to the whole line. Allow 12 em of width and turn off wrapping. You can omit spaces between commands. Spaces inside brackets are part of the seed. Your editor needs variable fonts and OpenType shaping. Colour requires COLR support.

## Rules and limits

- **Experimental play.** One 136-tile hand per line. No flowers, dealer rotation, cumulative scores, robbing a kong or liability payments.
- You can declare four sets and discard up to 24 times. [Each opponent can expose one set](docs/en/playing.md#see-the-opponents-call).
- Scores start at 0番 and cap at 13番. Prefix a game with `min3 cap8 roundE` or `三番起糊八番封頂東圈` to [change the rules](docs/en/house-rules.md).

## Embed on a website

Put the [WOFF2](fonts/maa4zoek3.woff2) and [CSS](fonts/maa4zoek3.css) in `fonts/`. Tiles and [full boards](docs/en/installation.md#web-font) work without JavaScript.

```html
<link rel="stylesheet" href="fonts/maa4zoek3.css">
<span class="maa4zoek3">10k2p3s</span>
```

[Build and contribute](CONTRIBUTING.en.md)

## Artwork and credits

The original code is available under [MIT](LICENSE-MIT) or [Apache-2.0](LICENSE-APACHE), at your choice. The fonts and artwork have separate terms.

The 萬子 and 番子 faces adapt [I.Mahjong HK](https://github.com/SyaoranHinata/I.Mahjong/tree/73c507836e6ab30579305257ae3e2a7e1142d066) by 內木一郎, based on Gutenberg Labo’s GL-MahjongTile. © 2013–2020 I.Font Project, [M+ Fonts License](licenses/I.Mahjong-LICENSE.md). We recoloured the rank and 萬 separately and added ivory faces and jade backs.

The circles, bamboo stalks and crested 一索 bird are drawn in [tiles.py](maa4zoek3/tiles.py). References include [Biu Kee’s shop display](https://passiontimes.hk/article/04-28-2019/52609), [張順景 carving 一筒](https://hkfeature.com/artsculture/手雕麻雀師傅張順景/) and [Ko Yun-kan’s bird tile](https://www.scmp.com/news/hong-kong/society/article/3347499/game-over-hong-kong-shop-selling-hand-carved-mahjong-tiles-47-years).

The brush lettering comes from [Yuji Boku](https://github.com/Kinutafontfactory/Yuji). The fonts are distributed under the [SIL Open Font License 1.1](licenses/OFL.txt).
