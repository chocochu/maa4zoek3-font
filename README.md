# 麻雀體 · maa4zoek3

[English](README.en.md)

**打幾隻字，就開得枱。** 用廣東話或者英文同三家對手打麻雀。派牌同計番都由 OpenType 字體搞掂。儲低嗰行字就可以續局。

[即場試打](https://maa4zoek3.chocology.dev/) · [安裝版 TTF](fonts/maa4zoek3.ttf) · [網頁版 WOFF2](fonts/maa4zoek3.woff2) · [安裝教學](docs/installation.md)

[牌名對照表](docs/tiles-and-hand-records.md) · [開枱玩法](docs/playing.md) · [指令同提示](docs/commands.md) · [自訂規矩](docs/house-rules.md) · [牌型同番數](docs/scoring.md)

![麻雀體橫排示範。南家打咗五索，牌牆仲有 82 隻。你可以揀「南碰」或者「過」。](docs/maa4zoek3.png)

## 開枱

成行揀 **Wide** 或者 **Board**，打 `開枱[12345]摸` 就會派牌同摸牌。方括號入面嗰串字就係[種子](docs/commands.md#start-a-game)。隨手打一串可打印嘅 ASCII 字元就可以隨機開一鋪，用返同一個種子就派返同一鋪。

**試吓碰牌。** 打 `開枱[205854]摸打一萬` 或者 `play[205854] d x1m`，南家就會打五索。喺行尾加指令繼續。

| 想點做 | 廣東話 | 英文 |
| --- | --- | --- |
| 碰五索，再打九筒 | `南碰打九筒` | `sp x9p` |
| 唔碰 | `過` | `pass` |
| 自動排牌 | `排牌` | `sort` 或者 `o` |
| 行返上一步 | `返去` | `u` |

## [三款字款](examples/web.html)

| 字款 | `MODE` | 用法 |
| --- | ---: | --- |
| **Regular** | 0 | 打 `10k2p3s` 出一萬、二筒、三索。砌齊十四隻自動驗牌同計番。 |
| **Wide**（橫排） | 0.5 | 三家對手排喺你手牌上面。 |
| **Board**（四方枱） | 1 | 四家圍枱坐，你坐下面。 |

開枱用 Wide 或者 Board，成行預留 12 em 闊，唔好換行。英文指令之間可以唔留空格，方括號入面嘅空格就係種子一部分。編輯器要支援可變字體同 OpenType 字形替換，彩色牌要有 COLR 支援。

## 規矩同限制

- **實驗玩法**。一行一鋪，136 隻牌，唔打花、唔輪莊、唔跨局計分。暫時冇搶槓同包牌。
- 你最多開四副、出牌 24 次，每個對手最多開一副。[睇對手點嗌牌](docs/playing.md#see-the-opponents-call)。
- 預設零番起糊、十三番封頂。喺開枱指令前面加 `三番起糊八番封頂東圈` 或者 `min3 cap8 roundE` 就可以[改規矩](docs/house-rules.md)。

## 加落網站

將 [WOFF2](fonts/maa4zoek3.woff2) 同 [CSS](fonts/maa4zoek3.css) 放喺 `fonts/`。出牌唔使 JavaScript。[睇完整牌枱例子](docs/installation.md#web-font)。

```html
<link rel="stylesheet" href="fonts/maa4zoek3.css">
<span class="maa4zoek3">10k2p3s</span>
```

[編譯同開發指南](CONTRIBUTING.md)

## <a id="artwork-and-credits"></a>授權同鳴謝

原創程式碼可揀用 [MIT](LICENSE-MIT) 或者 [Apache-2.0](LICENSE-APACHE)。字體同牌面另有授權。

萬子同番子嘅牌面改自內木一郎嘅 [I.Mahjong HK](https://github.com/SyaoranHinata/I.Mahjong/tree/73c507836e6ab30579305257ae3e2a7e1142d066)，原作以 Gutenberg Labo 嘅 GL-MahjongTile 為基礎。© 2013–2020 I.Font Project，採用 [M+ Fonts License](licenses/I.Mahjong-LICENSE.md)。數字同「萬」字分開上色，換上象牙色牌面同翡翠綠牌背。

筒子、索子同一索嗰隻雀都係喺 [tiles.py](maa4zoek3/tiles.py) 畫出嚟。參考咗[標記嘅舖面陳列](https://passiontimes.hk/article/04-28-2019/52609)、[張順景師傅雕一筒](https://hkfeature.com/artsculture/手雕麻雀師傅張順景/)同 [Ko Yun-kan 師傅嘅一索](https://www.scmp.com/news/hong-kong/society/article/3347499/game-over-hong-kong-shop-selling-hand-carved-mahjong-tiles-47-years)。

毛筆字出自 [Yuji Boku](https://github.com/Kinutafontfactory/Yuji)。字體採用 [SIL Open Font License 1.1](licenses/OFL.txt)。
