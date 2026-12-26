# 麻雀體 · 安裝字體

[English](en/installation.md)

下載同安裝 [maa4zoek3.ttf](../fonts/maa4zoek3.ttf)。重開編輯器，揀 **麻雀體**（**maa4zoek3**）嘅 **Regular**，打下面七個字就會見到三隻牌。

`10k2p3s` → <span class="install-tiles" lang="zh-HK">一萬二筒三索</span>

## macOS

連按兩下 `maa4zoek3.ttf`，再撳「安裝」。

## Windows

喺 `maa4zoek3.ttf` 撳滑鼠右鍵，揀「安裝」。

## Linux

將 `maa4zoek3.ttf` 複製去 `~/.local/share/fonts/`，未有就先建立資料夾。

## <a id="web-font"></a>網頁用法（WOFF2）

將 [maa4zoek3.woff2](../fonts/maa4zoek3.woff2) 同 [maa4zoek3.css](../fonts/maa4zoek3.css) 放入網站嘅 `fonts/`，喺 `<head>` 引入樣式表。

```html
<link rel="stylesheet" href="fonts/maa4zoek3.css">
```

喺 `<body>` 揀一行試。

```html
<span class="maa4zoek3">10k2p3s</span>
<div class="maa4zoek3-wide">開枱[852]摸</div>
<div class="maa4zoek3-board">開枱[852]摸</div>
```

發佈字體時，請附上 [OFL](../licenses/OFL.txt) 同 [M+](../licenses/I.Mahjong-LICENSE.md) 授權聲明。
