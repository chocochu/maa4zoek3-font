"""Check that the display axis changes geometry and preserves gameplay."""

from fontTools.ttLib import TTFont

from maa4zoek3 import FAMILY, REVISION, ROOT
from maa4zoek3.styles import REGULAR, TABLE, WIDE, point

from .test_game import FONT, GAME, SEEDS, TILES, deal, font, ordered_rack, shape


def check_warnings(mode):
    for i, tile in enumerate(TILES):
        normal = [f"face{i}"] * 4
        excess = [f"excess{i}"] * 2
        assert shape(tile * 6, mode)[0] == normal + excess
        assert shape(tile * 6, mode, {"ss09": True})[0] == normal + normal[:2]

    sample = "10k 2m 3m 3p 4p 5p 1s 2s 3s R R R green"
    full = sample + " green"
    over = sample + " R R R"
    assert shape(over, mode)[0][-4:] == ["face31", "excess31", "excess31", "bigHand"]
    assert shape(over, mode, {"ss10": True})[0] == ["bigHand"]
    assert shape(full, mode, {"ss10": True})[0] == []
    assert shape(full, mode, {"ss09": True})[0] == shape(full, mode)[0][:14]
    assert shape(sample, mode)[0][-1] == "face32"
    assert shape(sample + " score", mode)[0][-1] == "smallHand"
    assert shape(sample + " white", mode)[0][-1] == "notWon"
    assert shape(full + " score", mode)[0] == shape(full, mode)[0]
    assert "smallHand" not in shape(sample + " scoreboard", mode)[0]
    base = "一萬二萬三萬四萬五萬六萬七萬八萬九萬"
    assert shape(base + "計番", mode)[0][-1] == "smallHand"
    assert shape(base + "中中中東槓中摸東計番", mode)[0][-1] == "faan6"
    for suffix in ("中中中中中", "中中中中摸中", "中中中東槓中摸中"):
        assert shape(base + suffix, mode)[0][-2:] == ["excess31", "tooManyCopies"]


def check_sort(mode):
    def ordered(line):
        return ordered_rack(shape(line, mode)[0])

    for suffix in (" sort", " organize", " organise"):
        assert shape("R 3s 2p 1m" + suffix, mode)[0] == [
            "face0",
            "face10",
            "face20",
            "face31",
        ]
    assert (
        shape("中二萬計番排牌", mode)[0]
        == shape("R 2m sort score", mode)[0]
        == [
            "face1",
            "face31",
            "smallHand",
        ]
    )
    for line in (
        "".join(reversed(TILES)),
        "發中中中三索二索一索五筒四筒三筒三萬二萬一萬摸發",
        "九萬八萬七萬六萬五萬四萬三萬二萬一萬中中中東槓中摸東",
        "中中發發發白白一萬二萬三萬四筒五筒東碰中打東食六筒",
        "開枱[205854]摸打一萬",
        "開枱[669639]摸暗槓二筒",
        "開枱[176667]摸打中西食糊埋單",
        "開枱[1473943]摸打三索摸埋單",
        *(f"開枱[{seed}]摸" for seed in SEEDS),
    ):
        assert shape(line + "排牌", mode)[0] == ordered(line), line
    assert shape("中一萬中中白中一萬中排牌", mode)[0] == [
        "face0",
        "face0",
        *(["face31"] * 4),
        "excess31",
        "face33",
    ]
    game = "min3 cap8 roundE play[205854]"
    moves = " d x1m sp x9p d v"
    assert shape(game + " o" + moves, mode)[0] == ordered(game + moves)
    assert shape(game + moves + " sort u", mode)[0] == shape(game + moves, mode)[0]
    assert shape("開枱[205854]排牌摸返去", mode)[0] == ordered("開枱[205854]")
    assert shape("1m sorted", mode)[0][-1] == "uni0064"


