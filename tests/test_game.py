"""Check the compiled game by shaping ordinary strings, with no page or axes."""

import re
from collections import Counter
from functools import cache

import uharfbuzz as hb

from maa4zoek3 import ROOT
from maa4zoek3.calls import GROUPS
from maa4zoek3.vocabulary import TILES, game_tiles
from tools.shuffle import COUNT, pack

from . import records
from .test_tiles import verdict, verify
from .test_wall import shape as wall_shape

SEEDS = ("852", "1", "00", "a1B", "hello!", "  ", "007", "tea time", "0123456789")


def deal(seed):
    wall = list(full_wall(seed))
    hands = []
    for s in range(4):
        hands.append(
            tuple(
                sorted(
                    [wall[i + 4 * s + j] for i in (0, 16, 32) for j in range(4)]
                    + [wall[48 + s]]
                )
            )
        )
    return hands, wall[52:]


def font(path):
    return hb.Font(hb.Face(path.read_bytes()))


FONT = ROOT / "fonts/maa4zoek3.ttf"
GAME = font(FONT)


def shape(text, f=GAME, features=None):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(f, buf, features)
    return [
        f.glyph_to_string(g.codepoint) for g in buf.glyph_infos
    ], buf.glyph_positions


def ordered_rack(names):
    """Sort only loose faces. Every other glyph must stay in place."""
    faces = iter(
        sorted((g for g in names if g.startswith("face")), key=lambda g: int(g[4:]))
    )
    return [next(faces) if g.startswith("face") else g for g in names]


def play(record, *required):
    names, pos = shape(record)
    assert names[0] == "frame" and set(required) <= set(names), (
        record,
        required,
        names[-23:],
    )
    assert ("invalid" in names) == ("invalid" in required), (record, names[-23:])
    assert sum(p.x_advance for p in pos) <= 11520, record
    for seat in (1, 2, 3):
        count = sum(g.startswith(f"hand{seat}_") for g in names)
        groups = sum(g.startswith(f"open{seat}_") for g in names)
        assert count + 3 * groups == 13, (record, seat, count, groups)
    left = int(next(g[6:] for g in names if g.startswith("remain")))
    assert sum(g.startswith("wall") for g in names) == left
    for i, g in enumerate(names):
        if g.startswith("base"):
            assert pos[i + 1].x_offset > 0 and pos[i + 1].y_offset > 0
        if g.startswith("sealSpot"):
            assert pos[i + 1].x_offset < 0 and pos[i + 1].y_offset < 0
    return names


def shuffle_key(seed):
    """Reference fold for the independent wall font."""
    mix = (8, 7, 3, 9, 0, 2, 4, 5, 1, 6)
    key = []
    for char in seed:
        digits = [int(d) for d in f"{ord(char) * 618033 % 1_000_000:06d}"]
        if key:
            digits = [(mix[a] + b) % 10 for a, b in zip(key, digits, strict=True)]
        key = digits
    return "".join(map(str, key))


@cache
def full_wall(seed):
    order = tuple(int(t[4:]) for t in wall_shape(["開牌" + shuffle_key(seed)])[0])
    assert Counter(order) == Counter({i: 4 for i in range(34)}), seed
    return order


def inventory(record, names=None):
    if names is None:
        names = play(record + "睇牌")
    seed = re.search(r"\[([^\[\]]+)\]", record).group(1)
    stock = full_wall(seed)
    cards = []
    kongs = 0
    for g in names:
        if g.startswith("face"):
            cards.append(int(g[4:]))
        if g.startswith(("river", "hand")):
            cards.append(int(g.split("_")[1]))
        if g.startswith(("meld", "open")):
            key = g[4:] if g.startswith("meld") else g.split("_", 1)[1]
            cards.extend(GROUPS[key])
            kongs += len(GROUPS[key]) - 3
        if g.startswith("status") and int(g[6]) in (5, 6, 7):
            cards.append(int(g.split("_")[1]))
    left = sum(g.startswith("wall") for g in names)
    assert [g for g in names if g.startswith("remain")] == [f"remain{left}"], record
    assert 0 <= left <= 84 - kongs, record
    remaining = stock[136 - kongs - left : 136 - kongs]
    counts = Counter(cards)
    counts.update(remaining)
    assert counts == Counter(stock), (
        record,
        counts - Counter(stock),
        Counter(stock) - counts,
    )


