"""Typed house rules. Each setting survives as one invisible OpenType mark."""

WINDS = "東南西北"
MINIMUMS = range(1, 4)
CAPS = range(3, 14)


def vocabulary():
    numerals = "零一二三四五六七八九"

    def number(n):
        return numerals[n] if n < 10 else "十" + (numerals[n - 10] if n > 10 else "")

    for n in MINIMUMS:
        yield f"min{n}", number(n) + "番起糊", f"min{n}"
    for n in CAPS:
        yield f"cap{n}", number(n) + "番封頂", f"cap{n}"
    for i, (han, code) in enumerate(zip(WINDS, "ESWN", strict=True)):
        yield f"seat{i}", han + "位", "seat" + code
        yield f"round{i}", han + "圈", "round" + code


def prefixes(letters, put, group, stage, definitions):
    # Consume the space following each English word, including the final
    # setting. Only a prefix (or the back of a ticket) can start a chain.
    rows = list(vocabulary())
    group("settings", [put(g, True) for g, _, _ in rows])
    kinds = ("min", "cap", "seat", "round")
    for kind in kinds:
        group(kind, [g for g, _, _ in rows if g.startswith(kind)])
    words = []
    for g, han, word in rows:
        for form in sorted({word, word.lower(), word.upper(), word.title(), han}):
            words.append(f"sub {letters(form)} space by {g};")
        words.append(f"sub {letters(han)} by {g};")
    definitions.append("lookup ReadSetting { " + " ".join(words) + " } ReadSetting;")
    edge = letters("#")
    stage(
        "ReadRules",
        [
            f"sub {edge} "
            + "@ticketDigit " * 6
            + f"{edge} @rawKeys' lookup ReadSetting;",
            "ignore sub @rawKeys @rawKeys';",
            "sub @rawKeys' lookup ReadSetting;",
        ],
    )
    for kind in kinds:
        stage(
            "Last" + kind,
            [f"sub @{kind}' @{kind} by NULL;"],
            f"UseMarkFilteringSet @{kind}",
        )


def carry(stage, target, before=""):
    # The table expands into hundreds of positioning glyphs. Copy the
    # settings past them while the entire table is still just a header.
    # A played game always has real seats, so seat overrides stay outside.
    stage(
        "CarryOrder" + target,
        [f"sub sortView {before}{target}' by {target} sortView;"],
        f"UseMarkFilteringSet [sortView {target}]",
    )
    for kind in ("min", "cap", "round"):
        stage(
            "Carry" + target + kind,
            [
                f"sub {g} {before}{target}' by {target} {g};"
                for g, _, _ in vocabulary()
                if g.startswith(kind)
            ],
            f"UseMarkFilteringSet [@{kind} {target}]",
        )
