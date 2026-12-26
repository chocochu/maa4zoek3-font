"""Compare the shaped table to the existing wall plus a list-based game."""

from collections import Counter
from random import Random
from subprocess import check_output

import uharfbuzz as hb

from maa4zoek3 import ROOT

TABLE = hb.Font(hb.Face((ROOT / "experiments/table/maa4zoek3Table.ttf").read_bytes()))
WALL = ROOT / "experiments/wall/maa4zoek3Wall.ttf"


def shape(font, text, peek=False):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, {"ss01": peek})
    return [
        font.glyph_to_string(g.codepoint) for g in buf.glyph_infos
    ], buf.glyph_positions


def replay(seed, moves, tests):
    wall = check_output(
        ["hb-shape", "--no-positions", "--no-clusters", WALL, "開牌" + seed], text=True
    )
    deck = [int(g[4:]) for g in wall.strip()[1:-1].split("|")]
    stock = Counter(deck)
    assert stock == Counter({i: 4 for i in range(34)})
    hands = [[] for _ in range(4)]
    rivers = [[] for _ in range(4)]
    for count in [4, 4, 4, 1]:
        for hand in hands:
            for _ in range(count):
                hand.append(deck.pop(0))
    text = "開枱" + seed + "".join(chr(9312 + i) for i in moves)
    for turn in range(len(moves) + 1):
        for seat, reveal in tests(turn):
            TABLE.set_variations({"TURN": turn, "SEAT": seat, "OPEN": reveal})
            names, positions = shape(TABLE, text)
            assert names[0] == f"compass{seat}_{turn % 4 if deck else 4}", (
                text,
                turn,
                seat,
                names[0],
            )
            assert (
                names[-1] == "advance" and sum(g.x_advance for g in positions) == 10800
            )
            assert names[105 + turn * 2] == f"left{turn}"
            expected = {}
            for i in range(4):
                q = (i - seat) % 4
                for slot, t in enumerate(hands[i]):
                    expected[f"baseh{q}_{slot}"] = (
                        f"hand{q}_{t if reveal or q == 0 else 34}"
                    )
                for slot, t in enumerate(rivers[i]):
                    expected[f"baser{q}_{slot}"] = f"river{q}_{t}"
            for slot, t in enumerate(deck, turn):
                side = (slot // 21 - seat) % 4
                expected[f"basew{side}_{slot % 21}"] = f"wall{side}_{t}"
            cells = {}
            for i, anchor in enumerate(names):
                if anchor.startswith("base"):
                    cells[anchor] = names[i + 1]
                    pos = positions[i + 1]
                    assert 0 < pos.x_offset < 10800 and abs(pos.y_offset) < 5400
            assert len(names) == 275 and cells == expected, (
                seed,
                turn,
                seat,
                reveal,
                list(cells.items() - expected.items())[:4],
            )
            if reveal:
                assert Counter(int(g.split("_")[1]) for g in cells.values()) == stock
            peek = shape(TABLE, text, True)[0]
            assert peek == ([f"face{deck[0]}"] if deck else []), (turn, peek[:3])
        if turn < len(moves):
            draw = deck.pop(0)
            seat = turn % 4
            slot = moves[turn]
            if slot < 13:
                hands[seat][slot], draw = draw, hands[seat][slot]
            rivers[seat].append(draw)


def check():
    rng = Random(852)

    def all_views(_):
        return [(s, k) for s in range(4) for k in range(2)]

    replay("852", [rng.randrange(14) for _ in range(84)], all_views)
    for seed, choices in [
        ("001234", [0] * 84),
        ("000", [13] * 84),
        ("999999", []),
        ("852", []),
        ("123", [1, 2, 4]),
        ("104", list(range(14))),
    ]:
        replay(seed, choices, all_views if len(choices) < 4 else lambda t: [(t % 4, 1)])
    print(
        "All 85 positions × 4 seats × 2 visibility modes passed, plus repeated slots, instant discards, leading zeros and the empty wall."
    )


if __name__ == "__main__":
    check()
