"""Run the generated font through HarfBuzz and compare it to a recursive solver."""

from collections import Counter
from random import Random
from subprocess import run

from fontTools.ttLib import TTFont

from maa4zoek3 import ROOT
from maa4zoek3.hand import MAX_DISCARDS, SEALS
from maa4zoek3.tiles import WIDTH
from maa4zoek3.vocabulary import ALIASES, TILES, names


def wins(tiles, runs_only=False):
    counts = Counter(tiles)
    if max(counts.values()) > 4:
        return False

    def melds(rest):
        if not rest:
            return True
        t = min(rest)
        if not runs_only and rest[t] >= 3 and melds(rest - Counter({t: 3})):
            return True
        return (
            t < 27
            and t % 9 < 7
            and rest[t + 1]
            and rest[t + 2]
            and melds(rest - Counter([t, t + 1, t + 2]))
        )

    return any(n >= 2 and melds(counts - Counter({t: 2})) for t, n in counts.items())


def verdict(tiles, groups=(), replacement=False):
    """Independent reference over actual tile lists and fixed melds."""
    all_tiles = list(tiles) + [t for group in groups for t in group]
    counts = Counter(all_tiles)
    ends = {0, 8, 9, 17, 18, 26}
    honours = set(range(27, 34))
    if not groups and set(tiles) == ends | honours:
        return ["orphans", "closed", "win"]
    if max(counts.values()) > 4:
        return ["tooManyCopies"]
    if not wins(tiles):
        return ["notWon"]
    result = []
    if replacement:
        result.append("replacement")
    suit = tiles[-1] // 9
    if (
        suit < 3
        and not groups
        and all(t // 9 == suit for t in tiles)
        and Counter(t % 9 for t in tiles) >= Counter([0, 0, *range(9), 8, 8])
    ):
        result.append("gates")
    if all(len(set(g)) == 3 for g in groups) and wins(tiles, True):
        result.append("runs")
    if not groups:
        result.append("closed")
    if sum(len(g) == 4 for g in groups) == 4:
        result.append("fourKongs")
    if all(len(set(g)) == 1 for g in groups) and all(
        n in (2, 3) for n in Counter(tiles).values()
    ):
        result.append("triples")
        if not groups:
            result.append("hiddenPungs")
    suits = {t // 9 for t in all_tiles if t < 27}
    has_honours = bool(honours.intersection(counts))
    if len(suits) == 1:
        result.append("mixed" if has_honours else "pure")
    if not suits:
        result.append("honours")
    if suits and set(counts) <= ends | honours:
        result.append("mixedEnds" if has_honours else "ends")
    for i, name in enumerate(("redSet", "greenSet", "whiteSet"), 31):
        if counts[i] >= 3:
            result.append(name)
    for name, little, indices in [
        ("dragons", "littleDragons", range(31, 34)),
        ("winds", "littleWinds", range(27, 31)),
    ]:
        if all(counts[t] >= 3 for t in indices):
            result.append(name)
        elif (
            all(counts[t] >= 2 for t in indices)
            and sum(counts[t] == 2 for t in indices) == 1
        ):
            result.append(little)
    return result + ["win"]


def call_cases(cases):
    def line(rack):
        return "".join(TILES[t] for t in rack)

    def faces(rack):
        return [f"face{i}" for i in rack]

    def trial(group, op, cmd, name):
        # Vary ranks, pair and suit independently of the called set.
        used = set(group)
        start = next(i for i in [0, 9, 18] if i // 9 != group[0] // 9)
        rack = list(range(start, start + 9))
        eye, spare = [t for t in range(27, 34) if t not in used][:2]
        kong = len(group) == 4
        held = rack + [eye] + group[1:] + ([] if kong else [spare])
        text = line(held) + op + cmd
        after = rack + [eye] + ([] if kong else [spare])
        cases[text] = faces(after) + [name]
        if not kong:
            text += "打" + TILES[spare]
        after = rack + [eye]
        for t in (eye, spare):
            cases[text + "摸" + TILES[t]] = (
                faces(after) + [name, f"face{t}"] + verdict(after + [t], [group], kong)
            )

    for i, t in enumerate(TILES):
        trial([i] * 3, "碰", t, f"meldp{i}")
        trial([i] * 4, "槓", t, f"meldk{i}")
    for start in range(27):
        if start % 9 > 6:
            continue
        for claimed in range(start, start + 3):
            other = [t for t in range(start, start + 3) if t != claimed]
            for order in (other, other[::-1]):
                group = [claimed, *order]
                trial(group, "上", line(group), f"meldch{start}_{claimed}")
    base = list(range(9)) + [27]
    for action, g in [
        ("中中中摸中暗槓中", "h"),
        ("東中中碰中打東摸中加槓中", "a"),
    ]:
        cases[line(base) + action + "摸東"] = faces(base) + [
            f"meld{g}31",
            "face27",
            "replacement",
            "mixed",
            "redSet",
            "win",
        ]
    cases[
        "一萬二萬四萬五萬六萬七萬中中東東東五筒九索上三萬一萬二萬打九索碰中打五筒槓東摸七萬"
    ] = faces([3, 4, 5, 6]) + [
        "meldch0_2",
        "meldp31",
        "meldk27",
        "face6",
        "replacement",
        "mixed",
        "redSet",
        "win",
    ]
    cases[
        "1m 2m 4m 5m 6m 7m R R E E E 5p 9s chow 3m 1m 2m discard 9s pung red discard 5p kong east draw 7m"
    ] = cases[
        "一萬二萬四萬五萬六萬七萬中中東東東五筒九索上三萬一萬二萬打九索碰中打五筒槓東摸七萬"
    ]
    cases[
        "一萬一萬一萬九萬九萬九萬東東東發發發中槓一萬摸北打北槓九萬摸北打北槓東摸北打北槓發摸中"
    ] = [
        "face31",
        "meldk0",
        "meldk8",
        "meldk27",
        "meldk32",
        "face31",
        "replacement",
        "fourKongs",
        "triples",
        "mixed",
        "mixedEnds",
        "greenSet",
        "win",
    ]
    # Four runs are possible if the 111 can be broken up. Locking it must
    # change both the legal decompositions and the exposed/closed status.
    cases["一萬一萬二萬二萬二萬三萬三萬三萬四萬五萬六萬七萬東碰一萬打東摸七萬"] = faces(
        [1, 1, 1, 2, 2, 2, 3, 4, 5, 6]
    ) + ["meldp0", "face6", "pure", "win"]
    for rack in [
        [0, 1, 2] * 3 + [3, 4, 5, 6, 6],
        [0] * 3 + [8] * 3 + [9] * 3 + [17] * 3 + [18] * 2,
        [27, 28, 29, 30] * 3 + [33, 33],
        [27, 28, 29, 31] * 3 + [30, 30],
        [0, 8, 31, 32] * 3 + [33, 33],
        [0, 8, 27, 32] * 3 + [31, 31],
        [0, 3, 6, 8] * 3 + [7, 7],
    ]:
        cases[line(rack[:-1]) + "摸" + TILES[rack[-1]]] = faces(rack) + verdict(rack)
    # Winning on a discard exposes the final triplet, but not a pair.
    for tail, claimed in [([6, 6, 8, 8], 6), ([6, 6, 6, 8], 8)]:
        rack = [0] * 3 + [2] * 3 + [4] * 3 + tail
        cases[line(rack) + "食" + TILES[claimed]] = (
            faces(rack + [claimed])
            + ["closed", "triples"]
            + (["hiddenPungs"] if claimed == 8 else [])
            + ["pure", "claimed"]
        )
    cases[
        "一萬二萬四萬五萬六萬七萬中中東東東五筒九索上三萬一萬二萬打九索碰中打五筒食七萬"
    ] = faces([3, 4, 5, 6, 27, 27, 27]) + [
        "meldch0_2",
        "meldp31",
        "face6",
        "mixed",
        "redSet",
        "claimed",
    ]
    # Legal open win with no pattern bonus and no minimum faan.
    cases[
        "一萬二萬四萬五萬六萬七筒八筒九筒東東東五索九索上三萬一萬二萬打九索食五索"
    ] = faces([3, 4, 5, 15, 16, 17, 27, 27, 27, 22]) + [
        "meldch0_2",
        "face22",
        "claimed",
    ]
    # The exposed pung has already used three copies of the red dragon.
    cases["一萬一萬一萬四萬五萬六萬七萬八萬九萬中中中東碰中打東摸中"] = faces(
        [0, 0, 0, 3, 4, 5, 6, 7, 8, 31]
    ) + ["meldp31", "uni6478", "uni932F"]
    # All of these used to turn into scored hands, even though the move
    # immediately after the call was illegal or a fifth copy was drawn.
    for suffix in (
        "碰中打中摸東",
        "碰中加槓中摸東",
        "上四萬二萬三萬打一萬摸東",
        "上四萬三萬二萬打一萬摸東",
        "上四萬二萬三萬打四萬摸東",
    ):
        cases[line(base[:-1]) + "中中中東" + suffix] = None
    cases["1m 2m 3m 4m 5m 6m 7m 8m 9m R R R R E discard R draw R discard R draw E"] = (
        None
    )
    cases["1m 2m 3m 4m 5m 6m 7m 8m 9m R R R E pung R add kong R draw E"] = None
    for bad in [
        "碰東",
        "槓東",
        "上一萬二萬九萬",
        "上九萬七萬八筒",
        "上東南西",
        "上二萬一萬三萬打三萬摸中",
        "摸四萬加槓中摸東",
        "摸四萬暗槓中摸東",
    ]:
        cases[line(base) + "中中白" + bad] = None


def record_cases(cases):
    def faces(hand):
        return [f"face{i}" for i in hand]

    rng = Random(619)
    # Compare every prefix, including intermediate 13-tile positions and
    # repeated copies, with a list replay independent of the font.
    for trial in range(24):
        wall = list(range(34)) * 4
        rng.shuffle(wall)
        rack = wall[:14]
        text = (
            "".join(TILES[t] for t in rack[:13])
            + ("摸" if trial % 2 else "")
            + TILES[rack[-1]]
        )
        for draw in wall[14 : 14 + MAX_DISCARDS]:
            cut = rng.choice(rack)
            text += "打" + TILES[cut]
            rack.pop(len(rack) - 1 - rack[::-1].index(cut))
            cases[text] = faces(rack)
            text += "摸" + TILES[draw]
            rack.append(draw)
            cases[text] = faces(rack) + verdict(rack)

    hand = [0, 1, 2, 12, 13, 14, 19, 20, 26, 31, 31, 31, 32, 32]
    start = "".join(TILES[i] for i in hand)
    cases[start + "打東摸四索"] = faces(hand) + [
        "uni6253",
        "face27",
        "uni6478",
        "face21",
    ]
    cases[
        "1m 2m 3m 4p 5p 6p 2s 3s 9s R R R G G discard 9s draw north discard north draw 4s"
    ] = faces(hand[:8] + hand[9:] + [21]) + ["closed", "redSet", "win"]
    bases = [
        [0, 8, 9, 17, 18, 26, *range(27, 34)],
        [31, 32, 33] * 3 + [0, 1, 2, 27],
        [27, 28, 29, 30] * 3 + [33],
    ]
    bases += [[9 * s + i for i in [0, 0, *range(9), 8, 8]] for s in range(3)]
    for base in bases:
        rng.shuffle(base)
        for draw in range(34):
            line = "".join(TILES[i] for i in base) + "摸" + TILES[draw]
            cases[line] = faces(base + [draw]) + verdict(base + [draw])
    # Same final tiles, but only the self-draw qualifies without nine waits.
    cases["一萬一萬二萬三萬四萬五萬五萬六萬七萬八萬九萬九萬九萬摸一萬"] = faces(
        [0, 0, 1, 2, 3, 4, 4, 5, 6, 7, 8, 8, 8, 0]
    ) + ["gates", "closed", "pure", "win"]
    cases["一萬一萬二萬三萬四萬五萬五萬六萬七萬八萬九萬九萬九萬食一萬"] = faces(
        [0, 0, 1, 2, 3, 4, 4, 5, 6, 7, 8, 8, 8, 0]
    ) + ["closed", "pure", "claimed"]
    cases["一萬一萬一萬二萬三萬四萬五萬六萬七萬八萬九萬九萬九萬食五萬"] = faces(
        [0, 0, *range(9), 8, 8, 4]
    ) + ["gates", "closed", "pure", "claimed"]
    cases["二萬二萬二萬三筒三筒三筒四索四索四索五索五索五索南食南"] = faces(
        [1] * 3 + [11] * 3 + [21] * 3 + [22] * 3 + [28, 28]
    ) + ["closed", "triples", "hiddenPungs", "claimed"]
    cases["一萬九萬一筒九筒一索九索東南西北中發發三筒打三筒摸白"] = faces(
        [0, 8, 9, 17, 18, 26, *range(27, 33), 32, 33]
    ) + ["orphans", "closed", "win"]


def winning_patterns(tiles, groups, outcome, seat=None, wind=None, replacement=False):
    """Use the last tile as the winning tile, with wind faces numbered 27–30."""
    counts = Counter([*tiles, *(t for group in groups for t in group)])
    patterns = verdict(tiles, groups, replacement)
    assert patterns.pop() == "win", (tiles, groups)
    if outcome == "claimed":
        if counts[tiles[-1]] == 3 and "hiddenPungs" in patterns:
            patterns.remove("hiddenPungs")
        if "gates" in patterns and not all(
            wins(tiles[:-1] + [tile])
            for tile in range(tiles[-1] // 9 * 9, tiles[-1] // 9 * 9 + 9)
        ):
            patterns.remove("gates")
    for t, bonus in ((seat, "seatWind"), (wind, "roundWind")):
        if t is not None and counts[t] >= 3:
            patterns.append(bonus)
    return patterns + [outcome]


def reference_score(hand):
    # Independently score the expected decomposition, using the combined
    # dragon values rather than the individual additions used in the font.
    if any(k in hand for k in ("winds", "fourKongs", "ends", "orphans", "gates")):
        return 13
    if "honours" in hand:
        return 10
    value = 2 if "replacement" in hand else int("win" in hand)
    if "dragons" in hand:
        value += 8
    elif "littleDragons" in hand:
        value += 5
    else:
        value += sum(t in hand for t in ("redSet", "greenSet", "whiteSet"))
    value += int("seatWind" in hand) + int("roundWind" in hand)
    value += int("closed" in hand) + int("runs" in hand)
    value += 3 * sum(t in hand for t in ("triples", "mixed", "mixedEnds"))
    value += 7 * int("pure" in hand) + 8 * int("hiddenPungs" in hand)
    return min(13, value)


def verify_score_only(path):
    # Literal scores catch double counting and distinguish chicken hands
    # (a visible zero) from incomplete hands (no glyph at all).
    cases = {
        "10k 2m 3m 3p 4p 5p 1s 2s 3s R R R green green": 2,
        "一萬二萬三萬三筒四筒五筒一索二索三索中中中發發": 2,
        "一萬二萬三萬三筒四筒五筒一索二索三索中中中發摸發": 3,
        "中一萬九萬一筒九筒一索九索東南西北中發白": 13,
        "一萬一萬二萬三萬四萬五萬五萬六萬七萬八萬九萬九萬九萬一萬": 13,
        "一萬二萬三萬三筒四筒五筒一索二索三索中中中發白": None,
        "一萬二萬三萬三筒四筒五筒一索二索三索中中中發發白": None,
        "一萬二萬四萬五萬六萬七筒八筒九筒東東東五索九索上三萬一萬二萬打九索食五索": 0,
        "中中發發發白白一萬二萬三萬四筒五筒東碰中打東食六筒": 5,
        "中中發發發白白白一萬二萬三萬四筒東碰中打東食四筒": 8,
        "1m 2m 4m 5m 6m 7m R R E E E 5p 9s chow 3m 1m 2m discard 9s pung red discard 5p kong east draw 7m": 6,
        "東東東南南南西西西中中中發摸發": 10,
        "東東東南南南西西西北北北發摸發": 13,
        "一萬一萬一萬三萬三萬三萬五萬五萬五萬七萬七萬九萬九萬食七萬": 11,
        "一萬一萬一萬三萬三萬三萬五萬五萬五萬七萬七萬九萬九萬摸七萬": 13,
        "一萬一萬一萬三萬三萬三萬五萬五萬五萬七萬七萬九萬九萬摸東": None,
        "一萬一萬一萬三萬三萬三萬五萬五萬五萬七萬七萬九萬九萬": None,
    }
    lines = run(
        ["hb-shape", str(path), "--no-clusters", "--features=ss06"],
        input="\n".join(cases) + "\n",
        capture_output=True,
        text=True,
        check=True,
    ).stdout.splitlines()
    for (text, total), line in zip(cases.items(), lines, strict=True):
        expected = "" if total is None else f"[faan{total}+{WIDTH}]"
        assert line == expected, (text, line, expected)
    return len(cases)


def verify(path=ROOT / "fonts/maa4zoek3.ttf"):
    # Check the actual engraving, independent of the shared tile body.
    with TTFont(path) as font:
        for i, tile in enumerate(TILES):
            name = f"face{i}"
            shape = font["glyf"][name]
            assert 0 < shape.xMin < shape.xMax < WIDTH, tile
            assert -44 < shape.yMin < shape.yMax < 852, tile
            inks = {layer.name for layer in font["COLR"].ColorLayers[name]}
            assert all(part.glyphName in inks for part in shape.components), tile

    cases = {
        word: ["face" + target[4:]]
        for word, target in names()
        if target.startswith("tile")
    }
    for key, value in ({t: t for t in TILES} | ALIASES).items():
        cases[key] = [f"face{TILES.index(value)}"]
    for i, word in enumerate(
        ["one", "two", "three", "four", "five", "six", "seven", "eight", "nine"]
    ):
        rank = i + 1
        for suit, (suffix, name) in enumerate(
            [("m", "character"), ("p", "dot"), ("s", "bamboo")]
        ):
            for value in [
                f"{rank}{suffix}",
                f"{rank} {name}",
                f"{word} {name}".title(),
            ]:
                cases[value] = [f"face{suit * 9 + i}"]
        for value in [
            str(rank * 10000),
            f"{rank * 10000:,}",
            f"{rank * 10}k",
            f"{rank * 10}K",
            f"{rank}w",
        ]:
            cases[value] = [f"face{i}"]
    for i, word in enumerate(
        ["east", "south", "west", "north", "red", "green", "white"]
    ):
        for value in [
            word,
            word.upper(),
            word.title() + (" Wind" if i < 4 else " Dragon"),
        ]:
            cases[value] = [f"face{27 + i}"]
    cases["1m2p3s E S W N R G Wh"] = [f"face{i}" for i in [0, 10, 20, *range(27, 34)]]
    cases["1wan 2tung 3sok 4 dots 5 bams"] = [
        "face0",
        "face10",
        "face20",
        "face12",
        "face22",
    ]
    cases["3s S south 10k20k30k"] = [
        "face20",
        "face28",
        "face28",
        "face0",
        "face1",
        "face2",
    ]
    cases["一萬3s10k20k"] = ["face0", "face20", "face0", "face1"]
    rng = Random(42)
    triples = [[i] * 3 for i in range(34)] + [
        [i, i + 1, i + 2] for i in range(27) if i % 9 < 7
    ]
    for _ in range(600):
        tiles = [t for meld in rng.choices(triples, k=4) for t in meld] + [
            rng.randrange(34)
        ] * 2
        rng.shuffle(tiles)
        for draw in [tiles[-1], rng.randrange(34)]:
            tiles[-1] = draw
            text = "".join(TILES[t] for t in tiles[:13]) + "摸" + TILES[draw]
            faces = [f"face{t}" for t in tiles]
            outcome = verdict(tiles)
            cases[text] = faces + outcome
            # Same shape, no declared source or self-draw bonus.
            cases[text.replace("摸", "")] = faces + [
                "complete" if glyph == "win" else glyph for glyph in outcome
            ]
    sample = "一萬二萬三萬三筒四筒五筒一索二索三索中中中發摸發"
    cases[sample] = [
        f"face{i}" for i in [0, 1, 2, 11, 12, 13, 18, 19, 20, 31, 31, 31, 32, 32]
    ] + ["closed", "redSet", "win"]
    english = "10k 2m 3m 3p 4p 5p 1s 2s 3s R R R green draw "
    cases[english + "green"] = cases[sample]
    cases[english + "white"] = cases[sample][:-4] + ["face33", "notWon"]
    for text in ["東" + sample, sample + "東", sample[2:], "一萬" * 13 + "摸一萬"]:
        cases[text] = None
    bare = sample.replace("摸", "")
    for text in [
        "東" + bare,
        bare + "東",
        bare + "摸",
        "摸" + bare,
        bare + "打東",
        bare[:-1],
    ]:
        cases[text] = None
    # A complete deal can still be replayed as the start of a longer record.
    cases[bare + "打發摸發"] = cases[sample]
    record_cases(cases)
    call_cases(cases)
    # Compare the actual glyphs to unshaped text to catch partial matches.
    plain = (
        "s 3k 100000 110k 10000th 10km 11m 0p northeast eastern credit redwood drawing"
    )
    command = ["hb-shape", str(path), plain]
    assert (
        run(command, capture_output=True, check=True).stdout
        == run([*command, "--features=-rlig"], capture_output=True, check=True).stdout
    )
    lines = run(
        ["hb-shape", str(path), "--no-clusters"],
        input="\n".join(cases) + "\n",
        capture_output=True,
        text=True,
        check=True,
    ).stdout.splitlines()
    scores = set()
    for (text, expected), line in zip(cases.items(), lines, strict=True):
        if expected is None:
            assert (
                not any(seal + "+" in line for seal in SEALS) and "faan" not in line
            ), (text, line)
        else:
            if expected[-1] in SEALS:
                n = reference_score(expected)
                scores.add(n)
                expected = [*expected, f"faan{n}"]
            copies = Counter()
            expected = expected.copy()
            for i, name in enumerate(expected):
                if name.startswith("face"):
                    copies[name] += 1
                    if copies[name] > 4:
                        expected[i] = name.replace("face", "excess")
            target = (
                "["
                + "|".join(
                    g
                    + (
                        "+2232"
                        if g.startswith("meld")
                        else "+1000"
                        if g.startswith("uni")
                        else "+744"
                    )
                    for g in expected
                )
                + "]"
            )
            assert line == target, (text, line, target)
    assert scores == set(range(14)), scores
    totals = verify_score_only(path)
    print(
        f"{len(lines)} hands and inputs checked, plus {totals} score-only checks. All totals from 0 to 13 covered."
    )


if __name__ == "__main__":
    verify()
