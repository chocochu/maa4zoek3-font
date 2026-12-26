"""Compile turn replay, standard hands and rare hands into OpenType lookups."""

from .calls import AUDIT_MARKS, GROUPS, stock_classes
from .calls import moves as compile_moves
from .rules import CAPS, MINIMUMS

MAX_DISCARDS = 24
WARNINGS = {
    "smallHand": "小相公",
    "bigHand": "大相公",
    "tooManyCopies": "多過四隻",
    "notWon": "未糊",
}
SEALS = {"win": "自摸", "claimed": "食糊", "complete": "糊"}
PATTERNS = {
    "redSet": "紅中",
    "greenSet": "發財",
    "whiteSet": "白板",
    "seatWind": "門風",
    "roundWind": "圈風",
    "shortHand": "番不足",
    "runs": "平糊",
    "triples": "對對糊",
    "pure": "清一色",
    "mixed": "混一色",
    "honours": "字一色",
    "ends": "清幺九",
    "mixedEnds": "混幺九",
    "dragons": "大三元",
    "littleDragons": "小三元",
    "winds": "大四喜",
    "littleWinds": "小四喜",
    "closed": "門前清",
    "hiddenPungs": "坎坎糊",
    "fourKongs": "十八羅漢",
    "orphans": "十三幺",
    "gates": "九蓮寶燈",
    "replacement": "槓上自摸",
}
# HKMA pattern values, with the specimen's 0–13 house range. A replacement
# adds one to self-draw. Each dragon set counts independently of 三元.
CAP = 13
TOTALS = [f"faan{i}" for i in range(CAP + 1)]
ADDS = {
    1: (
        "roundWind",
        "seatWind",
        "runs",
        "closed",
        "replacement",
        "redSet",
        "greenSet",
        "whiteSet",
    ),
    3: ("triples", "mixed", "mixedEnds", "littleDragons"),
    5: ("dragons",),
    7: ("pure",),
    8: ("hiddenPungs",),
}
FIXED = {10: ("honours",), 13: ("winds", "ends", "fourKongs", "orphans", "gates")}


def score():
    # The last glyph carries the running total. Look through all earlier
    # marks except the one bonus being added. Non-wins never start a total.
    yield "lookup StartScore { sub win by hitwin faan1; sub claimed by hitclaimed faan0; sub complete by hitcomplete faan0; } StartScore;"
    for n, patterns in ADDS.items():
        after = " ".join(TOTALS[min(i + n, CAP)] for i in range(CAP + 1))
        for key in patterns:
            yield f"lookup Add{key} {{ lookupflag UseMarkFilteringSet [hit{key}]; sub hit{key} @totals' by [{after}]; }} Add{key};"
    # Fixed hands replace all additions. A higher fixed result wins a tie.
    for n, patterns in sorted(FIXED.items()):
        marks = "[" + " ".join("hit" + key for key in patterns) + "]"
        yield f"lookup Fixed{n} {{ lookupflag UseMarkFilteringSet {marks}; sub {marks} @totals' by faan{n}; }} Fixed{n};"
    yield "lookupflag 0;"


START = ((0, 0, False),)
WIN = ((0, 0, True),)


def transition(state, count, runs=False):
    # For each possible pair placement, carry the unfinished runs from the
    # previous two ranks. Three identical runs are equivalent to three pungs.
    if count > 4:
        return ()
    choices = set()
    for older, newer, paired in state:
        for eyes in (0, 2):
            left = count - older - newer - eyes
            if left >= 0 and not (paired and eyes):
                choices.add((newer, left if runs else left % 3, paired or bool(eyes)))
    return tuple(sorted(choices))


def require_tiles(name, marker, fallback, requirements, symbols=None):
    """Fail the candidate if any required multiplicity is missing."""
    for i, n in requirements.items():
        visible = symbols(i) if symbols else f"tile{i}"
        tile = f"[{visible}]" if symbols else visible
        yield f"lookup {name}{i} {{ lookupflag UseMarkFilteringSet [{visible}];"
        yield "ignore sub " + f"{tile} " * n + f"{marker}';"
        yield f"sub {marker}' by {fallback}; }} {name}{i};"
    yield "lookupflag 0;"