def check_draw(opening, seed):
    """Compare every hand and the first draw with the independent wall."""
    hands, wall = deal(seed)
    opened = play(opening + "摸睇牌", "remain83")
    for q, rack in enumerate(hands):
        prefix = f"hand{q}_" if q else "face"
        got = [int(g[len(prefix) :]) for g in opened if g.startswith(prefix)]
        assert sorted(got) == sorted(list(rack) + ([] if q else wall[:1])), opening


def pack_cases():
    seeds = re.findall(r"play\[([0-9]+)\]", pack())
    assert len(seeds) == len(set(seeds)) == COUNT
    for seed in seeds:
        opening = f"play[{seed}]"
        first = play(opening, "remain84")
        assert play(opening + " d u") == first
        check_draw(opening, seed)
        inventory(opening + "摸打" + TILES[full_wall(seed)[52]])


def seed_cases():
    # Check all allowed characters and sample games against known shuffle keys.
    for opening, seed, expected in (
        ("開枱", "HK 42!", "056293"),
        ("play", "hk 42!", "299090"),
        ("開枱", "205854", "646070"),
        ("play", "852", "698758"),
        ("開局", "Mong Kok", "699463"),
        ("開枱", "033", "136742"),
        ("三番起糊東圈開局", "play033", "247883"),
        ("play", "happyfriday", "136771"),
        ("play ", "happy friday", "871353"),
        ("PLAY", "happy  friday", "617149"),
        ("Play", "Happy Friday", "052983"),
        ("min3 cap8 roundE play", "033 d x1m o sort", "242774"),
        ("play", "100% #123456# +!?", "756999"),
        ("play", "abc" * 35, "504444"),
    ):
        assert shuffle_key(seed) == expected
        line = f"{opening}[{seed}]"
        draw, undo = ("摸", "返去") if opening.endswith(("枱", "局")) else (" d", " u")
        first = play(line, "remain84")
        assert play(line + draw + undo) == first
        check_draw(line, seed)

    for n in range(32, 127):
        char = chr(n)
        if char not in "[]":
            assert play(f"開枱[{char}]") == play(f"play[{char}]")
            check_draw(f"play[{char}]", char)
    assert play("play[a]") != play("play[A]")
    assert play("play[tea time]") != play("play[teatime]")
    assert play("play[1]") != play("play[01]")
    for text in (
        "開枱033",
        "開枱123456",
        "開局八五二",
        "play033 d",
        "PLAY 000001",
        "#123456#開枱",
        "#123456#play",
        "play[a[b]",
        "play[play[inner]]",
        "開枱[]",
        "開枱[HK 42!",
        "開枱[發]",
        "開枱[零三三]",
        "play[café]",
        "開枱[開枱033",
        "play[hello",
        "play[abc play033",
        "play[emoji😀]",
        "display[foo]",
    ):
        assert "frame" not in shape(text)[0]
    assert shape("[HK]")[0] == ["uni005B", "uni0048", "uni004B", "uni005D"]


