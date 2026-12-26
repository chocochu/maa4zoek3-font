"""English names and keyboard shortcuts for the existing 34 tile glyphs."""

from itertools import product
from string import ascii_letters, digits

from .calls import COMMANDS

NUMBERS = ["one", "two", "three", "four", "five", "six", "seven", "eight", "nine"]
SUITS = (
    "character characters char chars crack cracks wan maan man m c w",
    "dot dots circle circles tong tung pin p d t",
    "bamboo bamboos bam bams sok sou s b",
)
HONOURS = (
    "east",
    "south",
    "west",
    "north",
    "red",
    "green",
    "white",
)


HONOUR_KEYS = ("e", "S", "w", "n", "r", "g", "wh")
CODES = [f"{n}{suffix}" for suffix in "mps" for n in range(1, 10)] + list(HONOURS)


def names():
    for suit, words in enumerate(SUITS):
        for i, number in enumerate(NUMBERS):
            for word in words.split():
                tile = f"tile{suit * 9 + i}"
                yield str(i + 1) + word, tile
                if len(word) > 1:
                    yield f"{i + 1} {word}", tile
                    yield f"{number} {word}", tile
    for rank in range(1, 10):
        for amount in (f"{rank}0000", f"{rank}0,000", f"{rank}0k", f"{rank}0 k"):
            yield amount, f"tile{rank - 1}"
    for i, word in enumerate(HONOURS):
        yield word, f"tile{27 + i}"
        # Reserve lowercase s for bamboo codes. Only a capital S means South.
        yield HONOUR_KEYS[i], f"tile{27 + i}"
        yield word + (" wind" if i < 4 else " dragon"), f"tile{27 + i}"
    for command, word in COMMANDS.items():
        if len(command) == 1:
            yield word, f"uni{ord(command):04X}"
        else:
            yield word, {"暗槓": "closedKong", "加槓": "addKong"}[command]


def compile_english(cmap, put_blank):
    def glyph(c):
        return cmap[ord(c)]

    # Mark non-final letters and digits so east and 10000 cannot match
    # inside eastern and 100000. A new digit can start a code after a
    # letter, allowing 1m2p3s. ReadWords guards the other boundary.
    letters = [glyph(c) for c in ascii_letters]
    numbers = [glyph(c) for c in digits]
    inner = [g + ".inner" for g in letters + numbers]
    for g in inner:
        put_blank(g)
    rules = [
        f"@letters = [{' '.join(letters)}];",
        f"@inner = [{' '.join(inner)}];",
        f"@digits = [{' '.join(numbers)}];",
        "@plain = [@letters @digits];",
        "@word = [@plain @inner];",
        "lookup MarkInner {",
        "sub @plain' @letters by @inner;",
        "sub @digits' @digits by [" + " ".join(inner[len(letters) :]) + "];",
        "} MarkInner;",
        "lookup Names useExtension {",
    ]
    for name, target in names():
        variants = [sorted({w, w.upper(), w.title()}) for w in name.split()]
        for words in product(*variants):
            value = " ".join(words)
            inputs = []
            for c, nxt in zip(value, value[1:] + " ", strict=True):
                inner_letter = c.isalnum() and nxt.isalpha()
                inner_digit = c.isdigit() and nxt.isdigit()
                inputs.append(
                    glyph(c) + (".inner" if inner_letter or inner_digit else "")
                )
            rules.append(f"sub {' '.join(inputs)} by {target};")
    rules += [
        "} Names;",
        "lookup ReadWords {",
        "ignore sub @word @word';",
        "sub @word' lookup Names;",
        "} ReadWords;",
        "lookup Restore { sub @inner by @plain; } Restore;",
        "feature rlig { lookup MarkInner; lookup ReadWords; lookup Restore; } rlig;",
    ]
    return "\n".join(rules)