ORPHANS = (0, 8, 9, 17, 18, 26, *range(27, 34))


def orphans(tag, result, symbols=None):
    # Reuse the same special shape for a final score and a discard offer.
    flag = ""
    if symbols:
        visible = " ".join(symbols(i) for i in range(34))
        flag = f"lookupflag UseMarkFilteringSet [{visible}];"
    terminals = (
        "[" + " ".join(symbols(i) if symbols else f"tile{i}" for i in ORPHANS) + "] "
    )
    yield (
        f"lookup {tag}Try {{ {flag} sub "
        + terminals * 14
        + f"nothing' by candidate; }} {tag}Try;"
    )
    yield from require_tiles(
        tag, "candidate", "nothing", dict.fromkeys(ORPHANS, 1), symbols
    )
    yield f"lookup {tag}Done {{ sub candidate by {result}; }} {tag}Done;"


def nine_gates(tiles):
    # All fourteen must be loose and of the same suit. A discard has to
    # complete a nine-way wait, so exclude it from the minimum rank counts.
    yield "lookup Outside { sub @tiles' win [fromPair fromPung] by @outside; } Outside;"
    for start in (0, 9, 18):
        suit = "[" + " ".join(tiles[start : start + 9]) + "]"
        last = (
            suit[:-1]
            + " "
            + " ".join(f"outside{i}" for i in range(start, start + 9))
            + "]"
        )
        yield (
            f"lookup Suit{start} {{ sub "
            + (suit + " ") * 13
            + f"{last} win' by nine; }} Suit{start};"
        )
        yield from require_tiles(
            "Gate",
            "nine",
            "win",
            {start + i: n for i, n in enumerate([3, 1, 1, 1, 1, 1, 1, 1, 3])},
        )
        yield f"lookup Nine{start} {{ sub nine by hitgates win; }} Nine{start};"
    yield "lookup RestoreOutside { sub @outside by @tiles; } RestoreOutside;"


def solver(put_blank, runs=False, *, tag="", symbols=None, prefix=None, verdict=None):
    # The second pass forbids pungs, so a set of three identical runs
    # remains available even when the standard solver would take triplets.
    prefix = prefix or ("seq" if runs else "std")

    def advance(state, n):
        return transition(state, n, runs)

    states = [START]
    names = {START: prefix + "0"}
    for state in states:
        for count in range(5):
            after = advance(state, count)
            if after not in names:
                names[after] = prefix + str(len(states))
                states.append(after)
    for name in names.values():
        put_blank(name)
    group = "@" + prefix
    defs = [group + " = [" + " ".join(names.values()) + "];"]
    for n in range(6):
        lut = " ".join(names[advance(state, n)] for state in states)
        defs.append(f"lookup {prefix}N{n} {{ sub {group} by [{lut}]; }} {prefix}N{n};")
    boundary = " ".join(
        names[tuple(t for t in state if t[:2] == (0, 0))] for state in states
    )
    defs.append(
        f"lookup {prefix}Close {{ sub {group} by [{boundary}]; }} {prefix}Close;"
    )
    steps = []
    active = group
    if symbols:
        # A failed decomposition can never recover on a later face.
        active = group + "Active"
        defs.append(active + " = [" + " ".join(names[x] for x in states if x) + "];")
    if runs and not verdict:
        steps.append("lookup StartRuns { sub win by seq0 win; } StartRuns;")
    for i in range(34):
        visible = symbols(i) if symbols else f"tile{i}"
        tile = f"[{visible}]" if symbols else visible
        steps.append(
            f"lookup {tag}{prefix}Count{i} {{ lookupflag UseMarkFilteringSet [{visible}];"
        )
        close = f" lookup {prefix}Close" if i in (8, 17) or i >= 26 else ""
        for n in reversed(range(6)):
            steps.append(
                "sub " + f"{tile} " * n + f"{active}' lookup {prefix}N{n}{close};"
            )
        steps.append(f"}} {tag}{prefix}Count{i};")
    steps.append("lookupflag 0;")
    if runs and not verdict:
        steps.append(f"lookup TestRuns {{ sub {names[WIN]} by candidate; }} TestRuns;")
        steps.append("lookup ClearRuns { sub @seq by NULL; } ClearRuns;")
    else:
        yes, no = verdict or ("win", "nothing")
        results = " ".join(yes if state == WIN else no for state in states)
        steps.append(
            f"lookup {tag}Verdict {{ sub {group} by [{results}]; }} {tag}Verdict;"
        )
    return defs, steps


