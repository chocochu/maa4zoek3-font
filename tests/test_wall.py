"""Check the independent wall font with HarfBuzz."""

from collections import Counter
from random import Random
from subprocess import run

from maa4zoek3 import ROOT

FONT = ROOT / "experiments/wall/maa4zoek3Wall.ttf"
TILES = [n + s for s in "萬筒索" for n in "一二三四五六七八九"] + list("東南西北中發白")


def shape(lines, font=FONT):
    output = run(
        ["hb-shape", str(font), "--no-clusters"],
        input="\n".join(lines) + "\n",
        capture_output=True,
        text=True,
        check=True,
    ).stdout.splitlines()
    return [[g.split("+")[0] for g in row[1:-1].split("|")] for row in output]


def check():
    rng = Random(133)
    # Check all three-digit seeds, plus a separate sample of longer seeds.
    seeds = [f"{i:03}" for i in range(1000)] + [
        f"{i:06}" for i in rng.sample(range(1000000), 100)
    ]
    walls = shape(["開牌" + s for s in seeds])
    stock = Counter({f"face{i}": 4 for i in range(34)})
    cases = {}
    for seed, wall in zip(seeds, walls, strict=True):
        assert Counter(wall) == stock, (seed, Counter(wall) - stock)
        cases["開枱" + seed] = wall[:13]
        if int(seed) % 31:
            continue
        # Randomly interleave requests until both ends meet, then overdraw.
        remaining = list(wall)
        record = "試牌" + seed
        expected = []
        while remaining:
            end = rng.choice([0, -1])
            record += "摸" if end == 0 else "補"
            expected.append(remaining.pop(end))
        cases[record + "摸補"] = expected + ["uni932F"] * 2
        rack = wall[:14]
        text = "開枱" + seed + "摸"
        for index in range(14, 38):
            discard = rng.choice(rack)
            rack.pop(len(rack) - 1 - rack[::-1].index(discard))
            text += "打" + TILES[int(discard[4:])]
            cases[text] = rack.copy()
            text += "摸"
            rack.append(wall[index])
    assert len(set(map(tuple, walls))) == len(seeds)
    assert shape(["開牌852", "開牌八五二"]) == [walls[852], walls[852]]
    for text, actual in zip(cases, shape(cases), strict=True):
        assert actual == cases[text], (text, actual[-10:], cases[text][-10:])
    # Concealed kong draws the very last tile. Throwing it away must
    # preserve the next front position.
    record = "開枱133摸暗槓五萬摸"
    wall = walls[133]
    assert wall[:14].count("face4") == 4 and wall[-1] != wall[14]
    prefix = [t for t in wall[:14] if t != "face4"] + ["meldh4"]
    assert shape([record, record + "打二索摸"]) == [
        prefix + [wall[-1], "nothing"],
        prefix + [wall[14], "nothing"],
    ]
    plain = [
        "一萬二萬三萬四筒五筒六筒二索三索九索中中中發發打九索摸北打北摸四索",
        "10k 2m 3m 3p 4p 5p 1s 2s 3s R R R green draw green",
        "開局85",
        "開局8520",
        "開局8520123",
    ]
    assert shape(plain) == shape(plain, ROOT / "fonts/maa4zoek3.ttf")
    print(
        f"{len(walls)} distinct complete walls, {len(cases)} deals, replay positions and exhaustion checks passed."
    )


if __name__ == "__main__":
    check()
