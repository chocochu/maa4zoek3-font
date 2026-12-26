# 一齊整麻雀體

[English](CONTRIBUTING.en.md)

下載成個專案之後，直接開 [index.html](index.html) 就可以離線玩。想喺文字編輯器試，就先裝 [maa4zoek3.ttf](fonts/maa4zoek3.ttf)，再開 [Styles.rtf](examples/Styles.rtf)。

## 編譯字體同跑測試

用 [uv](https://docs.astral.sh/uv/) 同 Python 3.11 或以上版本。字體測試仲要用 HarfBuzz 嘅 `hb-shape`。macOS 可以用 `brew install harfbuzz` 安裝，Ubuntu 就用 `apt install libharfbuzz-bin`。

```sh
uv run --locked build.py
uv run --locked python -m tests
```

第一次編譯會下載兩款字體。兩款都指定咗 Git 版本，下載完會核對 SHA-256，之後就用返 `.cache/` 入面嘅檔案。改完編譯器，記得一次過重新產生 TTF、網頁用嘅 WOFF2 同[試打區嘅牌名對照表](examples/tiles.js)。

想連「開枱」同「四方城」兩款實驗字體一齊編譯，就用 `uv run --locked build.py --experiments`。測試會用「開枱」核對每隻牌嘅數目。CI 會重新編譯全部字體，檢查產生出嚟嘅檔案有冇更新，再跑字體測試。

要測試瀏覽器入面嘅效果，可以安裝 Chromium，或者將 `CHROMIUM_PATH` 設成現有瀏覽器執行檔嘅路徑。

```sh
uv run --locked --group browser playwright install chromium
uv run --locked --group browser python -m tests.test_typing
```

### 改網頁同文件

[網頁版樣式表](fonts/maa4zoek3.css)同 WOFF2 要放喺同一個資料夾。首頁嘅三款字款示範都用呢份 CSS。改完記得重新編譯網頁，瀏覽器測試會直接試 [WOFF2 教學](docs/installation.md#web-font)入面嘅 HTML。

網頁分成 [HTML 範本](web/home.html)、[樣式](web/style.css)同 [Preact 試打區](web/playground.tsx)。Paraglide JS 負責編譯[廣東話](web/messages/zh-HK.json)同[英文](web/messages/en.json)文案，預設用 `zh-HK`。兩邊嘅訊息名稱要一致。`home_` 開頭嘅文案可以包含可信嘅 HTML。

[廣東話文件](docs/)係預設版本，[英文版](docs/en/)用相同檔名。兩邊嘅章節要用相同嘅連結錨點，轉語言先至搵得返同一節。網頁會直接讀呢幾份文件，唔使另外抄一份。

用 Bun 1.5 編譯。改咗範本、文案、TypeScript、文件、CSS、網頁字體或者牌名對照表，都要重新產生 [index.html](index.html) 並一齊提交。編譯時會按檔案內容更新網址入面嘅版本號，等瀏覽器載入新版字體。

```sh
bun install --frozen-lockfile
bun run i18n
bun fmt
bun check
bun lint
bun run build
```

裝好相依套件或者改完文案，先跑 `bun run i18n`，等 Bun 嘅型別檢查同 lint 用到最新嘅型別。`bun run build` 亦會自動做呢一步。淨係想檢查格式可以用 `bun fmt --check`。編譯完再跑上面嘅瀏覽器測試，直接開網頁就得，唔使起伺服器。

### 核對輪次同嗌牌次序

編譯好字體之後，可以喺專案根目錄揀下面其中一個模型嚟跑。兩個都用 [TLA-Py 嘅 Python 引擎](https://tla-py.com/llms.txt)，再經 HarfBuzz 讀取實際字體排出嚟嘅結果。

```sh
PYTHONPATH=. uv run --locked --python 3.12 --with tla-python==0.8.0 tla-py tests/model_turns.py --engine python --crashes
PYTHONPATH=. uv run --locked --python 3.12 --with tla-python==0.8.0 tla-py tests/model_claims.py --engine python --crashes
```

[輪次模型](tests/model_turns.py)會另外排一幅 136 隻牌嘅牌牆。每打完一個指令，就核對四家嘅手牌、打過嘅牌、開咗嘅牌、牌牆同輪到邊家。如果食唔到糊，嗰隻牌要留喺出牌嗰家嘅牌河。排牌之後行一步再打「返去」，手牌要繼續排好，其餘牌局要同上一步一樣。模型會喺六個新局試東家頭兩次出牌嘅幾種揀法，有得上就試第一個上法。另外十四局會跟指定牌譜打到食糊或者流局，涵蓋每一對對手之間嘅出銃同食糊，仲有兩次可以搶先嗌牌嘅機會。呢批測試用預設規矩。一般測試另外會核對[唔同起糊番數下邊家先食](docs/playing.md#competing-claims)，同埋原本九局每個食糊結局嘅贏家。

[嗌牌模型](tests/model_claims.py)會揀三局，固定第一隻打出嚟嘅牌，逐個試零至三番起糊。每局再試最多四個指令，核對提示、全部 136 隻牌、嗌牌、食糊同埋單，亦會比較「返去」同重新打短一截嘅牌譜。就算牌型啱但唔夠番，食糊失敗都唔可以改變東家嘅手牌。摸咗牌或者開咗一副牌，今次選擇就完結，除非打返去。過一次就放棄嗰隻牌嘅所有叫法。測試結果只涵蓋模型試過嘅局面同指令。

## 改完點驗？

- 改咗輸入方法或者規矩，附上一個短例子，寫明打乜、應該見到乜，再喺 [tests](tests/) 加返測試。
- 改咗版面，兩種語言都要[比較三款字款](index.html#styles)。分別打開橫排同四方枱，未揀選文字之前就要睇到手牌。再試一段長牌譜、一次嗌牌同一副計到番嘅牌。
- 自己玩嘅牌譜請另外儲存。[examples](examples/) 留返畀示範用。想洗過一副牌，可以用 `python3 tools/shuffle.py`，程式會喺目前目錄另存新檔。

## 字體入面點運作？

[tiles.py](maa4zoek3/tiles.py) 畫牌面、打橫放嘅牌同印章。[calls.py](maa4zoek3/calls.py) 負責編譯每個動作要用邊幾隻牌。每開一副牌就鎖住三個位，槓都係佔三個位，但實際用咗四隻牌。[hand.py](maa4zoek3/hand.py) 會用剩低嘅手牌試吓砌唔砌到順子、刻子同一對眼，再另外試一次有冇平糊嘅砌法。計花色、番子同幺九嗰陣，開咗嘅牌都會計埋。

一行牌譜最多重播 24 次出牌。每次出牌都由右邊搵第一隻吻合而又未鎖住嘅牌。重播之前會數起手牌、摸返嚟嘅牌同嗌返嚟嘅牌。指令提到手上已有嘅牌唔會重複計。牌譜編輯器會逐步驗牌，指出邊步出錯。成行牌譜要交畀排字引擎一次過處理。

淨係砌牌或者食人哋打出嚟嘅牌，由零番起計，自摸就由一番起計。每中一個牌型，OpenType 就會換走代表總番數嘅字形。遇到固定番數嘅牌型，就用固定番數取代總和。

預設會顯示手牌、開咗嘅牌、牌型同總番數。網頁會用 OpenType 嘅字款變體，將同一行字分開顯示。

| 字款變體 | 用途 |
| --- | --- |
| `ss01` | 將長手牌分兩行排。 |
| `ss02` | 牌面旁邊淨係留低結果印章，方便量闊度。 |
| `ss03`、`ss04` | 分別顯示開咗嘅牌，同埋手牌連結果。 |
| `ss05`、`ss06` | 前者顯示牌型同總番數，後者淨係顯示總番數。 |
| `ss07`、`ss08` | 前者收埋牌枱底圖，後者用「枱」字單獨畫底圖。 |
| `ss09`、`ss10` | 前者用嚟自由砌牌，後者單獨顯示驗牌提示。 |

[rules.py](maa4zoek3/rules.py) 定義行頭嘅設定。[qualify.py](maa4zoek3/qualify.py) 會試砌手牌，判斷對手夠唔夠番食糊、幾時要出提示同過咗之後點處理。改牌型番數嗰陣，記得同步更新一至三番起糊嘅判斷同最後計番嘅規則。

[compiler.py](maa4zoek3/compiler.py) 負責將規則接駁到兩套玩法。原本九局由 [game.py](maa4zoek3/game.py) 喺編譯時預先計好各種走法。其他局號同設咗起糊番數嘅牌局，就由 [runtime.py](maa4zoek3/runtime.py) 產生規則，排字嗰陣先派牌同重播。

[styles.py](maa4zoek3/styles.py) 最後加上三款字款。`MODE` 軸透過 MVAR 改行高。Wide 會換成橫排用嘅圖案，再調整定位點。三款字款共用同一套指令同牌局狀態。

## 授權

原創程式碼可以揀用 [MIT](LICENSE-MIT) 或者 [Apache-2.0](LICENSE-APACHE)。字體同衍生圖案另有[出處同授權條款](README.md#artwork-and-credits)。加入新圖案時，請附上來源同使用條款。