def patterns(configured):
    # Only the current candidate is a base glyph. Earlier hits are marks
    # until all tests are complete, so each test sees the same rack.
    def test(name, conditions, start=True):
        if start:
            yield f"lookup Begin{name} {{ sub win by candidate win; }} Begin{name};"
        for i, (items, n) in enumerate(conditions):
            tag = f"T{name}{i}"
            group = "[" + " ".join(items) + "]"
            yield f"lookup {tag} {{ lookupflag UseMarkFilteringSet {group};"
            if n > 0:
                yield (
                    "ignore sub "
                    + (group + " ") * n
                    + "candidate'; sub candidate' by NULL;"
                )
            else:
                yield "sub " + (group + " ") * (-n) + "candidate' by NULL;"
            yield f"}} {tag};"
        result = name.rstrip("0123456789")
        yield f"lookup Done{name} {{ lookupflag 0; sub candidate by hit{result}; }} Done{name};"

    def faces(indices):
        return (
            [f"tile{i}" for i in indices]
            + [f"lock{i}" for i in indices]
            + [g for g, ts in GROUPS.items() if ts[0] in indices]
        )

    declared = list(GROUPS)
    kongs = [g for g in GROUPS if len(GROUPS[g]) == 4]
    yield from test(
        "runs", [([g for g in GROUPS if not g.startswith("ch")], -1)], False
    )
    yield from test("closed", [(declared, -1)])
    yield from test("fourKongs", [(kongs, 4)])
    # After validating the hand, all-pung decomposition is possible iff
    # each remaining count is 0, 2 or 3 and no chow is exposed.
    yield "lookup StartTriples { sub win by candidate win; } StartTriples;"
    for i in range(34):
        t = f"tile{i}"
        yield f"lookup P{i} {{ lookupflag UseMarkFilteringSet [{t}]; sub {t} {t} {t} {t} candidate' by NULL; ignore sub {t} {t} candidate'; sub {t} candidate' by NULL; }} P{i};"
    yield from test("triples", [([g for g in GROUPS if g.startswith("ch")], -1)], False)
    yield "lookup Hidden { sub hittriples by hittriples candidate; } Hidden;"
    yield from test("hiddenPungs", [(declared, -1)], False)
    numbered = set(range(27))
    honours = faces(range(27, 34))
    for start in (0, 9, 18):
        suit = set(range(start, start + 9))
        for name, sign in (("pure", -1), ("mixed", 1)):
            yield from test(
                name + str(start),
                [
                    (faces(sorted(suit)), 1),
                    (faces(sorted(numbered - suit)), -1),
                    (honours, sign),
                ],
            )
    yield from test("honours", [(faces(sorted(numbered)), -1)])
    ends = {0, 8, 9, 17, 18, 26}
    for name, sign in (("ends", -1), ("mixedEnds", 1)):
        yield from test(
            name,
            [
                (faces(sorted(ends)), 1),
                (faces(sorted(numbered - ends)), -1),
                (honours, sign),
            ],
        )
    for i, name in enumerate(("redSet", "greenSet", "whiteSet"), 31):
        yield from test(name, [(faces([i]), 3)])
    if configured:
        for kind in ("seat", "round"):
            for i in range(4):
                context = "[seat0 offset]" if kind == "seat" and not i else f"{kind}{i}"
                tag = f"Wind{kind}{i}"
                yield f"lookup {tag} {{ lookupflag UseMarkFilteringSet @{kind}; sub {context} win' by candidate win; }} {tag};"
                yield from test(f"{kind}Wind{i}", [(faces([27 + i]), 3)], False)
    for name, small, group, n in [
        ("dragons", "littleDragons", range(31, 34), 9),
        ("winds", "littleWinds", range(27, 31), 12),
    ]:
        kind = faces(group)
        yield from test(name, [(kind, n)])
        yield from test(small, [(kind, n - 1), (kind, -n)])


