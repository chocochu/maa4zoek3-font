# 麻雀體 · Install the font

[廣東話](../installation.md)

Download [maa4zoek3.ttf](../../fonts/maa4zoek3.ttf) for your device or [maa4zoek3.woff2](../../fonts/maa4zoek3.woff2) for [your website](#web-font). Both include all three styles. You can also [play in the browser](../../README.en.md#playground) without installing anything.

After installation, reopen your editor. Select **maa4zoek3** or **麻雀體**, choose **Regular** and type the code below. You should see three tiles.

`10k2p3s` → <span class="install-tiles" lang="zh-HK">一萬二筒三索</span>

On a Mac? Check [tested apps and known limitations](#tested-apps).

## macOS

1. In Finder, double-click `maa4zoek3.ttf` and click **Install** in [Font Book](https://support.apple.com/guide/font-book/install-and-validate-fonts-fntbk1000/mac).
2. In TextEdit, open [Styles.rtf](../../examples/Styles.rtf) to see all three styles. If you start with a plain text document, choose **Format → Make Rich Text** first.

## <a id="tested-apps"></a>Which Mac apps can show a game?

All seven apps displayed colour tiles, sorted hands and scores. The tests covered specific moves and layouts. Full hands haven’t been verified in every app.

- **TextEdit 1.21 and Pages 14.5** displayed both Wide and Board. In Pages, typing a pung updated the hand.
- **Numbers 14.5** displayed both layouts in cells. Put `開枱033摸打一萬排牌` in A1 and `南碰打九筒` in A2. Format B1 and B2 as Wide and enter `=A1` and `=A1&A2` respectively. The wall drops from 82 to 79 tiles. For spreadsheet imports, use the hyphenated names `maa4zoek3-Wide` or `maa4zoek3-Board`.
- **Apple Notes 4.13** updated the hand after a pung and a draw. Both layouts lost the green background. Formatting survived reopening on the Mac. Syncing to iPhone is untested.
- **Obsidian 1.15.1** displayed both layouts in Reading view with a CSS snippet containing the embedded WOFF2. Live Preview is untested.
- **Cursor 3.36.9** displayed both layouts and updated the hand when we typed `d`. Board worked at 20 px. At 21 px only the frame appeared. Leave blank lines around the command.
- **Zed Preview 1.34** placed opponents’ tiles and walls below the Board frame. Wide is untested.

**Tested Cursor settings for Board**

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

On macOS 27.3, an AppKit test loaded the packaged font for one process and played `play088423 d xR wwin b` and `開枱088423摸打中西食糊埋單` one character at a time. Both Wide and Board showed the two-faan win and the same settlement after saving and reopening RTF. This checks the native text system. Individual editors may lay out the record differently.

## Windows

1. In File Explorer, right-click `maa4zoek3.ttf` and select **Install**.
2. To check the installation, go to [Settings → Personalization → Fonts](https://support.microsoft.com/en-us/windows/experience/personalization/manage-fonts-in-windows) and search for `maa4zoek3`.

## Linux

1. On systems that use [Fontconfig](https://help.gnome.org/system-admin-guide/fonts-user.html), copy `maa4zoek3.ttf` into `~/.local/share/fonts/`. Create the folder if needed.
2. If the font is missing from your editor, run `fc-cache ~/.local/share/fonts` in a terminal and reopen the editor.

On a clean Debian 12 installation, Fontconfig found all three styles. LibreOffice Writer 7.4.7.2 substituted another font when exporting Styles.rtf to PDF in headless mode. Choosing the family directly produced a black rectangle in the PDF. Avoid this export path for game records.

## iPhone and iPad

The web keyboard was exercised in Safari on an iOS 27.3 simulator. Installing the TTF and playing a full hand in a native editor on a physical device remain unverified.

1. Save `maa4zoek3.ttf` to Files. In a font installer that accepts local files, such as [iFont](https://getifont.com/), import the file and tap **Install**.
2. If the installer creates a [configuration profile](https://support.apple.com/en-us/102400), open **Settings → Profile Downloaded**. Check that it contains only the font you requested before installing it. Choose the font in an app that supports custom fonts.

## Android

1. In your editor’s font list, look for **Add font** or **Import**. In [Clip Studio Paint](https://support.clip-studio.com/en-us/faq/articles/20210133) (Studio Mode), choose **Text → Tool Property → font name → Add font from files**.
2. Choose `maa4zoek3.ttf` from Downloads. This adds it to that app. If your editor has no import option, try the [playground](../../README.en.md#playground).

## <a id="web-font"></a>Web embedding (WOFF2)

**Browser compatibility.** Chromium 158 on Linux and Chrome 159 on macOS displayed the live game. In headless Chromium 161.0.8219.4 on both platforms, deal 033 showed the frame without the tiles. If the hand is missing, reopen the same URL in another browser.

Put [maa4zoek3.woff2](../../fonts/maa4zoek3.woff2) and [maa4zoek3.css](../../fonts/maa4zoek3.css) together in your site's `fonts/` directory. Add these tags to your HTML `<head>`. Use the preload only when tiles are visible on first load.

```html
<link rel="preload" href="fonts/maa4zoek3.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="fonts/maa4zoek3.css">
```

Try any line below in the `<body>`. The first shows 一萬, 二筒 and 三索. The other two show the same sorted deal in Wide and Board. All three work without JavaScript.

```html
<span class="maa4zoek3">10k2p3s</span>
<div class="maa4zoek3-wide">play033dx1msort</div>
<div class="maa4zoek3-board">play033dx1msort</div>
```

Keep each record on one line in a single element. Compact commands avoid browsers splitting the game at spaces. Adjust `font-size` to scale the table, which is 12 em wide. Include the [OFL](../../licenses/OFL.txt) and [M+](../../licenses/I.Mahjong-LICENSE.md) notices when distributing the font.

## <a id="checking-the-font"></a>Tiles or board missing?

- **Can’t find the download?** A checkout already includes both fonts in the top-level `fonts/` folder.
- **Still seeing `10k2p3s`?** Apply the font to the entire line. If it stays as text, try an editor that supports OpenType substitutions.
- **Board cut off?** Choose **Wide** or **Board** for the whole line and type `play033dx1m`. Some apps cannot switch variable font styles or display colour. You can [compare the styles in your browser](../../examples/web.html).
