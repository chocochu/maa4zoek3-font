"""English names and keyboard shortcuts for the existing 34 tile glyphs."""

from itertools import product
from string import ascii_letters, digits

from .vocabulary import names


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