def plain_hand(tiles, put_blank):
    # Only a standalone rack of 14 loose tiles enters here. Reject both
    # longer racks and prefixes/suffixes of unresolved moves. Preserve
    # the final tile and run the same solver as a draw, without 自摸.
    put_blank("plain")
    last = [f"last{i}" for i in range(len(tiles))]
    for name in last:
        put_blank(name)
    yield "@last = [" + " ".join(last) + "];"
    yield "@adjacent = [@rack @input bonus];"
    yield "lookup PlainHand {"
    yield "ignore sub @tiles' @adjacent;"
    yield "ignore sub @adjacent " + "@tiles " * 13 + "@tiles';"
    yield "sub " + "@tiles " * 13 + "@tiles' by @last;"
    yield "} PlainHand;"
    for name, tile in zip(last, tiles, strict=True):
        yield f"sub {name} by {tile} std0 plain;"


def claim_win(tiles, put_blank):
    # Keep the source of the last tile until after the shared shape tests.
    for name in ["take", "fromPung", "fromPair"]:
        put_blank(name)
    yield (
        "lookup Take { ignore sub uni98DF' @tiles @tiles; ignore sub "
        + "@rack " * 14
        + "uni98DF'; sub "
        + "@rack " * 13
        + "uni98DF' @tiles by take; } Take;"
    )
    for i, t in enumerate(tiles):
        put_blank(f"claim{i}")
        put_blank(f"finishPung{i}")
        yield f"sub take {t} by claim{i};"
    for i, t in enumerate(tiles):
        yield f"lookup Source{i} {{ lookupflag UseMarkFilteringSet [{t}]; sub {t} {t} claim{i}' by finishPung{i}; }} Source{i};"
    yield "lookupflag 0;"
    for i, t in enumerate(tiles):
        yield f"sub claim{i} by uni6478 {t} fromPair; sub finishPung{i} by uni6478 {t} fromPung;"


def capacity():
    # A kong counts as three slots in the rack, but exhausts all four copies.
    for i in range(34):
        kind, kong = stock_classes(i)
        yield f"lookup Max{i} {{ lookupflag UseMarkFilteringSet {kind};"
        yield "sub " + (kind + " ") * 5 + "win' by nothing;"
        # The group head always precedes its two locked slots.
        yield f"sub {kong} {kind} {kind} {kind} win' by nothing;"
        yield f"sub {kind} {kong} {kind} {kind} win' by nothing; }} Max{i};"
    yield "lookupflag 0;"


def check_size():
    # Wait for an explicit request before calling a partial rack too short.
    # At this point a declared kong occupies three slots including its locks.
    yield "lookup RackLength {"
    yield "ignore sub @tiles' @adjacent;"
    yield "sub " + "@rack " * 14 + "@tiles' lookup LongRack;"
    yield "} RackLength;"
    yield "lookup Requested {"
    yield "ignore sub " + "@rack " * 14 + "checkHand';"
    yield "sub @rack checkHand' by smallHand;"
    yield "} Requested;"
    yield "lookup ClearRequest { sub checkHand by NULL; } ClearRequest;"


