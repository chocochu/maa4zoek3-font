"""A call consumes loose tiles and leaves three locked slots in the rack."""

# First element is the claimed tile. For chows, accept either order of the other two.
GROUPS = {
    f"ch{a}_{i}": (i, *[t for t in range(a, a + 3) if t != i])
    for a in range(27)
    if a % 9 < 7
    for i in range(a, a + 3)
}
for prefix, size in [("p", 3), ("k", 4), ("h", 4), ("a", 4)]:
    GROUPS.update({f"{prefix}{i}": (i,) * size for i in range(34)})

SORT_WORDS = ("排牌", "sort", "organize", "organise")

COMMANDS = {
    "食": "claim",
    "摸": "draw",
    "打": "discard",
    "碰": "pung",
    "上": "chow",
    "槓": "kong",
    "暗槓": "concealed kong",
    "加槓": "add kong",
}


def forbidden_discards(key):
    """食換 applies to the two tiles supplied from the rack, in either order."""
    if key.startswith("p"):
        return (GROUPS[key][0],)
    if key.startswith("ch"):
        held = GROUPS[key][1:]
        return tuple(
            ts[0] for k, ts in GROUPS.items() if k.startswith("ch") and ts[1:] == held
        )
    return ()


def after_claim():
    # Validate before consuming tiles so the same checks apply to a typed
    # hand, the embedded replay and the two game engines.
    yield "lookup AfterClaim {"
    for key, ts in GROUPS.items():
        forbidden = forbidden_discards(key)
        if not forbidden:
            continue
        suffix = "[" + " ".join(f"tile{i}" for i in forbidden) + "]"
        op = "uni78B0" if key.startswith("p") else "uni4E0A"
        args = [(ts[0],)] if key.startswith("p") else [ts, (ts[0], ts[2], ts[1])]
        for order in args:
            call = op + " " + " ".join(f"tile{i}" for i in order)
            yield f"sub {call} uni6253' {suffix} by uni932F;"
    for call in ("uni78B0 @tiles", "uni4E0A @tiles @tiles @tiles"):
        yield f"sub {call} @own' by uni932F;"
    yield "} AfterClaim;"


def call_rules(put_blank):
    for g in [*GROUPS, *[f"lock{i}" for i in range(34)], "closedKong", "addKong"]:
        put_blank(g)
    defs = [
        "lookup InvalidCall { sub [@asks @ups] by uni932F; } InvalidCall;",
        "lookup NameCall {",
        *[
            f"sub uni78B0 tile{i} by askp{i}; sub uni69D3 tile{i} by askk{i};"
            for i in range(34)
        ],
    ]
    private = ["lookup NamePrivate {"]
    expand = ["lookup Commit {"]
    upgrade = []
    validators = []
    for g, group in GROUPS.items():
        t = group[0]
        if g.startswith("a"):
            continue
        put_blank("ask" + g)
        if g.startswith("ch"):
            _, u, v = group
            for x, y in [(u, v), (v, u)]:
                defs.append(f"sub uni4E0A tile{t} tile{x} tile{y} by ask{g};")
        if g.startswith("h"):
            private.append(f"sub closedKong tile{t} by ask{g};")
        # Convert the held ingredients into successive ordinary removal requests.
        take = group if g.startswith("h") else group[1:]
        checks = " ".join(f"lookup Need{i}x{take.count(i)}" for i in sorted(set(take)))
        validators.append(f"sub ask{g}' {checks};")
        expand.append(
            f"sub ask{g} by "
            + " ".join(f"cut{i}" for i in take)
            + f" {g} lock{group[1]} lock{group[2]};"
        )
    for i in range(34):
        put_blank(f"up{i}")
        private.append(f"sub addKong tile{i} by up{i};")
        upgrade.append(
            f"lookup Grow{i} {{ lookupflag UseMarkFilteringSet [p{i}]; sub p{i}' up{i} by a{i}; }} Grow{i};"
        )
    defs += ["} NameCall;", *private, "} NamePrivate;", *expand, "} Commit;", *upgrade]
    # A matching pung becomes an added kong. Only that success can request a cut.
    defs.append(
        "lookup Upgrade { "
        + " ".join(f"sub up{i} by cut{i};" for i in range(34))
        + " } Upgrade;"
    )
    for i in range(34):
        for n in range(1, 5):
            defs.append(
                f"lookup Need{i}x{n} {{ lookupflag UseMarkFilteringSet [tile{i}]; ignore sub "
                + f"tile{i} " * n
                + f"[@asks @ups]'; sub [@asks @ups]' lookup InvalidCall; }} Need{i}x{n};"
            )
        defs.append(
            f"lookup Pung{i} {{ lookupflag UseMarkFilteringSet [p{i}]; ignore sub p{i} up{i}'; sub up{i}' by uni932F; }} Pung{i};"
        )
        validators.append(f"sub up{i}' lookup Need{i}x1 lookup Pung{i};")
    defs.append("lookup Verify { lookupflag 0; " + " ".join(validators) + " } Verify;")
    return defs