def english_cases():
    # Aliases must reach the same position, including all hidden tiles,
    # prompts, score and footer.
    for english, chinese in (
        ("play[205854] d x1m", "開枱[205854]摸打一萬"),
        ("Play [205854] d x10k sp x9p", "開枱[205854]摸打一萬南碰打九筒"),
        ("PLAY[205854]DX10000PASS", "開枱[205854]摸打一萬過"),
        ("play[205854] d x10,000 - d", "開枱[205854]摸打一萬過摸"),
        ("play[238195] d x7m wp v", "開枱[238195]摸打七萬西碰睇牌"),
        ("play[1006385] d x4m pass pass c7m8m6m", "開枱[1006385]摸打四萬過過上七萬八萬六萬"),
        ("play[046576] d x3m nk", "開枱[046576]摸打三萬北槓"),
        ("play[046576]dx3mk7p", "開枱[046576]摸打三萬槓七筒"),
        ("play[046576] d x3m p7p", "開枱[046576]摸打三萬碰七筒"),
        # Tile aliases work in every argument slot, independently of the verb.
        ("play[0165] d x10k c40k2c3w", "開枱[0165]摸打一萬上四萬二萬三萬"),
        ("play[0165] d x1c 上4萬3w20,000", "開枱[0165]摸打一萬上四萬二萬三萬"),
        ("play[687790] d x4m c4t2d3p", "開枱[687790]摸打四萬上四筒二筒三筒"),
        ("開枱[687790]摸打4萬上4餅二筒3餅", "開枱[687790]摸打四萬上四筒二筒三筒"),
        ("play[046576] d x3w p7d", "開枱[046576]摸打三萬碰七餅"),
        ("play[046576] d x3c k7t", "開枱[046576]摸打三萬槓7餅"),
        ("play[669639] d ck2p", "開枱[669639]摸暗槓二筒"),
        ("play[669639] d ck2t", "開枱[669639]摸暗槓2餅"),
        ("play[669639] d 暗槓2d u", "開枱[669639]摸"),
        ("play[1074423] d x1m np x5m d ak80k", "開枱[1074423]摸打一萬北碰打五萬摸加槓8萬"),
        ("play[1074423] d x1m np x5m d ak8m", "開枱[1074423]摸打一萬北碰打五萬摸加槓八萬"),
        ("play[176667] d xR wwin b", "開枱[176667]摸打中西食糊埋單"),
        ("play[24155] d xG nwin", "開枱[24155]摸打發北食糊"),
        ("play[1473943] d x3s d win b", "開枱[1473943]摸打三索摸食糊埋單"),
        ("play[205854] d x1m sp u", "開枱[205854]摸打一萬南碰返去"),
        ("play[123] d x2p", "開枱[123]摸打二筒"),
    ):
        assert play(english) == play(chinese), english
    # North offers 八索 in this hand. Change either part of the claim
    # independently, then undo the whole claim as a single operation.
    offer = "play[864] d x1s "
    before = play(offer, "live3mayPung")
    after = play(offer + "碰八索", "meldp25")
    for verb in ("碰", "p"):
        for tile in list(game_tiles())[TILES.index("八索")]:
            record = offer + verb + tile
            assert play(record) == after, record
            assert play(record + " u") == before, record

    for seed in SEEDS:
        assert play(f"play[{seed}]") == play(f"開枱[{seed}]")
    for text in (
        "play",
        "playing",
        "display033",
        "replay033",
        "play01",
        "play0330",
        "play 1234567",
        "d x1m sp",
        "win",
        "10k2p3s",
    ):
        assert "frame" not in shape(text)[0], text
    for text in (
        "play[205854] d x1m pass sp",
        "play[046576] d x3m np x7p",
        "play[205854] d d",
    ):
        play(text, "invalid")


def legality_cases():
    # A pass declines one actionable discard, not necessarily the
    # first seat. Replaying a later claim must check that earlier rack.
    for start, call in (
        ("開枱[205854]摸打一萬", "南碰"),
        ("開枱[238195]摸打七萬", "西碰"),
        ("開枱[046576]摸打三萬", "北槓"),
        ("開枱[0165]摸打五萬", "上四萬二萬三萬"),
        ("開枱[176667]摸打中", "西食糊"),
        ("開枱[24155]摸打發", "食糊"),
        ("開枱[1006385]摸打四萬過", "西碰"),
        ("開枱[1006385]摸打四萬過過", "上七萬六萬八萬"),
    ):
        play(start + call)
        play(start + "過" + call, "invalid")
        assert play(start + "過" + call + "返去") == play(start + "過")
    for start, passes, call in (
        ("開枱[238195]摸打七萬", "過", "北碰"),
        ("開枱[3973]摸打一索", "過", "西碰"),
        ("開枱[7239]摸打白", "過", "北碰"),
        ("開枱[1006385]摸打四萬", "過過", "上七萬六萬八萬"),
    ):
        assert play(start + passes + call) == play(start + call)
        inventory(start + passes + call)
    assert play("開枱[205854]摸打一萬過返去南碰") == play("開枱[205854]摸打一萬南碰")
    # 食換 includes both ends when the two held tiles are adjacent.
    for call, illegal, legal in (
        ("開枱[046576]摸打三萬北碰", "七筒", "二筒"),
        ("開枱[1152146]摸打四索上五筒四筒六筒", "五筒", "東"),
        ("開枱[687790]摸打四萬上四筒二筒三筒", "一筒", "東"),
        ("開枱[687790]摸打四萬上四筒三筒二筒", "一筒", "東"),
        (
            "開枱[160316]摸打西摸打白摸打一萬摸打一筒西碰打八索摸打七索摸打三索南碰打四索上五萬六萬七萬",
            "八萬",
            "發",
        ),
        (
            "開枱[33323]摸打中摸打一萬上五萬四萬六萬打九筒上七萬八萬九萬打九萬摸打三索摸打六萬摸打六索上四筒二筒三筒",
            "四筒",
            "白",
        ),
    ):
        play(call + "打" + illegal, "invalid")
        assert play(call + "打" + illegal + "返去") == play(call)
        inventory(call + "打" + legal)


