"""Compile four melds + one pair into a forward pass over 34 tile counts."""

START = ((0, 0, False),)
WIN = ((0, 0, True),)


def transition(state, count):
    # For each possible pair placement, carry the unfinished runs from the
    # previous two ranks. Three identical runs are equivalent to three pungs.
    if count > 4:
        return ()
    choices = set()
    for older, newer, paired in state:
        for eyes in (0, 2):
            left = count - older - newer - eyes
            if left >= 0 and not (paired and eyes):
                choices.add((newer, left % 3, paired or bool(eyes)))
    return tuple(sorted(choices))


def compile_hand(put_blank):
    states = [START]
    names = {START: "s0"}
    for state in states:
        for count in range(5):
            after = transition(state, count)
            if after not in names:
                names[after] = f"s{len(states)}"
                states.append(after)

    tiles = [f"tile{i}" for i in range(34)]
    for g in [
        *tiles,
        *names.values(),
        "ready",
        "nothing",
        *[f"draw{i}" for i in range(34)],
    ]:
        put_blank(g)
    rules = [
        "@tiles = [" + " ".join(tiles) + "];",
        "@states = [" + " ".join(names.values()) + "];",
        "table GDEF { GlyphClassDef , , @tiles, ; } GDEF;",
    ]
    lookups = []
    for n in range(6):
        lookups.append(
            f"lookup N{n} {{ sub @states by ["
            + " ".join(names[transition(s, n)] for s in states)
            + f"]; }} N{n};"
        )
    # A run cannot cross the boundary of a suit or involve an honour.
    boundary = " ".join(names[tuple(t for t in s if t[:2] == (0, 0))] for s in states)
    lookups.append(f"lookup Close {{ sub @states by [{boundary}]; }} Close;")
    steps = [
        "ignore sub uni6478' @tiles @tiles;",
        "ignore sub " + "@tiles " * 14 + "uni6478' @tiles;",
        "sub " + "@tiles " * 13 + "uni6478' @tiles by ready;",
        *[f"sub ready {t} by draw{i};" for i, t in enumerate(tiles)],
        *[f"sub draw{i} by {t} s0;" for i, t in enumerate(tiles)],
    ]
    for i, t in enumerate(tiles):
        # Only this tile and the final state are visible to this lookup.
        steps.append(f"lookup Count{i} {{ lookupflag UseMarkFilteringSet [{t}];")
        close = " lookup Close" if i in (8, 17) or i >= 26 else ""
        for n in reversed(range(6)):
            steps.append("sub " + (t + " ") * n + f"@states' lookup N{n}{close};")
        steps.append(f"}} Count{i};")

    steps.append("lookupflag 0;")
    steps.append(
        "sub @states by ["
        + " ".join("win" if s == WIN else "nothing" for s in states)
        + "];"
    )
    steps.append("sub @tiles by [" + " ".join(f"face{i}" for i in range(34)) + "];")
    return "\n".join(rules + lookups + ["feature rlig {"] + steps + ["} rlig;"])