def check_versions():
    for style in ("Regular", "Table", "Wall"):
        path = FONT
        if style != "Regular":
            path = ROOT / "experiments" / style.lower() / f"{FAMILY}{style}.ttf"
        for ext in (".ttf", ".woff2"):
            with TTFont(path.with_suffix(ext)) as built:
                assert abs(built["head"].fontRevision - float(REVISION)) < 1 / 65536
                names = built["name"]
                assert names.getDebugName(3) == f"{FAMILY} {style} {REVISION}"
                assert names.getDebugName(5) == f"Version {REVISION}"


def verify():
    check_versions()
    with TTFont(FONT) as ttf, TTFont(FONT.with_suffix(".woff2")) as web:
        assert ttf["post"].formatType == 2.0
        assert web["post"].formatType == 3.0
        assert ttf["maxp"].numGlyphs == web["maxp"].numGlyphs
        for tag in (
            "cmap",
            "name",
            "fvar",
            "MVAR",
            "STAT",
            "GSUB",
            "GPOS",
            "GDEF",
            "COLR",
            "CPAL",
        ):
            assert ttf.getTableData(tag) == web.getTableData(tag), tag
        names = ttf["name"]
        assert names.getDebugName(1) == "maa4zoek3"
        assert names.getDebugName(4) == "maa4zoek3 Regular"
        assert names.getDebugName(6) == "maa4zoek3-Regular"
        assert names.getName(1, 3, 1, 0x0C04).toUnicode() == "麻雀體"
        assert [
            (names.getDebugName(inst.postscriptNameID), inst.coordinates["MODE"])
            for inst in ttf["fvar"].instances
        ] == [("maa4zoek3-Regular", 0), ("maa4zoek3-Wide", 0.5), ("maa4zoek3-Board", 1)]
    mode = font(FONT)
    check_warnings(mode)
    check_sort(mode)
    samples = [
        "10k2p3s",
        "min3 cap8 roundE play[205854] d x1m",
        "開枱[HK 42!]摸",
        "play[happyfriday] d",
        "南圈開枱[516680]摸打南摸打六萬埋單",
        "東圈東位一萬二萬三萬三筒四筒五筒一索二索三索東東東發發",
        "1m 2m 3m 3p 4p 5p 1s 2s 3s R R R G draw green",
        "play[1]",
        "play[176667] d xR wwin b",
        "play[205854] d x1m",
        "play[205854] d x1m sp",
        "play[205854] d x1m pass sp",
        "play[205854] d x1m sp u",
        "play[205854] d x1m sp x9p v",
        "play[0165] d x5m c4m2m3m",
        "play[046576] d x3m nk",
        "play[669639] d ck2p",
        "play[1074423] d x1m np x5m d ak8m",
        "play[0093660] d xN v",
        "play[1473943] d x3s d win",
        "開枱[1017510]摸打二萬睇牌",
        "開枱[0]" + "".join("摸打" + TILES[i] for i in deal("0")[1][::4]),
    ]
    samples.extend(f"開枱[{seed}]摸睇牌" for seed in SEEDS)
    for setting, metrics in [(0, REGULAR), (0.5, WIDE), (1, TABLE)]:
        mode.set_variations({"MODE": setting})
        bounds = mode.get_font_extents("ltr")
        assert (bounds.ascender, bounds.descender) == metrics
        for line in samples:
            original, _ = shape(line, GAME)
            names, positions = shape(line, mode)
            assert [name.removesuffix(".wide") for name in names] == original, line
            if original[0] == "frame":
                assert names[0] == ("frame.wide" if setting == 0.5 else "frame"), line
                frame, _ = shape("枱", mode, {"ss08": True})
                pieces, offsets = shape(line, mode, {"ss07": True})
                assert frame + pieces == names, line
                assert shape(line.replace(" ", "\u202f"), mode)[0] == names, line
                assert [pos.position for pos in offsets] == [
                    pos.position for pos in positions[1:]
                ], line
            for i, name in enumerate(names):
                if name.startswith("base") and setting == 0.5:
                    pos = positions[i + 1]
                    assert (pos.x_offset, pos.y_offset) == point(original[i]), (
                        line,
                        name,
                    )
    print(
        f"{len(samples)} records × 3 styles. Metrics, hand state and wide anchors match."
    )


if __name__ == "__main__":
    verify()
