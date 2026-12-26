"""Make a fresh TextEdit pack. Never overwrite a saved game."""

from itertools import count
from pathlib import Path
from random import SystemRandom

COUNT = 24


def pack():
    seeds = SystemRandom().sample(range(1_000_000), COUNT)
    lines = [
        r"{\rtf1\ansi\deff0{\fonttbl{\f0 HelveticaNeue;}{\f1 maa4zoek3-Wide;}}",
        r"{\colortbl;\red3\green62\blue53;}",
        r"\vieww10400\viewh12900\uc0",
    ]
    for n, seed in enumerate(seeds, 1):
        lines.append(r"\pard\sb200\sa60\f0\fs24\cf1\b " + f"{n:02} / {COUNT}" + r"\b0")
        if n == 1:
            lines.append("    Type d after a hand to draw.")
        lines.append(r"\par\pard\f1\fs64\cf0 " + f"play[{seed}]")
        if n != COUNT:
            lines.append(r"\par")
    return "\n".join(lines) + "}\n"


if __name__ == "__main__":
    for n in count(1):
        dest = Path("Shuffled.rtf" if n == 1 else f"Shuffled-{n}.rtf")
        try:
            with dest.open("x", encoding="ascii") as file:
                file.write(pack())
        except FileExistsError:
            continue
        print(dest)
        break