# During the inventory pass, ignore commands and references to tiles already
# held. Count just the deal, plus one new physical tile per draw or claim.
OPS = (
    "uni6253",
    "uni6478",
    "uni98DF",
    "uni78B0",
    "uni4E0A",
    "uni69D3",
    "closedKong",
    "addKong",
)
AUDIT_MARKS = [f"op{g}" for g in OPS] + [
    f"{prefix}{i}" for prefix in ("ref", "fifth") for i in range(34)
]


def stock_classes(i):
    kind = (
        "["
        + " ".join(
            [f"tile{i}", f"lock{i}", *[g for g, ts in GROUPS.items() if ts[0] == i]]
        )
        + "]"
    )
    kong = f"[k{i} a{i} h{i}]"
    return kind, kong


def inventory():
    yield "@ops = [" + " ".join(OPS) + "];"
    yield "@auditOps = [" + " ".join("op" + g for g in OPS) + "];"
    for prefix in ("ref", "fifth"):
        yield f"@{prefix} = [" + " ".join(f"{prefix}{i}" for i in range(34)) + "];"
    yield "lookup FindSort { rsub [@tiles @ops]' [sortEnd @ref @auditOps] by [@ref @auditOps]; } FindSort;"
    yield "lookup StartSort { ignore sub [@ref @auditOps] @ref'; sub @ref' lookup BeginSort; } StartSort;"
    yield "lookup RestoreSort { sub @ref by @tiles; sub @auditOps by @ops; sub sortEnd by NULL; } RestoreSort;"
    yield "lookup Held { sub [uni6253 @own] @tiles' by @ref; sub uni4E0A @tiles @tiles' by @ref; sub uni4E0A @tiles @ref @tiles' by @ref; } Held;"
    yield "lookup SkipOps { sub @ops by @auditOps; } SkipOps;"
    for i in range(34):
        tile = f"tile{i}"
        kind, _ = stock_classes(i)
        yield (
            f"lookup Stock{i} {{ lookupflag UseMarkFilteringSet {kind}; sub "
            + (kind + " ") * 4
            + f"{tile}' by fifth{i}; }} Stock{i};"
        )
    # In a discard history even a tile no longer held can exhaust the stock.
    # The final rack is checked separately after replay.
    yield "lookup Spent { lookupflag UseMarkFilteringSet [opuni6253 @fifth]; sub opuni6253 @fifth' by uni932F; sub @fifth' opuni6253 by uni932F; } Spent;"
    yield "lookup EndStock { lookupflag 0; sub @fifth by @tiles; sub @ref by @tiles; sub @auditOps by @ops; } EndStock;"


