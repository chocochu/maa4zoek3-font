"""Check the compiled game by shaping ordinary strings, with no page or axes."""

import re
from collections import Counter
from functools import cache

import uharfbuzz as hb

from maa4zoek3 import ROOT
from maa4zoek3.calls import GROUPS
from maa4zoek3.compiler import SEEDS
from maa4zoek3.game import Game, State, deal
from maa4zoek3.tiles import TILES
from tools.shuffle import COUNT, pack

from .test_tiles import verdict, verify
from .test_wall import shape as wall_shape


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


@cache
def full_wall(seed):
    order = tuple(int(t[4:]) for t in wall_shape(["開牌" + seed])[0])
    assert Counter(order) == Counter({i: 4 for i in range(34)}), seed
    return order


def inventory(record, names=None):
    if names is None:
        names = play(record + "睇牌")
    seed = re.search(r"(?:開[枱局]|play ?|#)([0-9]{6}|[0-9]{3})", record).group(1)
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


def pack_cases():
    for rtf in ((ROOT / "examples/Shuffled.rtf").read_text(), pack()):
        assert "maa4zoek3-Wide" in rtf
        tickets = re.findall(r"#[0-9]{6}#", rtf)
        assert len(tickets) == len(set(tickets)) == COUNT
        for ticket in tickets:
            closed, positions = shape(ticket)
            assert closed[-1] == "sealed" and not any(
                p.x_advance for p in positions[:-1]
            )
            assert positions[-1].x_advance == 11520
            assert "sealed" in shape(ticket + "開")[0]
            seed = ticket[1:-1]
            opening = ticket + "開枱"
            hands, wall = deal(seed)
            first = play(opening, "remain84")
            assert sorted(int(g[4:]) for g in first if g.startswith("face")) == list(
                hands[0]
            )
            assert play(opening + "摸返去") == first
            move = "摸打" + TILES[wall[0]]
            played = play(opening + move + "睇牌", f"river0_{wall[0]}")
            if seed not in SEEDS:
                assert played == play("開枱" + seed + move + "睇牌")
    for text in ("#12345#", "#1234567#", "#123456", "123456#"):
        assert "sealed" not in shape(text)[0]


def english_cases():
    # Aliases must reach the same position, including all hidden tiles,
    # prompts, score, footer and the original nine game trees.
    for english, chinese in (
        ("play033 d x1m", "開枱033摸打一萬"),
        ("Play 033 d x10k sp x9p", "開枱033摸打一萬南碰打九筒"),
        ("PLAY033DX10000PASS", "開枱033摸打一萬過"),
        ("play033 d x10,000 - d", "開枱033摸打一萬過摸"),
        ("play043 d x7m wp v", "開枱043摸打七萬西碰睇牌"),
        ("play009091 d x4m pass pass c7m8m6m", "開枱009091摸打四萬過過上七萬八萬六萬"),
        ("play144 d x3m nk", "開枱144摸打三萬北槓"),
        ("play144dx3mk7p", "開枱144摸打三萬槓七筒"),
        ("play144 d x3m p7p", "開枱144摸打三萬碰七筒"),
        ("play198 d ck2p", "開枱198摸暗槓二筒"),
        ("play003256 d x1m np x5m d ak8m", "開枱003256摸打一萬北碰打五萬摸加槓八萬"),
        ("play088423 d xR wwin b", "開枱088423摸打中西食糊埋單"),
        ("play005179 d xG nwin", "開枱005179摸打發北食糊"),
        ("play024574 d x3s d win b", "開枱024574摸打三索摸食糊埋單"),
        ("play033 d x1m sp u", "開枱033摸打一萬南碰返去"),
        ("play852 d x2p", "開枱852摸打二筒"),
        ("play134634 d xWh kE", "開枱134634摸打白槓東"),
        ("play134634 d xWh p", "開枱134634摸打白碰"),
        ("play134634 d xWh k", "開枱134634摸打白槓"),
        ("#088423#play d xR wwin", "#088423#開枱摸打中西食糊"),
    ):
        assert play(english) == play(chinese), english
    for seed in SEEDS:
        assert play("play" + seed) == play("開枱" + seed)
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
    for text in ("play033 d x1m pass sp", "play144 d x3m np x7p", "play033 d d"):
        play(text, "invalid")