def settings_cases():
    hand = "1m 2m 3m 3p 4p 5p 1s 2s 3s E E E G G"
    for wind in "ESWN":
        line = hand.replace("E", wind)
        assert shape(line)[0][-1] == "faan1"
        assert shape(f"seat{wind} " + line)[0][-1] == "faan2"
        assert shape(f"round{wind} " + line)[0][-1] == "faan2"
        both = shape(f"min3 round{wind} seat{wind} " + line)[0]
        assert both[-4:] == ["seatWind", "roundWind", "complete", "faan3"]
        assert shape(f"min3 seat{wind} " + line)[0][-1] == "shortHand"
        assert shape(f"min2 seat{wind} " + line)[0][-1] == "faan2"
    assert shape("seatE seatS " + hand)[0] == shape(hand)[0]
    assert shape("min30 " + hand)[0] != shape("min3 " + hand)[0]
    assert (
        shape("三番起糊東位東圈一萬二萬三萬三筒四筒五筒一索二索三索東東東發發")[0]
        == shape("min3 roundE seatE " + hand)[0]
    )
    for cap in range(3, 14):
        rare = "1m 9m 1p 9p 1s 9s E S W N R G wh N"
        assert shape(f"cap{cap} " + rare)[0][-1] == f"faan{cap}"
    assert play("min3 cap8 roundE play[205854] d x1m", "live1mayPung") == play(
        "三番起糊八番封頂東圈開枱[205854]摸打一萬"
    )
    play("play[205854] d min3", "invalid")

    def rack(seed, prefix=""):
        names = play(f"{prefix}play[{seed}] d", "remain83")
        return [g for g in names if g.startswith("face")]

    for seed in SEEDS:
        assert rack(seed, "min3 ") == rack(seed)
        assert play(f"play[{seed}] d v") == play(f"開枱[{seed}]摸睇牌")


def priority_cases():
    # Both East and North can win on South's 四索. North is nearer.
    south = records.NORTH_FIRST
    end = play(south, "status7_21_False", "remain22")
    for prefix in ("face", "hand3_"):
        hand = [int(g[len(prefix) :]) for g in end if g.startswith(prefix)]
        assert "win" in verdict(hand + [21])
    play(south, "out3_1_4")
    play(south + "埋單", "bill3_1_4")
    play("三番封頂" + south + "埋單", "bill3_1_3")
    for extra in ("南食糊", "南槓", "摸", "過"):
        assert play(south + extra) == end
    inventory(south, end)

    # North discards 一筒. East's 1番 win outranks West's 2番 win,
    # but going for a chow or passing instead lets West take the tile.
    north = records.EAST_FIRST
    offer = play(north, "live3mayWin", "remain32")
    # A bill request cannot give up East's priority and award West a win.
    play(north + "埋單", "invalid", "live3mayWin", "remain32")
    play(north + "過埋單", "bill2_3_2")
    assert "mayChow" not in offer
    play(north + "北食糊埋單", "bill0_3_1")
    west = play(north + "過", "status6_9_False", "remain32")
    assert play(north + "上一筒二筒三筒") == west
    assert play(north + "過返去") == offer
    for extra in ("", "北食糊", "北食糊埋單"):
        play("二番起糊" + north + extra, "status6_9_False", "remain32")
    play("三番起糊" + north, "mayChow")
    play("三番起糊" + north + "上一筒二筒三筒", "meldch9_9", "remain32")
    inventory(north + "過", west)

    # The last wall tile can still be claimed. Passing awards South the
    # win on this very discard, rather than drawing or ending in 流局.
    last = records.LAST_DISCARD
    play(last, "live3mayWin", "passHint", "remain0")
    play(last + "過", "status5_13_False", "remain0")
    play(last + "埋單", "invalid", "live3mayWin", "remain0")
    play(last + "過埋單", "bill1_3_1")
    play(last + "北食糊", "finishclaimed", "remain0")


