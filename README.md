# 麻雀體 · Maajeuk

Open [index.html](index.html) in Chrome. Type tile names together, or tap the tiles. Try appending `摸發` to this hand.

```
一萬二萬三萬三筒四筒五筒一索二索三索中中中發
```

The colour font draws 34 tiles. It accepts 萬, 筒 (餅), 索 (條), 東南西北中發白, 紅中, 發財 and 白板. Copying the rack preserves the input text.

## Inside the font

[build.py](build.py) draws the faces and compiles the names. [hand.py](hand.py) generates OpenType substitutions for a draw after 13 tiles. Each lookup counts one tile type, carrying unfinished runs and possible pair placements to the next rank. The font stamps 自摸 for four melds and a pair. It does not score faan, check minimums or recognise special hands. Keep the hand together on one line. The phone layout uses `ss01` to position a complete draw on two rows without splitting the input.

## Build and verify

With uv and HarfBuzz's `hb-shape` installed, run the following from the project root.

```sh
uv run build.py
uv run --with fonttools python test.py
```

The first build downloads a pinned copy of [Yuji Boku](https://github.com/Kinutafontfactory/Yuji) for the brush lettering. The derived fonts are distributed under the [SIL Open Font License 1.1](OFL.txt).