def legality_cases():
    # A pass declines one actionable discard, not necessarily the
    # first seat. Replaying a later claim must check that earlier rack.
    for start, call in (
        ("開枱033摸打一萬", "南碰"),
        ("開枱043摸打七萬", "西碰"),
        ("開枱144摸打三萬", "北槓"),
        ("開枱007摸打五萬", "上四萬二萬三萬"),
        ("開枱088423摸打中", "西食糊"),
        ("開枱005179摸打發", "食糊"),
        ("開枱009091摸打四萬過", "西碰"),
        ("開枱009091摸打四萬過過", "上七萬六萬八萬"),
    ):
        play(start + call)
        play(start + "過" + call, "invalid")
        assert play(start + "過" + call + "返去") == play(start + "過")
    for start, passes, call in (
        ("開枱043摸打三萬", "過", "北碰"),
        ("開枱228摸打一索", "過", "西碰"),
        ("開枱387摸打白", "過", "北碰"),
        ("開枱009091摸打四萬", "過過", "上七萬六萬八萬"),
    ):
        assert play(start + passes + call) == play(start + call)
        inventory(start + passes + call)
    assert play("開枱033摸打一萬過返去南碰") == play("開枱033摸打一萬南碰")
    # 食換 includes both ends when the two held tiles are adjacent.
    for call, illegal, legal in (
        ("開枱144摸打三萬北碰", "七筒", "一筒"),
        ("開枱000000摸打四索上五筒四筒六筒", "五筒", "東"),
        ("開枱000027摸打四萬上四筒二筒三筒", "一筒", "東"),
        ("開枱000027摸打四萬上四筒三筒二筒", "一筒", "東"),
        ("開枱134634摸打白碰東", "東", "五萬"),
        (
            "開枱000001摸打西摸打白摸打一萬摸打一筒西碰打八索摸打七索摸打三索南碰打四索上五萬六萬七萬",
            "八萬",
            "發",
        ),
        (
            "開枱000003摸打中摸打一萬上五萬四萬六萬打九筒上七萬八萬九萬打九萬摸打三索摸打六萬摸打六索上四筒二筒三筒",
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
    assert play("min3 cap8 roundE play033 d x1m", "live1mayPung") == play(
        "三番起糊八番封頂東圈開枱033摸打一萬"
    )
    play("play033 d min3", "invalid")

    def rack(seed, prefix=""):
        names = play(f"{prefix}play{seed} d", "remain83")
        return [g for g in names if g.startswith("face")]

    for seed in SEEDS:
        # The live rack retains deal order. The original rack is sorted.
        live, original = rack(seed, "min3 "), rack(seed)
        assert Counter(live[:-1]) == Counter(original[:-1]) and live[-1] == original[-1]
    play("play114 d x1s", "status3_29_False")
    play("min3 play114 d x1s", "status3_17_False")
    play("roundS play699124 d x3s d x1m b", "out1_3_2", "bill1_3_2")
    play(
        "三番封頂開枱036摸打六萬摸打九萬摸打一萬摸打一索摸打北摸打一筒摸打北摸打四索摸打西摸打三索碰一索打八索摸打七萬埋單",
        "out1_0_3",
        "bill1_0_3",
    )


def original_priority_cases():
    # Check every winning node emitted for the nine original deals with
    # an independent hand solver, including discards with two winners.
    def eligible_hand(state, q):
        groups = [GROUPS[k] for k in state.melds[q - 1]]
        return "win" in verdict([*state.hands[q - 1], state.win[1]], groups)

    shared = 0
    for seed in SEEDS:
        for state in Game(seed).build().nodes:
            if not state.win:
                continue
            source = state.win[0]
            winner = state.phase - 4

            if winner == source:
                assert eligible_hand(state, winner)
                continue
            order = [(source + i) % 4 for i in range(1, 4)]
            eligible = [q for q in order if q and eligible_hand(state, q)]
            assert eligible and eligible[0] == winner, (seed, state)
            shared += len(eligible) > 1
    assert shared

    # South discards 五萬. West can chow, but North can take priority.
    game = Game("852")
    west = (3, 5, 9, 9, 10, 11, 15, 16, 17, 27, 29, 30, 31)
    for copies, expected in [(1, (2, "ch3_4")), (2, (3, "p4")), (3, (3, "k4"))]:
        north = (4,) * copies + (6, 7, 8, 10, 13, 14, 17, 18, 20, 21, 24, 28)[
            : 13 - copies
        ]
        state = State((tuple(range(13, 26)), west, north), ((4,), (), ()))
        assert game.call(state, 1, 4) == expected


def priority_cases():
    # Both East and North can win on South's 四索. North is nearer.
    south = "開枱000650摸打五萬摸打四索摸打五筒摸打白摸打六筒摸打中摸打八索摸打五筒摸打三筒摸打發摸打三萬摸打七索摸打八索摸打八萬摸打七索摸打六萬"
    end = play(south, "status7_21_False", "remain22")
    for prefix in ("face", "hand3_"):
        hand = [int(g[len(prefix) :]) for g in end if g.startswith(prefix)]
        assert "win" in verdict(hand + [21])
    for extra in ("南食糊", "南槓", "摸", "過", "埋單"):
        assert play(south + extra) == end
    inventory(south, end)

    # North discards 一筒. East's 1番 win outranks West's 2番 win,
    # but going for a chow or passing instead lets West take the tile.
    north = "開枱001106摸打四索摸打八索摸打六筒摸打五索摸打二萬摸打東摸打五萬摸打九索摸打九萬摸打五萬摸打七筒摸打九索摸打二索"
    offer = play(north, "live3mayWin", "remain32")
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
    last = "開枱011330摸打六筒摸打一萬摸打七筒摸打三筒摸打三萬摸打九萬摸打四索摸打七萬摸打南摸打一索摸打中摸打五萬摸打白摸打七索摸打一索摸打北摸打二索摸打中摸打六索摸打五筒摸打一筒"
    play(last, "live3mayWin", "passHint", "remain0")
    play(last + "過", "status5_13_False", "remain0")
    play(last + "北食糊", "finishclaimed", "remain0")


def rejection_cases():
    # A failed 食糊 must not transfer the discard, even with no rival win.
    for start, claim, river in (
        ("開枱033摸打一萬", "南食糊", "river1_22"),
        ("min3 play088423 d xR", " wwin b", "river2_2"),
        ("play144 d x3m", " nwin", "river3_15"),
    ):
        before = play(start)
        rejected = play(start + claim, "invalid", river)
        assert [g for g in rejected if g.startswith("face")] == [
            g for g in before if g.startswith("face")
        ]
        assert not any(g.startswith(("finish", "bill", "printedfaan")) for g in rejected)

    # Every suffix must replay the same error, even if it would otherwise
    # produce claims, replacements, payment, or the end of the wall.
    for start, bad in [
        ("play033 d", "x9s"),
        ("play033 d", "ak2s"),
        ("play033 d", "ck1m"),
        ("play033 d x1m", "sk"),
        ("play033 d x1m", "wp"),
        ("play144 d x3m np", "x7p"),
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
        ("play033", "x1m"),
        ("play033 d", "d"),
        ("play033 d", "x9s"),
        ("play033 d", "ck1m"),
        ("play033 d", "ak9m"),
        ("play033 d x1m", "x1m"),
        ("play033 d x1m sp", "d"),
        ("play033 d x1m sp", "x9s"),
        ("play144 d x3m np", "x7p"),
        ("play144 d x3m nk", "d"),
        ("play009091 d x4m pass", "x1m"),
        ("play198", "ck2p"),
        ("play198 d ck2p", "d"),
        ("play003256 d x1m np", "ak8m"),
    ]:
        line = start + " " + suffix
        rejected = play(line + " v", "invalid")
        assert ["offset" if g == "invalid" else g for g in rejected] == play(
            start + " v"
        ), line
        assert play(line + " u") == play(start), line

    # The requested discard stays in its river if the rack rejects a claim.
    for call, tile in [
        ("sk", "river1_22"),
        ("wp", "river2_8"),
        ("pass sp", "river1_22"),
    ]:
        line = "play033 d x1m " + call
        inventory(line, play(line + " v", "invalid", tile))
        assert play(line + " u") == play(line.rsplit(" ", 1)[0])

    # Never let a premature win, settlement or pass silently change the board.
    for start, suffix in [
        ("play033", "win"),
        ("play033", "b"),
        ("play033", "pass"),
        ("play033d", "pass"),
        ("play033dx1msp", "win"),
        ("play144dx3mnp", "ak7p"),
        ("開枱144摸打三萬北碰", "加槓七筒"),
    ]:
        play(start + suffix, "invalid")
        assert play(start + suffix + "u") == play(start)

    # South discarded 三筒, West played 九萬, then North repeated 三筒.
    # Winning on the repeat is barred, but 上 is still legal.
    repeat = "開枱000000摸打二萬摸打一筒摸打六筒摸打九索摸打六筒摸打西摸打中摸打東摸打七索摸打一萬摸打七筒摸打八索"
    play(repeat, "live1mayWin")
    play("二番起糊" + repeat, "live1mayWin")
    play("三番起糊" + repeat, "live2mayPung")
    play("三番起糊" + repeat + "過上三筒四筒五筒", "meldch11_11")
    play("三番起糊" + repeat + "過過上三筒四筒五筒", "invalid")
    play(repeat + "南食糊", "printedclaimed")
    assert "live3mayWin" not in play(repeat + "過過", "mayChow")
    play(repeat + "過過上三筒四筒五筒", "meldch11_11")
    for passes in ("", "過過"):
        play(repeat + passes + "北食糊", "invalid")
    # The same win test must run for the decision and the final score.
    orphans = "開枱000049摸打三萬摸打四萬摸打六萬摸打二筒摸打三筒摸打七筒摸打七筒摸打五索摸打五筒摸打東摸打三索摸打六索摸打八萬摸打二索摸打八索摸打五萬摸打南摸打二筒摸打二筒摸打四索"
    play(
        "三番起糊八番封頂" + orphans + "北食糊埋單",
        "printedorphans",
        "printedfaan8",
        "bill0_3_8",
    )
    play(orphans, "live3mayWin")
    play(orphans + "北食糊", "printedorphans", "printedfaan13")

    east = "開枱000007摸打一筒摸打三筒摸打三筒摸打九筒摸打五索摸打七索摸打北摸打七筒摸打四索摸打中摸打三萬摸打八索摸打四萬北食糊"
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
    assert play("#000007#三番起糊東圈開枱" + east[8:] + "埋單") == configured
    # A typed win locks the wall. Extra moves remain editable and Undo
    # removes them individually. Settlement can happen only once.
    won = "play088423 d xR wwin"
    for extra in (" d", " x1m", " pass", " wwin", " d x1m pass"):
        assert play(won + extra) == play(won, "remain81", "plus2")
    paid = play(won + " b", "bill0_2_2")
    assert play(won + " b b d") == paid
    assert play(won + " d u u") == play("play088423 d xR", "live2mayWin")
    # South exposed three South winds and won on North's discard.
    play("開枱699124摸打三索摸打一萬埋單", "open1_p28", "out1_3_1", "bill1_3_1")
    # South cannot call 上 and immediately discard that same 八索.
    play(
        "開枱114摸打一索摸打五筒摸打二索摸打南摸打東摸打六萬摸打九萬摸打八索",
        "status5_2_False",
    )
    # The standalone interpretation has no seat or round information.
    loose = [int(g[4:]) for g in play(east) if g.startswith("face")]
    assert loose.count(27) == 3
    plain = "".join(TILES[i] for i in loose[:-1]) + "食" + TILES[loose[-1]]
    assert "faan1" in shape(plain)[0] and "seatWind" not in shape(plain)[0]

    # A North pung shifts the last draw to East. Only the discard ends play.
    wall = deal("000032")[1]
    last_draw = "開枱000032摸打一萬北碰打六筒" + "".join(
        "摸打" + TILES[t] for t in wall[7:83:4]
    )
    play(last_draw + "摸", "remain0", "status4_-1_False")
    play(last_draw + "摸打" + TILES[wall[-1]], "remain0", "status8_-1_False")

    for seed, call in (("000004", "上四索五索六索"), ("000062", "北碰")):
        last = "開枱" + seed + "".join("摸打" + TILES[t] for t in deal(seed)[1][::4])
        play(last, "remain0", "status8_-1_False")
        play(last + call, "invalid")
        assert play(last + call + "返去") == play(last)

    final = "開枱000001摸打一萬摸打四索摸打七索摸打八索摸打七索摸打九索摸打九索摸打西摸打發摸打發摸打白摸打八索摸打七萬摸打四筒摸打二萬摸打三索摸打四索摸打白摸打中摸打五索摸打九萬"
    play("三番起糊" + final, "status8_-1_False")
    play(final, "remain0", "live3mayWin", "passHint")
    play(final + "過", "status8_-1_False")
    play(final + "北食糊埋單", "printedclaimed", "bill0_3_2")
    for r in (repeat, orphans + "北食糊", east, final + "北食糊"):
        inventory(r)


def runtime_cases():
    # The six-digit opening must not be captured by the older three-digit one.
    for seed in ("000", "999", "852999", "000033", "123456"):
        name = "開枱" + seed
        assert play(name) == play(
            "開局" + "".join("零一二三四五六七八九"[int(c)] for c in seed)
        )
        hands, wall = deal(seed)
        opened = play(name + "摸睇牌", "remain83")
        for q, rack in enumerate(hands):
            prefix = f"hand{q}_" if q else "face"
            got = [int(g[len(prefix) :]) for g in opened if g.startswith(prefix)]
            assert sorted(got) == sorted(list(rack) + ([] if q else wall[:1]))
    south = "開枱033摸打一萬"
    play(south, "status1_22_False", "live1mayPung", "passHint", "remain82")
    play(south + "過", "remain80", "drawHint")
    assert "river1_22" not in play(south + "南碰", "remain82", "meldp22")
    assert play(south + "南碰返去") == play(south)
    assert play(south + "睇牌南碰") == play(south + "南碰睇牌")
    assert "live1mayPung" not in play("開枱033摸打五索", "remain80")
    play(south + "南碰打九筒摸", "remain78", "meldp22")
    play("開枱043摸打七萬", "live2mayPung", "remain81")
    play("開枱144摸打三萬", "live3mayKong", "live3mayPung")
    play("開枱007摸打五萬", "mayChow")
    play("開枱007摸打五萬上四萬二萬三萬", "meldch1_3", "remain80")
    play("開枱043摸打七萬西碰", "remain81", "meldp30")
    play("開枱144摸打三萬北槓", "remain79", "meldk15", "face18")
    play("開枱198摸暗槓二筒", "remain82", "meldh10", "face11")
    added = "開枱003256摸打一萬北碰打五萬摸加槓八萬"
    play(added, "melda7", "remain75", "face30")
    for bad in (
        "開枱123南碰",
        "開枱123摸摸",
        "開枱123摸打東",
        "開枱123摸打白西食糊",
        "開枱007摸打五萬上五萬三萬四萬",
    ):
        play(bad, "invalid")
    # These are input records, never passed to the game compiler.
    four = "開枱000002摸打西摸打一筒上四索三索五索打四萬南碰打九索摸打八索摸打四索北碰打八筒南碰"
    play(four, "meldch20_21", "meldp30", "meldp27", "meldp12", "remain63")
    own = "開枱000003摸打中摸打一萬上五萬四萬六萬打九筒上七萬八萬九萬打四筒摸打三索摸打六萬摸打六索上四筒二筒三筒打九萬摸打一索摸打八筒摸打一萬摸"
    settled = play(
        own + "埋單", "printedwin", "printedruns", "printedfaan2", "bill0_0_2"
    )
    low = "三番起糊" + own
    assert "finishwin" not in play(low, "printedshortHand")
    for suffix in ("食糊", "埋單", "食糊埋單"):
        play(low + suffix, "invalid")
    play(low + "打四筒", "remain39")
    assert play("#000003#開枱" + own[8:] + "埋單") == settled
    ron = "開枱000000摸打東上五筒四筒六筒打西摸打中摸打一筒摸打西摸打南摸打九筒摸打西摸打東摸打九索摸打二萬摸打五萬摸打三筒摸打一萬摸打發摸打五筒西碰打九萬摸打白摸打九索摸打四萬西食糊"
    play(ron + "埋單", "printedclaimed", "printedfaan0", "bill0_2_0")
    bot = "開枱001932摸打中摸打中摸打五筒摸打七筒摸打八萬摸打七索摸打七索摸打三萬摸打二萬摸打七萬摸打二筒摸打八筒摸打七索摸打西摸打八筒摸打一萬摸打六筒摸打發"
    play(bot, "status7_19_True", "remain12")
    loss = "開枱004823摸打一筒摸打七萬摸打二萬摸打南摸打南摸打一筒摸打六索摸打五筒摸打九筒摸打五索摸打西摸打九索摸打六筒摸打二索摸打西摸打七索摸打發摸打發摸打四萬"
    play("二番起糊" + loss, "status7_3_False")
    play("三番起糊" + loss, "remain8", "drawHint")
    play(loss, "status7_3_False", "remain11")
    for record in (bot, loss):
        finished = play(record)
        for extra in ("摸", "埋單", "摸打一萬摸", "過摸", "摸打白摸打二筒", "摸南碰"):
            assert play(record + extra) == finished
        assert play(record + "返去") != finished
        assert play("#" + record[2:8] + "#開枱" + record[8:] + "摸") == finished
    # Discard the draw each time, advancing the entire wall without calls.
    empty = "開枱123" + "".join("摸打" + TILES[t] for t in deal("123")[1][::4])
    play(empty, "remain0", "status8_-1_False")
    play(empty + "摸", "invalid")
    for rec in (
        south,
        south + "過",
        south + "南碰",
        south + "南碰打九筒摸",
        "開枱043摸打七萬西碰",
        "開枱007摸打五萬上四萬二萬三萬",
        "開枱144摸打三萬北槓",
        "開枱198摸暗槓二筒打三筒摸",
        added,
        four,
        own,
        ron,
        bot,
        loss,
        empty,
    ):
        inventory(rec)


def check():
    # All standalone examples, including English, replays and scoring,
    # must work unchanged with the installed font.
    verify(FONT)
    english_cases()
    legality_cases()
    settings_cases()
    rule_cases()
    rejection_cases()
    priority_cases()
    original_priority_cases()
    runtime_cases()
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
        inventory("開枱" + seed)
        inventory("開枱" + seed + "摸")
    start = "開枱852"
    assert play(start) == play("開局八五二") == play(start + "摸打二筒返去返去")
    assert play(start + "摸") == play(start + "摸打白返去")
    assert play(start + "摸打發過過過") == play(start + "摸打發摸")
    assert play(start + "睇牌摸打發") == play(start + "摸打發睇牌")
    for bad in ["摸打白", "摸摸", "打發", "摸食糊", "摸打二筒碰", "摸打二筒食糊"]:
        play(start + bad, "invalid")
    # The initial deal has no replies to any of the three offers.
    first = start + "摸打二筒"
    play(first, "river1_32", "river2_27", "river3_33", "remain80", "drawHint")
    play(first + "摸", "remain79", "face24")
    assert play(first + "摸返去") == play(first)
    # The same wall must stop or continue according to the actual discard.
    pair = "開枱134634摸打"
    play(pair + "白", "remain82", "mayPung", "mayKong", "passHint")
    assert "mayKong" not in play(pair + "東", "remain82", "mayPung")
    # South takes West's 西 so play doubles back before reaching North.
    play(pair + "白過", "open1_p29", "remain79", "drawHint")
    west = "開枱134634摸打五萬碰東打六索摸打八筒摸打白摸打六索摸打東摸打四筒摸打六索摸打九索摸打五萬"
    play(west, "status2_6_False", "mayPung", "passHint", "remain49")
    play(west + "過", "status3_28_False", "drawHint", "remain48")
    pung = west + "碰七萬"
    play(pung, "meldp6", "meldp27")
    assert play(pung) == play(west + "碰")
    multi = (
        start
        + "摸打五索摸打二筒摸打七索摸打八索摸打三筒摸打三筒上九筒七筒八筒打八萬摸打發"
    )
    play(multi, "mayPung", "passHint", "remain53")
    play(multi + "過", "mayChow", "drawHint", "remain51")
    chow = multi + "過上七索六索八索"
    play(chow, "meldch23_24")
    win = start + "摸打二筒摸打七筒摸打八筒摸打發摸打白食糊"
    play(win[:-2], "mayWin", "status1_26_False", "remain66")
    play(win[:-2] + "過", "status3_13_False", "drawHint", "remain62")
    play(
        win,
        "printedruns",
        "printedclosed",
        "printedclaimed",
        "printedfaan2",
        "plus2",
        "sealSpot3",
    )
    play(win + "埋單", "bill0_1_2")
    assert play(win + "摸") == play(win)
    assert play(win + "埋單打九萬埋單") == play(win + "埋單")
    own = "開枱591633摸打九筒摸打四索摸打北摸打白摸打四索摸"
    play(own, "printedwin", "printedfaan3", "plus3")
    play(own + "食糊埋單", "bill0_0_3")
    loss = "開枱224摸打二萬摸打七萬摸打七萬摸打八萬摸打九萬摸打一筒"
    play(loss + "埋單", "bill3_0_2")
    bot_kong = "開枱114摸打一索摸打東摸打西摸打三筒摸打九萬摸打五筒"
    after = play(bot_kong, "open1_k13", "remain61")
    assert "river0_13" not in after
    # The replacement 三萬 becomes South's third copy.
    assert play(bot_kong + "睇牌").count("hand1_2") == 3
    run = "開枱699124摸打七萬"
    play(run, "open1_ch5_6", "mayPung", "remain83")
    play(run + "過", "remain81", "drawHint")
    stolen = "開枱006819摸打三筒"
    closed = play(stolen, "open3_p11", "remain83", "river3_12")
    assert not any(g.startswith("river0_") for g in closed)
    assert all(g.endswith("_34") for g in closed if g.startswith("hand"))
    assert play(stolen + "返去") == play("開枱006819摸")
    open_win = stolen + "摸打二筒摸打西摸打九筒"
    play(open_win + "埋單", "out3_3_1", "bill3_3_1")
    chain = "開枱002摸打七索摸打白摸打五萬摸打二萬"
    play(chain, "open1_p31", "open2_k26", "open3_ch19_21", "remain65")
    kong = "開枱134634摸打白槓東"
    play(kong, "meldk27", "face18", "remain81")
    empty = "開枱036摸打四筒摸打二萬摸打七萬摸打二筒摸打一索摸打一索摸打一筒摸打九萬上三索四索五索打八索摸打一索摸打一筒摸打發上五萬四萬六萬打三索摸打一萬摸打三萬摸打三筒摸打西摸打六筒摸打北摸打七索摸打北摸打東"
    play(empty, "remain0", "status8_-1_False")
    play(empty + "埋單", "bill0_0_-1")
    for record in (
        bot_kong,
        run,
        run + "過",
        stolen,
        open_win,
        chain,
        first,
        west,
        west + "過",
        west + "碰",
        win,
        own,
        loss,
        pung,
        chow,
        kong,
        empty,
    ):
        inventory(record)
    print(
        "Passed all deals, draw and discard, undo, reveal, rejected moves, calls, wins, payments, draw game and tile counts."
    )


if __name__ == "__main__":
    check()