def rejection_cases():
    # A failed 食糊 must not transfer the discard, even with no rival win.
    for start, claim, river in (
        ("開枱[205854]摸打一萬", "南食糊", "river1_22"),
        ("min3 play[176667] d xR", " wwin b", "river2_2"),
        ("play[046576] d x3m", " nwin", "river3_15"),
    ):
        before = play(start)
        rejected = play(start + claim, "invalid", river)
        assert [g for g in rejected if g.startswith("face")] == [
            g for g in before if g.startswith("face")
        ]
        assert not any(
            g.startswith(("finish", "bill", "printedfaan")) for g in rejected
        )

    # Every suffix must replay the same error, even if it would otherwise
    # produce claims, replacements, payment, or the end of the wall.
    for start, bad in [
        ("play[205854] d", "x9s"),
        ("play[205854] d", "ak2s"),
        ("play[205854] d", "ck1m"),
        ("play[205854] d x1m", "sk"),
        ("play[205854] d x1m", "wp"),
        ("play[046576] d x3m np", "x7p"),
    ]:
        line = start + " " + bad
        frozen = play(line + " v", "invalid")
        inventory(line, frozen)
        for suffix in (
            "d",
            "d x1m d x1m",
            "x1m pass sp x5s",
            "ck1m ck1m ck1m ck1m",
            "win b",
        ):
            extended = line + " " + suffix
            assert play(extended + " v", "invalid") == frozen, extended
            undo = " u" * len(suffix.split())
            assert play(extended + undo + " v", "invalid") == frozen
            assert play(extended + undo + " u") == play(start)


