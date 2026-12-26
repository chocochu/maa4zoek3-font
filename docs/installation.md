# 麻雀體 · 安裝字體

[English](en/installation.md)

喺電腦或者手機用，下載 [maa4zoek3.ttf](../fonts/maa4zoek3.ttf)。想加落自己嘅網站，就下載 [maa4zoek3.woff2](../fonts/maa4zoek3.woff2)，跟住睇[網頁用法](#web-font)。兩個版本都齊晒三款字款。淨係想試玩，可以直接[喺網頁開枱](../README.md#playground)。

裝好之後，重新開啟文字編輯器，揀 **maa4zoek3** 或者**麻雀體**，字款揀 **Regular**。試吓打下面呢串字，應該會見到三隻牌。

`10k2p3s` → <span class="install-tiles" lang="zh-HK">一萬二筒三索</span>

用緊 Mac？睇吓[邊啲 App 開到枱、有咩限制](#tested-apps)。

## macOS

1. 喺 Finder 連撳兩下 `maa4zoek3.ttf`，再喺[字體簿](https://support.apple.com/zh-hk/guide/font-book/fntbk1000/mac)撳「安裝」。
2. 用「文字編輯」（TextEdit）開 [Styles.rtf](../examples/Styles.rtf)，就見到三款字款。如果你開咗份純文字文件，先揀「格式」→「製作帶格式文字」。

## <a id="tested-apps"></a>邊啲 Mac App 開到枱？

以下七款 App 都試過顯示彩色牌、排牌同計番。開枱就試咗唔同局面，未逐款由頭打到尾。

- **TextEdit 1.21、Pages 14.5**　橫排同四方枱都顯示到。Pages 入面試過接住打指令碰牌。
- **Numbers 14.5**　兩款牌枱都可以放入儲存格。試吓喺 A1 打 `開枱033摸打一萬排牌`，A2 打 `南碰打九筒`。B1 同 B2 揀 Wide，分別輸入 `=A1` 同 `=A1&A2`，就見到牌牆由 82 隻變成 79 隻。匯入試算表嗰陣要用 `maa4zoek3-Wide` 或者 `maa4zoek3-Board`，中間用連字號。
- **備忘錄 4.13**　兩款牌枱都冇咗綠色枱底，但摸牌同碰牌會更新。閂咗再開，格式仲喺度。未試過同步去 iPhone。
- **Obsidian 1.15.1**　用嵌入咗 WOFF2 嘅 CSS 片段，閱讀模式兩款牌枱都顯示到。未試過即時預覽。
- **Cursor 3.36.9**　兩款牌枱都試過，打 `d` 會即刻摸牌。四方枱用 20 px 見到牌，轉做 21 px 就淨返個框。指令上下記得留幾行空白。
- **Zed Preview 1.34**　四方枱嘅對家手牌同牌牆跌咗落枱底。橫排未試過。

**Cursor 四方枱設定**

```json
{
  "editor.fontFamily": "maa4zoek3",
  "editor.fontLigatures": true,
  "editor.fontVariations": "\"MODE\" 1",
  "editor.fontSize": 20,
  "editor.lineHeight": 148,
  "editor.wordWrap": "off"
}
```

喺 macOS 27.3 用 AppKit 測試，將發行包入面嘅字體載入測試程式，逐隻字打 `開枱088423摸打中西食糊埋單` 同 `play088423 d xR wwin b`。橫排同四方枱都食到兩番，存做 RTF 再開，埋單結果一樣。呢個測試用系統嘅排字功能，個別 App 嘅排版可能有出入。

## Windows

1. 喺檔案總管用滑鼠右鍵撳 `maa4zoek3.ttf`，揀「安裝」。
2. 想睇吓裝好未，去[「設定」→「個人化」→「字型」](https://support.microsoft.com/zh-hk/windows/experience/personalization/manage-fonts-in-windows)搵 `maa4zoek3`。

## Linux

1. 如果你嘅系統用 [Fontconfig](https://help.gnome.org/system-admin-guide/fonts-user.html)，將 `maa4zoek3.ttf` 複製去 `~/.local/share/fonts/`。未有呢個資料夾就先建立一個。
2. 如果編輯器仲搵唔到字體，喺終端機執行 `fc-cache ~/.local/share/fonts`，再開過編輯器。

喺全新嘅 Debian 12 環境裝好字體之後，Fontconfig 搵到三款字款。用 LibreOffice Writer 7.4.7.2 喺命令列將 Styles.rtf 匯出做 PDF，佢會轉用另一款字體。直接指定字體名，PDF 就出現黑色方塊。唔建議用呢個方法匯出牌譜。

## <a id="iphone-and-ipad"></a>iPhone 同 iPad

試過喺 iOS 27.3 模擬器嘅 Safari 用網頁麻雀鍵盤。未喺實機裝 TTF 同用原生編輯器打完一鋪。

1. 將 `maa4zoek3.ttf` 儲存到「檔案」。用支援匯入本機字體嘅 app，例如 [iFont](https://getifont.com/)，匯入個檔案，再撳「Install」。
2. 如果個 app 產生咗[設定描述檔](https://support.apple.com/zh-hk/102400)，去「設定」→「已下載描述檔」，確認入面淨係得你想裝嘅字體先至安裝。之後就可以喺支援自訂字體嘅 app 揀麻雀體。

## Android

1. 喺支援匯入字體嘅編輯器打開字體清單，搵「加入字體」或者「匯入」。例如用 [Clip Studio Paint](https://support.clip-studio.com/zh-tw/faq/articles/20210133) 嘅工作室模式，就揀「文字」→「工具屬性」→ 字體名稱 →「從檔案追加字體」。
2. 喺「下載」揀 `maa4zoek3.ttf`，字體就會加到呢個 app 入面。如果冇得匯入，可以直接[喺網頁試打](../README.md#playground)。

## <a id="web-font"></a>網頁用法（WOFF2）

**瀏覽器兼容性。** Linux 嘅 Chromium 158 同 macOS 嘅 Chrome 159 都顯示到牌局。兩邊用無頭模式測試 Chromium 161.0.8219.4，第 033 局都只見牌枱，唔見手牌。遇到呢個情況，可以用另一個瀏覽器開返同一條網址。

將 [maa4zoek3.woff2](../fonts/maa4zoek3.woff2) 同 [maa4zoek3.css](../fonts/maa4zoek3.css) 放喺網站同一個 `fonts/` 資料夾。喺 HTML 嘅 `<head>` 加呢兩行。打開網頁就見到麻雀牌嘅話，先至需要第一行預載字體。

```html
<link rel="preload" href="fonts/maa4zoek3.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="fonts/maa4zoek3.css">
```

喺 `<body>` 揀一行試吓。第一行會出一萬、二筒、三索。之後兩行係同一鋪牌，分別用橫排同四方枱。唔使 JavaScript。

```html
<span class="maa4zoek3">10k2p3s</span>
<div class="maa4zoek3-wide">開枱033摸打一萬排牌</div>
<div class="maa4zoek3-board">開枱033摸打一萬排牌</div>
```

每鋪牌嘅指令要放喺同一個元素入面，唔好換行。英文可以連住打 `play033dx1msort`。想調校牌枱大小就改 `font-size`，闊度係字體大小嘅 12 倍。發佈字體嗰陣記得附埋 [OFL](../licenses/OFL.txt) 同 [M+](../licenses/I.Mahjong-LICENSE.md) 授權文件。

## <a id="checking-the-font"></a>見唔到牌或者牌枱？

- **搵唔到下載咗嘅檔案？** 如果你已經下載成個專案，字體就喺根目錄嘅 `fonts/` 入面。
- **仲係見到 `10k2p3s`？** 先揀成行字，套用麻雀體。如果仲係一串字，試吓用支援 OpenType 字形替換嘅編輯器。
- **個牌枱顯示唔晒？** 成行揀 **Wide** 或者 **Board**，再打 `開枱033摸打一萬`。有啲 app 冇得轉可變字體嘅字款，或者顯示唔到顏色。你可以[喺網頁比較三款字款](../examples/web.html)。