def order_hand(tiles, put_blank):
    # Work on loose tiles only, after scoring. A draw and the initial
    # deal can belong to different ligatures, so read the adjacent tile
    # as context and rewrite only one glyph at a time.
    ordered = [f"sorted{i}" for i in range(len(tiles))]
    held = [f"saved{i}" for i in range(len(tiles))]
    for glyph in ["sortView", "swapLeft", *ordered, *held]:
        put_blank(glyph)
    definitions = [
        "@ordered = [" + " ".join(ordered) + "];",
        "@saved = [" + " ".join(held) + "];",
        "lookup SaveRank { "
        + " ".join(
            f"sub {g} by swapLeft {h};" for g, h in zip(ordered, held, strict=True)
        )
        + " } SaveRank;",
        "lookup PickPair { lookupflag IgnoreMarks; ignore sub swapLeft @ordered';",
        *[
            f"sub {g}' lookup SaveRank [{' '.join(ordered[:i])}];"
            for i, g in enumerate(ordered)
            if i
        ],
        "} PickPair;",
        "lookup LowerRank { lookupflag IgnoreMarks;",
        *[f"sub swapLeft' {g} by {g};" for g in ordered],
        "} LowerRank;",
        "lookup HigherRank { lookupflag UseMarkFilteringSet @saved;",
        *[f"sub {h} @ordered' by {g};" for g, h in zip(ordered, held, strict=True)],
        "} HigherRank;",
    ]
    steps = [
        "lookup OrderTiles { lookupflag UseMarkFilteringSet [sortView @tiles]; sub [sortView @ordered] @tiles' by @ordered; } OrderTiles;",
        "lookup ClearOrder { lookupflag 0; sub sortView by NULL; } ClearOrder;",
    ]
    # Each sweep swaps disjoint descending pairs, leaving declared
    # sets in their original slots. Budget two sweeps per position even
    # for a specimen showing all 34 different tiles.
    for n in range(2 * len(tiles)):
        steps += [
            f"lookup Pick{n} {{ sub @ordered' lookup PickPair; }} Pick{n};",
            f"lookup Lower{n} {{ sub swapLeft' lookup LowerRank; }} Lower{n};",
            f"lookup Higher{n} {{ sub @ordered' lookup HigherRank; }} Higher{n};",
            f"lookup ClearSaved{n} {{ sub @saved by NULL; }} ClearSaved{n};",
        ]
    steps.append("lookup FinishOrder { sub @ordered by @tiles; } FinishOrder;")
    return definitions, steps


