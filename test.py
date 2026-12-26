"""Run the generated font through HarfBuzz and compare it to a recursive solver."""

from collections import Counter
from random import Random
from subprocess import run

from build import ALIASES, ROOT, TILES


def wins(tiles):
    counts = Counter(tiles)
    if max(counts.values()) > 4:
        return False

    def melds(rest):
        if not rest:
            return True
        t = min(rest)
        if rest[t] >= 3 and melds(rest - Counter({t: 3})):
            return True
        return (
            t < 27
            and t % 9 < 7
            and rest[t + 1]
            and rest[t + 2]
            and melds(rest - Counter([t, t + 1, t + 2]))
        )

    return any(n >= 2 and melds(counts - Counter({t: 2})) for t, n in counts.items())


def verify():
    cases = {}
    for key, value in ({t: t for t in TILES} | ALIASES).items():
        cases[key] = [f"face{TILES.index(value)}"]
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
            cases[text] = [f"face{t}" for t in tiles] + [
                "win" if wins(tiles) else "nothing"
            ]
    sample = "一萬二萬三萬三筒四筒五筒一索二索三索中中中發摸發"
    cases[sample] = [
        f"face{i}" for i in [0, 1, 2, 11, 12, 13, 18, 19, 20, 31, 31, 31, 32, 32]
    ] + ["win"]
    for text in ["東" + sample, sample + "東", sample[2:], "一萬" * 13 + "摸一萬"]:
        cases[text] = None
    lines = run(
        ["hb-shape", str(ROOT / "Maajeuk.ttf"), "--no-clusters"],
        input="\n".join(cases) + "\n",
        capture_output=True,
        text=True,
        check=True,
    ).stdout.splitlines()
    for (text, expected), line in zip(cases.items(), lines, strict=True):
        if expected is None:
            assert "win" not in line, (text, line)
        else:
            target = (
                "["
                + "|".join(g + ("+0" if g == "nothing" else "+744") for g in expected)
                + "]"
            )
            assert line == target, (text, line, target)
    print(
        f"{len(lines)} checks passed including {sum('win' in line for line in lines)} wins"
    )


if __name__ == "__main__":
    verify()
