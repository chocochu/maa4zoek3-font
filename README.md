# 麻雀體 · maa4zoek3

[English](README.en.md)

**打幾隻字，就開得枱。** 喺文字編輯器打 `一萬`，你會見到一隻麻雀。打 `開枱033摸打一萬`，你就坐咗喺東位，等緊你揀碰唔碰南家嗰隻五索。

派牌、三家對手點打、食糊同計番，全部喺呢款 OpenType 字體入面搞掂。你打嗰行字就係牌譜，儲低佢，下次就可以接住玩。

[安裝版 TTF](fonts/maa4zoek3.ttf) · [網頁版 WOFF2](fonts/maa4zoek3.woff2) · [安裝教學](docs/installation.md) · [指令同牌名對照表](docs/commands.md) · [開枱玩法](docs/playing.md) · [牌型同番數](docs/scoring.md)

![麻雀體橫排示範。南家打咗五索，牌牆仲有 82 隻。你可以揀「南碰」或者「過」。](docs/maa4zoek3.png)

## 第一鋪點打？

想即刻試？[開試打網頁](#playground)，撳「開枱」就玩得，唔使裝字體。想喺文字編輯器玩，就先[裝好字體](docs/installation.md)，再開 [Styles.rtf](examples/Styles.rtf)，或者開份富文字文件，揀 **maa4zoek3 → Wide**，用 36 點字試吓。

喺空白一行打 `開枱033摸打一萬`。你摸咗一隻牌，打咗一萬。輪到南家，佢打咗五索。你手上有兩隻五索，碰唔碰？

| 想點做 | 喺行尾加 | 英文簡寫 |
| --- | --- | --- |
| 碰五索，再打九筒 | `南碰打九筒` | `sp x9p` |
| 唔碰，睇吓西家同北家打乜 | `過` | `pass` |
| 整理手牌，之後摸到嘅牌都自動排好 | `排牌` | `sort` 或者 `o` |
| 行返上一步 | `返去` | `u` |

一路喺同一行加指令就得。鍾意打英文，可以由 `play033 d x1m` 開始。打到一半想停，儲做 RTF 就可以連字款一齊留低。

**想抽一鋪？** 開 [Shuffled.rtf](examples/Shuffled.rtf)，喺 24 隻冚埋嘅牌入面揀一隻，撳佢右邊，再打 `開枱` 或者 `play`。每隻牌都收埋咗一個唔同嘅局號。

## 一款字體，三種排法

[比較三款字款](examples/web.html)。砌牌用 Regular，開枱就成行揀 Wide 或者 Board。中途轉字款，牌局都會保留。

| 字款 | `MODE` | 會見到乜？ |
| --- | ---: | --- |
| **Regular** | 0 | 打 `10k2p3s` 就有一萬、二筒、三索。砌齊十四隻會自動驗牌，食得糊就會出埋牌型同番數。 |
| **Wide**（橫排） | 0.5 | 三家對手排喺你手牌上面，金色刻度顯示牌牆仲有幾多隻。 |
| **Board**（四方枱） | 1 | 四家圍枱坐。你坐下面，右邊係南家，對面係西家，左邊係北家。 |

砌牌都可以排牌。試吓打 `中三索二筒一萬排牌` 或者 `R 3s 2p 1m sort`，就會見到一萬、二筒、三索、中。上咗、碰咗、槓咗嘅牌會留喺原位。刪走 `排牌` 就會變返原本嘅次序。

**牌枱顯示唔晒？** 開枱指令會派牌，預留幾多行高就由編輯器跟字款決定。成行用同一款字，預留大約字體大小 12 倍嘅闊度，唔好自動換行。英文指令畀空格隔開咗，可以試吓連住打 `play033dx1m`。編輯器要支援可變字體同 OpenType 字形替換，睇彩色牌仲要支援 COLR。

## 加落自己嘅網站

將 [WOFF2](fonts/maa4zoek3.woff2) 同 [CSS](fonts/maa4zoek3.css) 放埋喺 `fonts/`，加呢兩行就可以出牌，唔使 JavaScript。

```html
<link rel="stylesheet" href="fonts/maa4zoek3.css">
<span class="maa4zoek3">10k2p3s</span>
```

想成張牌枱放上網頁？睇[橫排同四方枱嘅 HTML 例子](docs/installation.md#web-font)。

## <a id="playground"></a>喺網頁試打

裝好 [Bun](https://bun.sh/) 之後，喺專案根目錄打以下兩行，再開 Vite 顯示嘅本機網址。

```sh
bun install --frozen-lockfile
bun dev
```

想整個獨立網站，跑 `bun run build:web`，成個網站就喺 `web/dist/`。用 `bun run preview` 可以喺本機預覽編譯好嘅版本。

跟住「第一鋪點打？」試打，撳「四方枱」就會轉做橫排，再撳「橫排」就轉返去。撳「排牌」會自動加指令，再撳一次就會刪走。試打網頁要開 JavaScript。冇開嘅話，可以直接睇[字款示範](examples/web.html)同[指令手冊](docs/commands.md)。

- [打邊隻？](examples/play.html)　試玩三條棄牌題，睇吓打邊隻可以叫多幾飛。
- [牌譜重溫](examples/record.html)　逐步睇返一副牌，試吓改打第二隻，比較番數。
- [四方城](experiments/table/README.md) 同[開枱](experiments/wall/README.md)　兩款獨立嘅實驗字體，可以轉位睇牌同拆開牌牆睇派牌次序。

## 跟邊套規矩？

**開枱仲係實驗玩法。** 一行打一鋪，136 隻牌，唔打花，唔輪莊，唔會跨局計分。暫時冇搶槓同包牌。喺空白文件打 `開枱` 要加三位或者六位數字，開頭嘅零都要打。

試吓 `開枱698983摸打二萬`，南家上二萬，北家碰白，西家再碰西。每個對手最多開一副，你最多開四副、出牌 24 次。邊家贏或者流局都可以打 `埋單` 睇輸贏。詳情睇[對手點樣嗌牌](docs/playing.md#see-the-opponents-call)。

預設零番起糊、十三番封頂。開咗枱，自己門風嘅刻子或者槓加一番。自己砌牌就要指定座位先有門風。詳情睇[牌型同番數](docs/scoring.md)。

想改規矩，試吓 `三番起糊八番封頂東圈開枱033` 或者 `min3 cap8 roundE play033`。[起糊番數](docs/commands.md#house-rules)四家都要跟。

## 一齊整麻雀體

喺專案根目錄打 `bun run` 就可以睇晒所有指令。想自己編譯字體、改網頁或者跑測試，可以睇[開發指南](CONTRIBUTING.md)。原創程式碼可以揀用 [MIT](LICENSE-MIT) 或者 [Apache-2.0](LICENSE-APACHE) 授權。字體同圖案另有授權條款。

## <a id="artwork-and-credits"></a>字款、牌面同鳴謝

萬子同番子嘅牌面改自內木一郎嘅 [I.Mahjong HK](https://github.com/SyaoranHinata/I.Mahjong/tree/73c507836e6ab30579305257ae3e2a7e1142d066)，原作以 Gutenberg Labo 嘅 GL-MahjongTile 為基礎。© 2013–2020 I.Font Project，採用 [M+ Fonts License](licenses/I.Mahjong-LICENSE.md)。麻雀體將數字同「萬」字分開上色，再換上象牙色牌面同翡翠綠牌背。

筒子、索子同一索嗰隻雀都係喺 [tiles.py](maa4zoek3/tiles.py) 畫出嚟。參考咗[標記嘅舖面陳列](https://passiontimes.hk/article/04-28-2019/52609)、[張順景師傅雕一筒](https://hkfeature.com/artsculture/手雕麻雀師傅張順景/)同 [Ko Yun-kan 師傅嘅一索](https://www.scmp.com/news/hong-kong/society/article/3347499/game-over-hong-kong-shop-selling-hand-carved-mahjong-tiles-47-years)。

毛筆字出自 [Yuji Boku](https://github.com/Kinutafontfactory/Yuji)。字體採用 [SIL Open Font License 1.1](licenses/OFL.txt)。