def compile_hand(
    put_blank,
    *,
    before_move=(),
    after_moves=(),
    after_score=(),
    extra_marks="",
    configured=None,
):
    tiles = [f"tile{i}" for i in range(34)]
    for g in [
        *tiles,
        "bonus",
        "bonusReady",
        "nine",
        *[f"outside{i}" for i in range(34)],
        "bonusFlag",
        *[f"extra{i}" for i in range(34)],
        "ready",
        "nothing",
        "candidate",
        *[f"draw{i}" for i in range(34)],
        *["hit" + name for name in PATTERNS | SEALS],
    ]:
        put_blank(g)
    ordering, order = order_hand(tiles, put_blank)
    rules = [
        *ordering,
        "lookup LongRack { "
        + " ".join(f"sub {tile} by {tile} bigHand;" for tile in tiles)
        + " } LongRack;",
        "@tiles = [" + " ".join(tiles) + "];",
        "@locks = [" + " ".join(f"lock{i}" for i in range(34)) + "];",
        "@groups = [" + " ".join(GROUPS) + "];",
        "@rack = [@tiles @groups @locks];",
        "@hits = [" + " ".join("hit" + name for name in PATTERNS | SEALS) + "];",
        "@outside = [" + " ".join(f"outside{i}" for i in range(34)) + "];",
        "@totals = [" + " ".join(TOTALS) + "];",
        "@labels = [" + " ".join(PATTERNS) + "];",
        "@seals = [" + " ".join(SEALS) + "];",
        "@exposed = [" + " ".join("meld" + g for g in GROUPS) + "];",
        "table GDEF { GlyphClassDef , , [@rack @hits @outside bonusFlag sortView @saved"
        + " "
        + " ".join(AUDIT_MARKS)
        + extra_marks
        + "], ; } GDEF;",
    ]
    lookups, moves = compile_moves(tiles, put_blank, MAX_DISCARDS, before_move)
    std_defs, standard = solver(put_blank)
    seq_defs, sequences = solver(put_blank, True)
    limits = []
    if configured:
        low = [f"below{i}" for i in range(max(MINIMUMS))]
        for g in low:
            put_blank(g)
        limits = [
            "@below = [" + " ".join(low) + "];",
            "lookup Limit { lookupflag UseMarkFilteringSet @cap;",
            *[
                f"sub cap{n} [{' '.join(TOTALS[n + 1 :])}]' by faan{n};"
                for n in CAPS
                if n < CAP
            ],
            "} Limit;",
            "lookup Minimum { lookupflag UseMarkFilteringSet @min;",
            *[
                f"sub min{n} [{' '.join(TOTALS[:n])}]' by [{' '.join(low[:n])}];"
                for n in MINIMUMS
            ],
            "} Minimum;",
            "lookup RefuseClaim { lookupflag UseMarkFilteringSet [hitclaimed]; sub offset' hitclaimed @below by invalid; sub offset' @below [checkWin @payers] by invalid; } RefuseClaim;",
            "lookup DropRefused { lookupflag UseMarkFilteringSet @hits; sub invalid @hits' by NULL; } DropRefused;",
            "lookup NoClaim { lookupflag 0; sub @below [checkWin @payers]' by NULL; } NoClaim;",
            "lookup Below { lookupflag 0; sub [hitwin hitclaimed hitcomplete]' @below by hitshortHand; } Below;",
            "lookup NoTotal { sub @below by NULL; } NoTotal;",
        ]
    steps = [
        *moves,
        *after_moves,
        *plain_hand(tiles, put_blank),
        *claim_win(tiles, put_blank),
        "lookup Replacement { ignore sub "
        + "@rack " * 14
        + "bonus'; sub "
        + "@rack " * 13
        + "bonus' @tiles by bonusReady; } Replacement;",
        *[f"sub bonusReady {t} by extra{i};" for i, t in enumerate(tiles)],
        *[f"sub extra{i} by {t} bonusFlag std0;" for i, t in enumerate(tiles)],
        "ignore sub uni6478' @tiles @tiles;",
        "ignore sub " + "@rack " * 14 + "uni6478' @tiles;",
        "sub " + "@rack " * 13 + "uni6478' @tiles by ready;",
        *[f"sub ready {t} by draw{i};" for i, t in enumerate(tiles)],
        *[f"sub draw{i} by {t} std0;" for i, t in enumerate(tiles)],
        *standard,
        *capacity(),
        "lookup Supplement { sub bonusFlag' win by hitreplacement; } Supplement;",
        "lookup NoBonus { sub bonusFlag by NULL; } NoBonus;",
        *nine_gates(tiles),
        *sequences,
        *patterns(configured),
        *orphans("Orphan", "hitorphans hitclosed win"),
        "lookup OpenPung { lookupflag UseMarkFilteringSet [hithiddenPungs]; sub hithiddenPungs' win fromPung by NULL; } OpenPung;",
        "lookup ByDiscard { lookupflag 0; sub win' [fromPung fromPair] by claimed; sub nothing' [fromPung fromPair] by uni932F; } ByDiscard;",
        "lookup PlainResult { sub win plain by complete; sub nothing plain by nothing; } PlainResult;",
        "lookup CleanSource { sub [fromPair fromPung] by NULL; } CleanSource;",
        *score(),
        *limits,
        *after_score,
        *check_size(),
        *order,
        # Replay has removed discards and tile references. Reuse the stock
        # lookups on the final hand so the excess copies retain their faces.
        # Restore each kong's fourth physical copy only for this final count.
        "lookup CountFourth { "
        + " ".join(
            f"sub {g} by {g} lock{ts[0]};" for g, ts in GROUPS.items() if len(ts) == 4
        )
        + " } CountFourth;",
        "lookup Recount { "
        + " ".join(f"sub tile{i}' lookup Stock{i};" for i in range(34))
        + " } Recount;",
        "lookup Impossible { lookupflag UseMarkFilteringSet @fifth; sub @fifth nothing' by tooManyCopies; } Impossible;",
        "lookup FlagTiles { lookupflag 0; sub @fifth by ["
        + " ".join(f"excess{i}" for i in range(34))
        + "]; } FlagTiles;",
        "sub @locks by NULL;",
        "sub @groups by @exposed;",
        "sub @tiles by [" + " ".join(f"face{i}" for i in range(34)) + "];",
        "sub @hits by [@labels @seals];",
    ]
    return "\n".join(
        [*rules, *lookups, *std_defs, *seq_defs, "feature rlig {", *steps, "} rlig;"]
    )