def rule_cases():
    # A bad turn must not spend a draw or commit any provisional discards.
    for start, suffix in [
        ("play[205854]", "x1m"),
        ("play[205854] d", "d"),
        ("play[205854] d", "x9s"),
        ("play[205854] d", "ck1m"),
        ("play[205854] d", "ak9m"),
        ("play[205854] d x1m", "x1m"),
        ("play[205854] d x1m sp", "d"),
        ("play[205854] d x1m sp", "x9s"),
        ("play[046576] d x3m np", "x7p"),
        ("play[046576] d x3m nk", "d"),
        ("play[1006385] d x4m pass", "x1m"),
        ("play[669639]", "ck2p"),
        ("play[669639] d ck2p", "d"),
        ("play[1074423] d x1m np", "ak8m"),
    ]:
        line = start + " " + suffix
        rejected = play(line + " v", "invalid")
        assert ["offset" if g == "invalid" else g for g in rejected] == play(
            start + " v"
        ), line
        assert play(line + " u") == play(start), line

    # A rejected claim must neither rewind the turn nor reveal a later
    # discard. Include passes, a replacement, a skipped seat and a revisit.
    for start, call in [
        ("play[205854] d x1m", "sk"),
        ("play[205854] d x1m", "wp"),
        ("play[205854] d x1m pass", "sp"),
        ("play[238195] d x7m pass", "wp"),
        ("play[046576] d x3m pass", "nk"),
        ("play[205854] d x1m", "wwin"),
        ("開枱[0093660]摸打北", "南食糊"),
        ("play[1006385] d x4m pass pass", "wp"),
        ("play[062898] d x5m", "c7m8m9m"),
        ("開枱[0015083]摸打四萬", "南槓"),
        ("開枱[503464]摸打六萬", "西碰"),
        ("開枱[0093660]摸打北", "南碰"),
        ("開枱[1017510]摸打二萬", "南碰"),
    ]:
        line = start + " " + call
        for view in ("", " v", " sort v"):
            before = play(start + view)
            rejected = play(line + view, "invalid")
            assert ["offset" if g == "invalid" else g for g in rejected] == before, line
            assert play(line + " u" + view) == before, line
        inventory(line, play(line + " v", "invalid"))

    # Never let a premature win, settlement or pass silently change the board.
    for start, suffix in [
        ("play[205854]", "win"),
        ("play[205854]", "b"),
        ("play[205854]", "pass"),
        ("play[205854]d", "pass"),
        ("play[205854]dx1msp", "win"),
        ("play[046576]dx3mnp", "ak7p"),
        ("開枱[046576]摸打三萬北碰", "加槓七筒"),
    ]:
        play(start + suffix, "invalid")
        assert play(start + suffix + "u") == play(start)

    # South discarded 三筒, West played 九萬, then North repeated 三筒.
    # Winning on the repeat is barred, but 上 is still legal.
    repeat = "開枱[1152146]摸打二萬摸打一筒摸打六筒摸打九索摸打六筒摸打西摸打七索摸打東摸打中摸打一萬摸打七筒摸打八索"
    play(repeat, "live1mayWin")
    play("二番起糊" + repeat, "live1mayWin")
    play("三番起糊" + repeat, "live2mayPung")
    play("三番起糊" + repeat + "過上三筒四筒五筒", "meldch11_11")
    play("三番起糊" + repeat + "過過上三筒四筒五筒", "invalid")
    play(repeat + "南食糊", "printedclaimed")
    assert "live3mayWin" not in play(repeat + "過過", "mayChow")
    play(repeat + "過過上三筒四筒五筒", "meldch11_11")
    for passes in ("", "過", "過過"):
        rejected = play(repeat + passes + "北食糊", "invalid")
        assert ["offset" if g == "invalid" else g for g in rejected] == play(
            repeat + passes
        )
    # The same win test must run for the decision and the final score.
    orphans = "開枱[815471]摸打三萬摸打四萬摸打六萬摸打二筒摸打三筒摸打七筒摸打七筒摸打五索摸打五筒摸打東摸打三索摸打六索摸打八萬摸打二索摸打八索摸打五萬摸打南摸打二筒摸打二筒摸打四索"
    play(
        "三番起糊八番封頂" + orphans + "北食糊埋單",
        "printedorphans",
        "printedfaan8",
        "bill0_3_8",
    )
    play(orphans, "live3mayWin")
    play(orphans + "北食糊", "printedorphans", "printedfaan13")

    east = "開枱[1197692]摸打一筒摸打三筒摸打三筒摸打九筒摸打五索摸打七索摸打北摸打七筒摸打四索摸打中摸打三萬摸打八索摸打四萬北食糊"
    play(east + "埋單", "printedseatWind", "printedclosed", "printedfaan2", "bill0_3_2")
    assert "live3mayWin" not in play("三番起糊" + east[:-3])
    play("三番起糊" + east + "埋單", "invalid")
    play("三番起糊東圈" + east[:-3], "live3mayWin")
    configured = play(
        "三番起糊東圈" + east + "埋單",
        "printedseatWind",
        "printedroundWind",
        "bill0_3_3",
    )
    assert play("min3 roundE " + east + "埋單") == configured
    # A typed win locks the wall. Extra moves remain editable and Undo
    # removes them individually. Settlement can happen only once.
    won = "play[176667] d xR wwin"
    for extra in (" d", " x1m", " pass", " wwin", " d x1m pass"):
        assert play(won + extra) == play(won, "remain81", "plus2")
    paid = play(won + " b", "bill0_2_2")
    assert play(won + " b b d") == paid
    assert play(won + " d u u") == play("play[176667] d xR", "live2mayWin")
    # The standalone interpretation has no seat or round information.
    loose = [int(g[4:]) for g in play(east) if g.startswith("face")]
    assert loose.count(27) == 3
    plain = "".join(TILES[i] for i in loose[:-1]) + "食" + TILES[loose[-1]]
    assert "faan1" in shape(plain)[0] and "seatWind" not in shape(plain)[0]

    # A North pung shifts the last draw to East. Only the discard ends play.
    wall = deal("052777")[1]
    last_draw = "開枱[052777]摸打一萬北碰打六筒" + "".join(
        "摸打" + TILES[t] for t in wall[7:83:4]
    )
    play(last_draw + "摸", "remain0", "status4_-1_False")
    play(last_draw + "摸打" + TILES[wall[-1]], "remain0", "status8_-1_False")

    for seed, call in (("399338", "上四索五索六索"), ("062898", "北碰")):
        last = f"開枱[{seed}]" + "".join("摸打" + TILES[t] for t in deal(seed)[1][::4])
        play(last, "remain0", "status8_-1_False")
        play(last + call, "invalid")
        assert play(last + call + "返去") == play(last)

    final = "開枱[160316]摸打一萬摸打四索摸打七索摸打八索摸打七索摸打九索摸打九索摸打西摸打發摸打發摸打白摸打八索摸打七萬摸打四筒摸打二萬摸打三索摸打四索摸打白摸打中摸打五索摸打九萬"
    play("三番起糊" + final, "status8_-1_False")
    play(final, "remain0", "live3mayWin", "passHint")
    play(final + "過", "status8_-1_False")
    play(final + "北食糊埋單", "printedclaimed", "bill0_3_2")
    for r in (repeat, orphans + "北食糊", east, final + "北食糊"):
        inventory(r)


