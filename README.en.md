# 麻雀體 · maa4zoek3

[廣東話](README.md)

A Hong Kong mahjong game inside an OpenType font. Type Cantonese or English to draw tiles, score a hand or play against three opponents. Your save file is the text you typed.

[Desktop TTF](fonts/maa4zoek3.ttf) · [Web WOFF2](fonts/maa4zoek3.woff2) · [Installation](docs/en/installation.md) · [Commands and tile names](docs/en/commands.md) · [Playing guide](docs/en/playing.md) · [Scoring](docs/en/scoring.md)

![maa4zoek3 Wide showing South’s 五索 discard with 82 tiles left and the choices 南碰 and 過](docs/maa4zoek3.png)

## Play your first hand

1. [Install maa4zoek3 on your device](docs/en/installation.md). In a rich text editor, choose **maa4zoek3 → Wide** at about 36 pt. You can also open [Styles.rtf](examples/Styles.rtf) with the styles already selected.
2. Type `開枱033摸打一萬` or `play033 d x1m` on one line. You’re East. South just discarded 五索.
3. Append `南碰` or `sp` to claim it, then `打九筒` or `x9p` to discard 九筒. To pass instead, append `過` or `pass`.
4. Save as rich text to keep the layout. Editing the record replays the hand. Append `返去` or `u` to undo a move.

For a surprise hand, open [Shuffled.rtf](examples/Shuffled.rtf), click just to the right of a face-down tile and type `開枱` or `play`. Each of the 24 tiles stores a different seed.

**Keep your hand sorted.** Append `排牌` or `sort` to a hand or game. Try `中三索二筒一萬排牌` or `R 3s 2p 1m sort` to see 一萬、二筒、三索、中. In a game, `o` works too. New draws slot into place and declared sets stay put. Remove the command to see the original order again.

## Three styles, one font

[Compare all three styles](examples/web.html) in the browser. Try sorting four tiles in Regular, then open the same deal in Wide or Board and play from South’s discard.

| Style | `MODE` | Try it |
| --- | ---: | --- |
| **Regular** | 0 | `10k2p3s` draws 一萬、二筒、三索. Type a winning 14-tile hand for patterns and 番. |
| **Wide** | 0.5 | All three opponents sit above your rack. |
| **Board** | 1 | The four players sit around a square table. |

The opening command starts the game. Your editor controls the space around it. Apply Wide or Board to the **whole line** to avoid clipping. Switch styles mid-hand without changing the moves. Choose Regular for normal spacing again. For older games, see the [replay compatibility notes](docs/en/playing.md).

Use an app that supports variable fonts and OpenType layout. Allow about 12 em of width and keep the record unwrapped in one font and style. If spaces split the game, try `play033dx1m`. Colour depends on COLR support.

## Embed on your website

Put the [WOFF2](fonts/maa4zoek3.woff2) and [stylesheet](fonts/maa4zoek3.css) together in `fonts/`. These two lines render three tiles without JavaScript.

```html
<link rel="stylesheet" href="fonts/maa4zoek3.css">
<span class="maa4zoek3">10k2p3s</span>
```

See the [Wide and Board examples](docs/en/installation.md#web-font) to embed a full game.

## <a id="playground"></a>Run the playground

From the project root, run these commands with [Bun](https://bun.sh/) and open the local URL Vite prints.

```sh
bun install --frozen-lockfile
bun dev
```

Use `bun run build:web` to create a standalone static site in `web/dist/`. Run `bun run preview` to serve that build locally.

The page opens in Cantonese. Select **English** in the header, then **Play**. The walkthrough loads each move into the playground. Select **Board** to switch to Wide and **Wide** to switch back without losing your moves. **Sort** toggles the sorting command in the input. The interactive page uses JavaScript. With scripts disabled, open the [standalone style samples](examples/web.html) and [command reference](docs/en/commands.md).

- [打邊隻？](examples/play.html) · Find winning draws in three discard puzzles.
- [牌譜重溫](examples/record.html) · Replay a hand, change a discard and compare scores.
- [四方城](experiments/table/README.en.md) and [開枱](experiments/wall/README.en.md) · Separate experiments with replay controls and shuffled walls.

## Rules and limits

**Play is experimental.** Each line plays one 136-tile hand without flowers, dealer rotation or cumulative scores. Robbing a kong and liability payments are unsupported. On a blank line, use three or six digits after `開枱` or `play`.

Try `play698983 d x2m` to see South chow, North pung and West pung in one turn. Each opponent can expose one set. You can declare four sets and discard up to 24 times. Type `b` after any win or draw for all four balances. See [how opponents call](docs/en/playing.md#see-the-opponents-call).

By default, scores range from 0 to 13番. A set of your seat wind adds 1番 in a game. Standalone hands have no assigned seat by default. The [house rules](docs/en/scoring.md) explain which patterns count.

Try `三番起糊八番封頂東圈開枱033` or `min3 cap8 roundE play033`. The [rule prefixes](docs/en/commands.md#house-rules) set a 3番 minimum, an 8番 cap and East as the prevailing wind.

## Contributing

Run `bun run` to list project tasks. See [Contributing](CONTRIBUTING.en.md) for the build, tests and a map of the compiler. The original code is dual-licensed under [MIT](LICENSE-MIT) **or** [Apache-2.0](LICENSE-APACHE), at your choice. The fonts have separate terms.

## Artwork and credits

The 萬子 and 番子 faces adapt [I.Mahjong HK](https://github.com/SyaoranHinata/I.Mahjong/tree/73c507836e6ab30579305257ae3e2a7e1142d066) by 內木一郎, based on Gutenberg Labo’s GL-MahjongTile. © 2013–2020 I.Font Project, [M+ Fonts License](licenses/I.Mahjong-LICENSE.md). maa4zoek3 separates the rank and 萬 for two-colour engraving and replaces the original frames with ivory faces and jade backs.

The circles, bamboo stalks and crested 一索 bird are drawn in [tiles.py](maa4zoek3/tiles.py). References include [Biu Kee’s shop display](https://passiontimes.hk/article/04-28-2019/52609), [張順景 carving 一筒](https://hkfeature.com/artsculture/手雕麻雀師傅張順景/) and [Ko Yun-kan’s bird tile](https://www.scmp.com/news/hong-kong/society/article/3347499/game-over-hong-kong-shop-selling-hand-carved-mahjong-tiles-47-years).

The brush lettering comes from [Yuji Boku](https://github.com/Kinutafontfactory/Yuji). The fonts are distributed under the [SIL Open Font License 1.1](licenses/OFL.txt).
