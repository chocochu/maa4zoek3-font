# 字體點樣打一鋪麻雀

[English](en/compiler.md)

揀 Board，打 `開枱[205854]摸打一萬`。原文會留低，每次改字，排字引擎都會由個種子開始，跟字體入面嘅替換規則重播成鋪牌。編輯器唔使另外儲存牌局。成行字要一齊排，先至讀得晒。

[種子規則](../maa4zoek3/runtime/seeds.py)由 `]` 向左讀，將每個可打印嘅 ASCII 字元展開成六個數位。每一欄由左至右累計，最後六個數字決定點樣洗牌。同一個種子會排出同一幅牌牆，唔同種子都有機會撞到同一個結果。

## 點睇字形名

[Emitter](../maa4zoek3/runtime/emitter.py) 用 GDEF 標記記低睇唔到嘅牌局狀態。每組替換規則可以用 `UseMarkFilteringSet` 揀要讀邊啲標記。例如檢查碰牌嗰陣，就可以跳過打牌同嗌碰之間嘅摸牌次數。用 `@` 開頭嘅名代表一組字形。

| 字形 | 意思 |
| --- | --- |
| `digit0_6`、`digit1_4`、`digit2_6` | 種子 `205854` 算出 `646070`，呢度係頭三個數位 |
| `keyTile25` | 八索。`GameTiles` 跟[共用詞表](../maa4zoek3/vocabulary.py)將 `八條`、`8索`、`8s` 同 `8b` 讀成同一隻牌，`Read` 再同前面嘅指令組合。 |
| `Ldodraw`、`Ldoplay0` | 摸牌，再打一萬。牌面跟萬、筒、索、番嘅次序，由 0 編到 33。 |
| `wallSlot52`、`progress1` | 派完牌之後第一個位，同埋已經摸咗一隻 |
| `held0_0`、`thrown1_22` | 東家手上有一萬，南家打咗五索。東南西北分別係 0、1、2、3。 |
| `liveRack`、`history0` | 重播東家手牌嘅起點，同埋牌譜入面嘅一萬 |
| `invalid`、`faan3` | 唔合法嘅指令提示，同埋三番嘅總數 |

## 排字次序

1. [compiler.py](../maa4zoek3/compiler.py) 讀取自訂規矩同方括號入面嘅種子。先認簡寫同處理「返去」，再交畀 [commands.py](../maa4zoek3/runtime/commands.py) 檢查出牌次序。
2. [wall.py](../maa4zoek3/runtime/wall.py) 派 52 隻牌，預留牌頭摸牌同牌尾補牌嘅位置。[turns.py](../maa4zoek3/runtime/turns.py) 試排各家打出嚟嘅牌。每次對手嗌牌，[game.py](../maa4zoek3/game.py) 都要重新計過之後邊家摸邊隻。
3. [claims.py](../maa4zoek3/runtime/claims.py) 會核對邊家打咗邊隻牌、東家當時手上有咩牌，同埋之前過咗邊幾隻。嗌錯牌就會補返跳過咗嘅摸牌步驟，保留原本嘅提示，再加個「錯」字。例如喺 `開枱[0093660]摸打北` 後面加 `南碰`，牌牆一樣剩返 81 隻。
4. 趁打出嚟嗰隻牌仲喺牌河，[wins.py](../maa4zoek3/runtime/wins.py) 先決定邊家食糊。[history.py](../maa4zoek3/runtime/history.py) 整理東家嘅指令，交畀 [hand.py](../maa4zoek3/hand.py) 重播。重播嗰陣發現有一步行唔到，就會退返嗰步打出嚟嘅牌或者補咗嘅牌。
5. [board.py](../maa4zoek3/runtime/board.py) 排好手牌同牌河。[settlement.py](../maa4zoek3/runtime/settlement.py) 將贏家嘅牌交畀同一套手牌程式計番。計完番先可以揀啱張單。

要睇清楚每組規則幾時生效，跟住 `program()` 入面嘅 `before`、`after_moves` 同 `after_score` 睇。Python 產生規則嘅次序同排字時執行嘅次序可以唔同。搬完規則，重新編譯，比對輸出，再跑[字體同模型測試](../CONTRIBUTING.md)。