def moves(tiles, put_blank, turns, before_move=()):
    for g in [*AUDIT_MARKS, "removed", "ack", *[f"cut{i}" for i in range(34)]]:
        put_blank(g)
    defs = [
        "@cuts = [" + " ".join(f"cut{i}" for i in range(34)) + "];",
        "lookup CutAck { sub @cuts by ack; } CutAck;",
        "lookup HideDraw { sub uni6478 by NULL; } HideDraw;",
        "@calls = [uni78B0 uni4E0A uni69D3];",
        "@own = [closedKong addKong];",
        "@asks = ["
        + " ".join("ask" + g for g in GROUPS if not g.startswith("a"))
        + "];",
        "@ups = [" + " ".join(f"up{i}" for i in range(34)) + "];",
        "lookup NameCut { "
        + " ".join(f"sub uni6253 {t} by cut{i};" for i, t in enumerate(tiles))
        + " } NameCut;",
        *call_rules(put_blank),
    ]
    for i, t in enumerate(tiles):
        defs.append(
            f"lookup Drop{i} {{ lookupflag UseMarkFilteringSet [{t}]; sub {t}' cut{i} by removed; }} Drop{i};"
        )
    steps = [
        "lookup Commands { sub uni6697 uni69D3 by closedKong; sub uni52A0 uni69D3 by addKong; } Commands;",
        "lookup Join { sub [@rack uni98DF uni6478 uni6253 @calls @own] space' [@rack uni98DF uni6478 uni6253 @calls @own] by NULL; } Join;",
    ]
    # Commands following a standalone hand. Check word boundaries so
    # "scoreboard" and "sorted" remain ordinary text.
    for marker in ("checkHand", "sortEnd", "checkSort"):
        put_blank(marker)
    defs.append("lookup ReadSuffix {")
    steps.append("lookup AskSuffix {")
    starts = {"space"}
    for word in ("計番", "score", *SORT_WORDS):
        target = "checkHand" if word in ("計番", "score") else "sortEnd"
        for form in sorted({word, word.title(), word.upper()}):
            letters = " ".join(f"uni{ord(c):04X}" for c in form)
            first, rest = letters.split(" ", 1)
            starts.add(first)
            if form.isascii():
                steps.append(f"ignore sub space' {letters} @word;")
                steps.append(f"ignore sub {first}' {rest} @word;")
            defs.extend(
                [f"sub space {letters} by {target};", f"sub {letters} by {target};"]
            )
    defs.append("} ReadSuffix;")
    steps.extend(
        [
            f"sub [@tiles checkHand sortEnd] [{' '.join(sorted(starts))}]' lookup ReadSuffix; }} AskSuffix;",
            "lookup CombineRequests { sub checkHand sortEnd by checkSort; sub sortEnd sortEnd by sortEnd; sub sortEnd space by sortEnd; } CombineRequests;",
            "lookup SplitRequests { sub checkSort by sortEnd checkHand; } SplitRequests;",
        ]
    )
    # Carry a trailing request back over the normalized record. Restore
    # every instruction before inventory and replay see the hand.
    defs.append(
        "lookup BeginSort { "
        + " ".join(f"sub ref{i} by sortView ref{i};" for i in range(len(tiles)))
        + " } BeginSort;"
    )
    steps.extend(inventory())
    steps.extend(after_claim())
    steps.append(
        "lookup AfterKong { sub [uni69D3 @own] @tiles [@calls uni98DF]' by uni932F; } AfterKong;"
    )
    steps.append(
        "lookup Bonus { ignore sub uni6478' @tiles [@tiles uni6253 @own @calls]; sub [uni69D3 @own] @tiles uni6478' @tiles by bonus; } Bonus;"
    )
    # A kong takes at most four passes. Four groups add at most 16
    # ingredient removals to the normal discard budget.
    for turn in range(turns + 16):
        for n, rule in enumerate(before_move):
            steps.append(f"lookup PreMove{turn}_{n} {{ {rule} }} PreMove{turn}_{n};")
        steps += [
            f"lookup Arm{turn} {{ lookupflag 0;",
            "ignore sub " + "@rack " * 14 + "uni6478' @tiles [uni6253 @own];",
            "sub " + "@rack " * 13 + "uni6478' lookup HideDraw @tiles [uni6253 @own];",
            f"}} Arm{turn};",
            f"lookup Next{turn} {{",
            "ignore sub " + "@rack " * 15 + "[uni6253 @own]';",
            "ignore sub " + "@rack " * 14 + "@calls';",
            "sub " + "@rack " * 14 + "uni6253' lookup NameCut @tiles;",
            "sub " + "@rack " * 14 + "@own' lookup NamePrivate @tiles;",
            "sub " + "@rack " * 13 + "@calls' lookup NameCall @tiles;",
            f"}} Next{turn};",
            f"lookup Validate{turn} {{ sub [@asks @ups]' lookup Verify; }} Validate{turn};",
            f"lookup Accept{turn} {{ sub @asks' lookup Commit; }} Accept{turn};",
            f"lookup Promote{turn} {{",
            *[f"sub p{i}' lookup Grow{i};" for i in range(34)],
            f"}} Promote{turn};",
            f"lookup Check{turn} {{ sub @ups' lookup Upgrade; }} Check{turn};",
            f"lookup Play{turn} {{ lookupflag 0;",
            *[f"sub {t}' lookup Drop{i};" for i, t in enumerate(tiles)],
            f"}} Play{turn};",
            f"lookup Ack{turn} {{ lookupflag IgnoreMarks; sub removed @cuts' lookup CutAck; }} Ack{turn};",
            f"lookup Clean{turn} {{ lookupflag 0; sub removed by NULL; sub ack by NULL; }} Clean{turn};",
        ]
    steps += [
        f"sub cut{i} by uni6253 {t}; sub up{i} by uni52A0 uni69D3 {t};"
        for i, t in enumerate(tiles)
    ]
    steps += ["sub closedKong by uni6697 uni69D3; sub addKong by uni52A0 uni69D3;"]
    return defs, steps