def runtime_cases():
    for seed in SEEDS:
        name = f"開枱[{seed}]"
        assert play(name) == play(f"開局[{seed}]")
        check_draw(name, seed)
    south = "開枱[205854]摸打一萬"
    play(south, "status1_22_False", "live1mayPung", "passHint", "remain82")
    play(south + "埋單", "invalid", "live1mayPung", "remain82")
    play("開枱[1006385]摸打四萬過埋單", "invalid", "live2mayPung", "remain81")
    play(south + "過", "remain80", "drawHint")
    assert "river1_22" not in play(south + "南碰", "remain82", "meldp22")
    assert play(south + "南碰返去") == play(south)
    assert play(south + "睇牌南碰") == play(south + "南碰睇牌")
    assert "live1mayPung" not in play("開枱[205854]摸打五索", "remain80")
    play(south + "南碰打九筒摸", "remain78", "meldp22")
    play("開枱[238195]摸打七萬", "live2mayPung", "remain81")
    play("開枱[046576]摸打三萬", "live3mayKong", "live3mayPung")
    play("開枱[0165]摸打五萬", "mayChow")
    play("開枱[0165]摸打五萬上四萬二萬三萬", "meldch1_3", "remain80")
    play("開枱[238195]摸打七萬西碰", "remain81", "meldp30")
    play("開枱[046576]摸打三萬北槓", "remain79", "meldk15", "face18")
    play("開枱[669639]摸暗槓二筒", "remain82", "meldh10", "face11")
    added = "開枱[1074423]摸打一萬北碰打五萬摸加槓八萬"
    play(added, "melda7", "remain75", "face30")
    for bad in (
        "開枱[0]南碰",
        "開枱[0]摸摸",
        "開枱[0]摸打東",
        "開枱[0]摸打白西食糊",
        "開枱[0165]摸打五萬上五萬三萬四萬",
    ):
        play(bad, "invalid")
    # These are input records, never passed to the game compiler.
    four = "開枱[806623]摸打西摸打一筒上四索三索五索打四萬南碰打九索摸打八索摸打四索北碰打八筒南碰"
    play(four, "meldch20_21", "meldp30", "meldp27", "meldp12", "remain63")
    own = records.OPEN_DRAW
    settled = play(
        own + "埋單", "printedwin", "printedruns", "printedfaan2", "bill0_0_2"
    )
    low = "三番起糊" + own
    assert "finishwin" not in play(low, "printedshortHand")
    for suffix in ("食糊", "埋單", "食糊埋單"):
        play(low + suffix, "invalid")
    play(low + "打四筒", "remain39")
    assert play(own.replace("開枱", "開局") + "埋單") == settled
    ron = records.ZERO_FAAN
    play(ron + "埋單", "printedclaimed", "printedfaan0", "bill0_2_0")
    bot = records.NORTH_DRAW
    play(bot, "status7_19_True", "remain12")
    loss = records.EAST_PAYS
    play("二番起糊" + loss, "status7_3_False")
    play("三番起糊" + loss, "remain8", "drawHint")
    play(loss, "status7_3_False", "remain11")
    play(bot + "埋單", "bill3_3_3")
    play(loss + "埋單", "bill3_0_2")
    for record in (bot, loss):
        finished = play(record)
        for extra in ("摸", "摸打一萬摸", "過摸", "摸打白摸打二筒", "摸南碰"):
            assert play(record + extra) == finished
        assert play(record + "返去") != finished
        assert play(record.replace("開枱", "play") + "摸") == finished
    # Discard the draw each time, advancing the entire wall without calls.
    empty = "開枱[0]" + "".join("摸打" + TILES[t] for t in deal("0")[1][::4])
    play(empty, "remain0", "status8_-1_False")
    play(empty + "埋單", "bill0_0_-1")
    play(empty + "摸", "invalid")
    for rec in (
        south,
        south + "過",
        south + "南碰",
        south + "南碰打九筒摸",
        "開枱[238195]摸打七萬西碰",
        "開枱[0165]摸打五萬上四萬二萬三萬",
        "開枱[046576]摸打三萬北槓",
        "開枱[669639]摸暗槓二筒打三筒摸",
        added,
        four,
        own,
        ron,
        bot,
        loss,
        empty,
    ):
        inventory(rec)


