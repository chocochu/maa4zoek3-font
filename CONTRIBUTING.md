# 一齊整麻雀體

[English](CONTRIBUTING.en.md)

試字體可以直接裝 [maa4zoek3.ttf](fonts/maa4zoek3.ttf)。改網頁就跑 `bun install --frozen-lockfile` 同 `bun dev`。想睇正式版就跑 `bun run build:web` 同 `bun run preview`。

## 編譯字體同跑測試

喺專案根目錄用 [Bun](https://bun.sh/) 1.5 跑指令。打 `bun run` 就可以睇晒所有指令。淨係改網頁，裝 Bun 就夠。要跑 Python 程式，就要裝埋 [uv](https://docs.astral.sh/uv/)。uv 會按鎖定版本安裝相依套件，跑 TLA-Py 模型嗰陣會用 Python 3.12。字體編譯器支援 Python 3.11 或以上版本。

字體測試同模型都要用 HarfBuzz 嘅 `hb-shape`。macOS 可以用 `brew install harfbuzz` 安裝，Ubuntu 就用 `apt install libharfbuzz-bin`。

```sh
bun install --frozen-lockfile
bun run build
bun run check
bun run test
```

- `bun run build` 先跑 `build:fonts`，再跑 `build:web`，等網頁用到最新嘅字體同牌名對照表。
- `bun run check` 先產生翻譯用嘅型別，再跑 `bun fmt --check`、`bun check` 同 `bun lint`。想直接改好格式就用 `bun fmt`。
- `bun run test` 會跑網頁指令測試、字體測試同六個模型。想分開跑，可以用 `bun run test:web`、`bun run test:fonts` 或者 `bun run test:models`。

### 自動產生嘅檔案

第一次編譯字體會下載兩款指定咗 Git 版本嘅字體。下載完會核對 SHA-256，之後就用返 `.cache/` 入面嘅檔案。

- `bun run build:fonts` 會喺 `fonts/` 產生公開下載嘅 TTF 同 WOFF2。[vocabulary.py](maa4zoek3/vocabulary.py) 定義牌名同指令，亦會寫入[網頁詞表](web/src/tiles.ts)同[離線示範用嘅程式](examples/tiles.js)。要改就改編譯器，重新產生檔案再一齊 commit。CI 會重新編譯，檢查有冇差異。
- `bun run build:experiments` 會喺本機編譯[開枱](experiments/wall/README.md)同[四方城](experiments/table/README.md)。呢四個字體檔唔會放入 Git 或者網頁。跑字體測試同模型嗰陣，缺少或者過咗期嘅示範字體會自動編譯，方便用「開枱」獨立核對每隻牌嘅數目。
- 喺 [pyproject.toml](pyproject.toml) 設定發佈版本。字體版本小數點後面第一位係次版本，跟住兩位係修訂號，所以 1.0.0 會寫成 1.000。

### 改網頁同文件

[網頁版樣式表](fonts/maa4zoek3.css)同 WOFF2 要放喺同一個資料夾。首頁嘅三款字款示範都用呢份 CSS。

瀏覽器會喺 [HTML 外框](web/index.html) 入面載入 [Preact 首頁](web/src/App.tsx)。想改[試打區](web/src/Playground.tsx)、[手冊導覽](web/src/Guides.tsx)或者[樣式](web/src/style.css)，就改相應嘅檔案。Paraglide JS 負責編譯[廣東話](web/messages/zh-HK.json)同[英文](web/messages/en.json)文案，預設用 `zh-HK`。兩邊嘅訊息名稱要一致。只有支援格式嘅段落先可以用可信嘅行內 HTML。

[廣東話文件](docs/)係預設版本，[英文版](docs/en/)用相同檔名。兩邊嘅章節要用相同嘅連結錨點，轉語言先至搵得返同一節。網頁會直接讀呢幾份文件，唔使另外抄一份。

喺專案根目錄跑 `bun dev`。Vite 會載入[入口檔](web/src/main.tsx)，改完元件或者樣式，網頁就會自動更新。[鍵盤](web/src/Keyboard.tsx)同[手冊嘅輸入提示](web/src/Keybind.tsx)都用[同一套規則](web/src/inputs.ts)讀牌名同指令。

用 `bun run build:web` 編譯網站，再用 `bun run preview` 喺本機預覽。將 `web/dist/` 入面嘅檔案全部放上靜態網站就用得。Git 會略過呢個自動產生嘅資料夾。

網站同 GitHub 網址喺 [site.ts](web/site.ts) 改。[discovery.ts](web/discovery.ts) 會產生廣東話同英文首頁、搜尋同分享資料、`llms.txt` 文件索引同 `llms-full.txt` 全文。分享圖同網站圖示放喺 [web/public/](web/public/)。

網站、字體或者手冊有改動，推上 `main` 之後，Vercel 就會按 [vercel.json](vercel.json) 嘅設定更新 [maa4zoek3.chocology.dev](https://maa4zoek3.chocology.dev/)。Vercel、本機預覽同 `web/dist/_headers` 都只會將檔名有雜湊值嘅預載 WOFF2 快取一年。HTML 同固定下載網址會重新驗證。

CI 會編譯兩個語言版本，核對訊息鍵同預留位。六個 TLA-Py 模型會分開跑。

### 發佈 GitHub Release

喺本機跑 `bun run release`，就會用目前嘅 commit 喺 `dist/` 打包桌面版、源碼同網頁版三個 ZIP。程式會喺每個 ZIP 嘅註解寫低 commit ID，再逐個檔案核對。

準備發佈嗰陣，先將測試好嘅 commit 推上 `main`，再推一個新 tag。個名係 `v` 加 [pyproject.toml](pyproject.toml) 入面嘅版本號，例如 `v1.0.0`。字體、網站同六個模型都通過測試之後，[GitHub Actions](.github/workflows/check.yml) 會核對 tag 同三個 ZIP 嘅 commit ID，自動發佈同附上更新紀錄。

### 核對牌局模型

編譯好字體之後，喺專案根目錄跑 `bun run test:models` 就可以一次過驗晒六個模型，亦可以揀下面其中一個嚟跑。[TLA-Py 嘅 Python 引擎](https://tla-py.com/llms.txt) 會逐步試模型容許嘅走法，再用 HarfBuzz 排字，對照字體實際顯示嘅結果。

本機同 CI 都用 `bun run test:models --list` 搵模型。加咗 `tests/model_NAME.py`，記得喺 [package.json](package.json) 加埋對應嘅 `test:NAME` 指令。

| 指令 | 驗啲乜 |
| --- | --- |
| [`bun run test:turns`](tests/model_turns.py) | 另外排一幅 136 隻嘅牌牆，逐步核對四家嘅手牌、牌河、開咗嘅副、輪次、牌牆餘數、對手番數、打錯指令同返去。十四局會試東家頭兩次出牌嘅唔同揀法，另外十四局跟指定牌譜打到食糊或者流局。 |
| [`bun run test:claims`](tests/model_claims.py) | 揀三局，固定第一隻打出嚟嘅牌，由零至三番起糊逐個試。每次最多試四個指令，核對提示、嗌牌、過、嗌錯牌、埋單同返去。 |
| [`bun run test:interruptions`](tests/model_interruptions.py) | 十一個局面各試四種起糊番數。核對幾家叫同一隻糊、食糊先過開副、槓先過上、跳位、兜個圈又到同一家、海底、提早埋單同返去。 |
| [`bun run test:scoring`](tests/model_scoring.py) | 用另一套方法逐副拆牌，核對二十一副手牌嘅印同總番數。試唔同食糊方法同七組設定，包括門風、圈風、起糊番數同封頂。 |
| [`bun run test:settlement`](tests/model_settlement.py) | 直接讀埋單字形嘅顏色圖層，核對四家輸贏。贏家同付款人有十六種配搭，每種由零至十三番逐個試，另加流局。再重播十一鋪，睇埋單有冇揀錯張單、改動牌局，亦會試返去。 |
| [`bun run test:rules`](tests/model_rules.py) | 四種起糊番數、十一種封頂、五種圈風設定，共 220 個組合。核對中英文指令、起手牌、摸晒成幅牌牆之後嘅手牌同牌河、連環嗌牌，同埋圈風夠唔夠番食糊。 |

輪次模型會喺六局揀定嘅局面，試晒東家摸牌或者開副之後每一款可以打嘅牌，其他局面就揀部分出牌方法。試吓打 `開枱[0015083]摸打四萬`，南家有得上，但北家槓咗先。再打 `北碰` 就可以碰北家打出嚟嘅東。碰錯咗人，成張枱應該只係多咗個「錯」字。模型會逐隻牌對，連對手嘅暗牌、牌牆剩低幾多隻同出牌提示都會核對，再驗埋「返去」係咪還原晒。測試通過只代表模型試過嘅局面同走法符合預期。

## 改完點驗？

- 改咗輸入方法或者規矩，附上一個短例子，寫明打乜、應該見到乜，再喺 [tests](tests/) 加返測試。
- 改咗版面，喺試打網頁用兩種語言比較三款字款。分別打開橫排同四方枱，未揀選文字之前就要睇到手牌。再試一段長牌譜、一次嗌牌同一副計到番嘅牌。
- 自己玩嘅牌譜請另外儲存。[examples](examples/) 留返畀示範用。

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

[compiler.py](maa4zoek3/compiler.py) 將計番同牌局接埋。[牌局編譯器](maa4zoek3/runtime/)（[字形同排字次序](docs/compiler.md)） 產生 OpenType 規則，排字嗰陣派牌同重播。[game.py](maa4zoek3/game.py) 決定對手幾時嗌牌。每次有人嗌牌，都要重新計過跟住邊家摸邊隻，先可以再嗌。每個對手最多開一副，所以最多重計三次。

[styles.py](maa4zoek3/styles.py) 最後加上三款字款。`MODE` 軸透過 MVAR 改行高。Wide 會換成橫排用嘅圖案，再調整定位點。三款字款共用同一套指令同牌局狀態。

## 授權

原創程式碼可以揀用 [MIT](LICENSE-MIT) 或者 [Apache-2.0](LICENSE-APACHE)。字體同衍生圖案另有[出處同授權條款](README.md#artwork-and-credits)。加入新圖案時，請附上來源同使用條款。