def chained_calls():
    for line, expected in (
        ("開枱[25436]摸打四萬", ("open1_k3", "river1_22", "remain80")),
        ("開枱[48254]摸打九索", ("river0_26", "open2_ch10_11", "river2_2", "remain81")),
        ("開枱[115342]摸打四萬", ("open1_ch2_3", "open3_p30", "river3_2", "remain83")),
        ("開枱[503464]摸打六萬", ("open1_ch4_5", "open3_k19", "river3_16", "remain82")),
        # South chows, North jumps over West, then West pungs North's 西.
        (
            "開枱[1017510]摸打二萬",
            (
                "open1_ch0_1",
                "open3_p33",
                "open2_p29",
                "river2_28",
                "river3_22",
                "remain82",
            ),
        ),
        # North pungs, South takes North's 白, West and North draw.
        (
            "開枱[0093660]摸打北",
            (
                "open3_p30",
                "open1_p33",
                "river1_8",
                "river2_31",
                "river3_31",
                "remain81",
            ),
        ),
    ):
        shown = play(line + "睇牌", *expected)
        inventory(line, shown)
        inventory(line + "摸")
        assert play(line + "摸返去睇牌") == shown
        assert play(line + "返去") == play(line[: line.index("打")])
        assert play(line + "排牌睇牌") == ordered_rack(shown)
        assert {x for x in shown if x.startswith("open")} == {
            x for x in play(line) if x.startswith("open")
        }
    assert play("play[0093660] d xN v") == play("開枱[0093660]摸打北睇牌")

    # South exposes its seat wind, then wins on North's discard.
    line = records.SOUTH_WIND
    play(line, "open1_p28", "out1_3_1")
    play(line + "埋單", "bill1_3_1")
    play("二番起糊" + line, "drawHint")
    play("二番起糊南圈" + line + "埋單", "bill1_3_2")
    assert play("min2 roundS play[516680] d xS d x6m b") == play(
        "二番起糊南圈" + line + "埋單"
    )


def check():
    # All standalone examples, including English, replays and scoring,
    # must work unchanged with the installed font.
    verify(FONT)
    seed_cases()
    english_cases()
    legality_cases()
    settings_cases()
    rule_cases()
    rejection_cases()
    priority_cases()
    runtime_cases()
    chained_calls()
    pack_cases()
    for text in (
        "開枱",
        "開枱85",
        "開枱8520",
        "開局八五二一",
        "摸打二筒",
        "睇牌",
        "返去",
    ):
        assert "frame" not in shape(text)[0]
    for seed in SEEDS:
        start = f"開枱[{seed}]"
        inventory(start)
        inventory(start + "摸")
        move = "摸打" + TILES[full_wall(seed)[52]] + "睇牌"
        shown = play(start + move)
        inventory(start + move, shown)
        assert shown == play(f"play[{seed}]" + move)
    print(
        "Passed all deals, draw and discard, undo, reveal, rejected moves, calls, wins, payments, draw game and tile counts."
    )


if __name__ == "__main__":
    check()
