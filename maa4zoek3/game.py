"""Opponent strategy and claim chains in the live OpenType replay."""

from .calls import GROUPS
from .hand import ORPHANS
from .table import join

SEATS = range(1, 4)
TILES = range(34)


def keep_draw(seat, tile):
    return tile // 9 == seat - 1


def plan_calls(ctx, calls, project_round, validate_requests):
    field, group, emit = ctx.field, ctx.group, ctx.emit
    # A bot looks for a scoring set or an inside wait in its chosen
    # suit while its opening hand is intact. Once it swaps a tile it
    # commits to building its suit. One call per seat bounds rewrites.
    plans = {}
    for q in SEATS:
        kinds = [f"k{t}" for t in TILES]
        kinds += [f"p{t}" for t in (27 + q, 31, 32, 33)]
        kinds += [f"ch{a}_{a + 1}" for a in range((q - 1) * 9, (q - 1) * 9 + 7)]
        plans[q] = kinds
        group(f"chosen{q}", [field(f"set{q}_{key}")[0] for key in kinds])
        field(f"prefer{q}_", 34)
        field(f"reserved{q}_", 34)
        field(f"dropAfter{q}")
    group("chosen", [f"@chosen{q}" for q in SEATS])
    group("throws", [f"@thrown{q}_" for q in range(4)])
    field("proposal", 34)
    field("blocked", 34)
    field("safe", 34)
    all_options = [field(f"option{q}{k}")[0] for q in SEATS for k in plans[q]]
    group("options", all_options)
    group("supplements", [f"set{q}_k{t}" for q in SEATS for t in TILES])
    group("honourOffers", [f"safe{t}" for t in ORPHANS])

    # Never pre-empt East's possible win or a competing pung. A tile
    # could complete a pair/triplet or a run using a nearby tile.
    # Track a conservative superset of East's loose faces so far.
    def define(label, lines, visible=None):
        flag = f"lookupflag UseMarkFilteringSet [{visible}];" if visible else ""
        ctx.definitions.append(
            f"lookup {label} {{ {flag} " + join(lines) + f" }} {label};"
        )

    for t in TILES:
        nearby = [t]
        if t < 27:
            nearby += [u for u in TILES if u // 9 == t // 9 and 0 < abs(t - u) <= 2]
        guards = join(f"held0_{u} picked0_{u}" for u in nearby)
        checks = [f"ignore sub [{guards}] safe{t}';", f"sub safe{t}' by proposal{t};"]
        define(f"Uncontested{t}", checks, guards)
    group("inside", [f"held0_{t}" for t in TILES if t not in ORPHANS])
    define("BotSafety", [f"sub safe{t}' lookup Uncontested{t};" for t in TILES])
    define(
        "TestCall",
        [
            f"sub thrown{p}_{t} by thrown{p}_{t} "
            + ("safe" if p else "proposal")
            + f"{t};"
            for p in range(4)
            for t in TILES
        ],
    )
    all_sets = [field(f"accepted{q}_{k}")[0] for q in SEATS for k in plans[q]]
    group("pickedSetList", all_sets)
    define(
        "Intend",
        [f"sub {a} by {b};" for a, b in zip(all_options, all_sets, strict=True)],
    )
    for q in SEATS:
        # Use mark filtering for exact counts, independent of deal order.
        for key in plans[q]:
            t, *need = GROUPS[key]
            mask = join(f"held{q}_{u}" for u in sorted(set(need)))
            sequences = [need]
            if key.startswith("ch"):
                u, v = need
                sequences = [
                    [a] + [b] * n for a, b in ((u, v), (v, u)) for n in range(1, 5)
                ]
            define(
                f"Have{q}{key}",
                [
                    "sub "
                    + join(f"held{q}_{u}" for u in seq)
                    + f" proposal{t}' by option{q}{key};"
                    for seq in sequences
                ],
                mask,
            )
        for kind in ("set", "run"):
            checks = []
            for t in TILES:
                keys = [
                    k
                    for k in plans[q]
                    if GROUPS[k][0] == t and k.startswith("ch") == (kind == "run")
                ]
                if keys:
                    checks.append(
                        f"sub proposal{t}' "
                        + join(f"lookup Have{q}{k}" for k in keys)
                        + ";"
                    )
            define(f"Want{q}{kind}", checks)
        group(f"keep{q}", [f"picked{q}_{t}" for t in TILES if keep_draw(q, t)])
        # The last tile dealt pays the immediate discard. Decline if it
        # belongs to the meld or would be an illegal exchange (食換).
        define(
            f"KeepLast{q}",
            [
                f"sub held{q}_{t} option{q}{key}' by NULL;"
                for key in plans[q]
                if not key.startswith("k")
                for t in sorted(set(GROUPS[key]))
            ],
            f"@held{q}_",
        )
    for q in SEATS:
        define(
            f"AfterOpen{q}",
            [f"sub prefer{q}_{t} by picked{q}_{t} thrown{q}_{t};" for t in TILES],
        )

    # Project with the same wall and discard rules after each accepted
    # call. Only the earliest new claim is certain on any one pass.
    # Only interrupt the first response to East or a discard in the
    # chain. After a discard stands, resume ordinary seat order: East's
    # decision window can still contain South, West and North in order.
    def choose(step):
        step(
            "Offers",
            [
                "ignore sub @throws' @chosen;",
                "ignore sub progress84 @throws';",
                "ignore sub [@thrown1_ @thrown2_ @thrown3_] [@thrown1_ @thrown2_ @thrown3_]';",
                "sub @throws' lookup TestCall;",
            ],
            "progress84 @throws @chosen",
        )
        # A missing terminal/honour can still win Thirteen Orphans.
        # Only take it on the first turn with two known non-terminals.
        step(
            "OrphanGuard",
            [
                "sub @thrown0_ @thrown0_ @honourOffers' by NULL;",
            ],
            "@thrown0_ @honourOffers",
        )
        step(
            "OrphanHand",
            [
                "ignore sub @inside @inside @honourOffers';",
                "sub @honourOffers' by NULL;",
            ],
            "@inside @honourOffers",
        )
        step("Safety", ["sub @safe' lookup BotSafety;"])
        for kind in ("set", "run"):
            for q in SEATS:
                sources = [q - 1] if kind == "run" else [p for p in range(4) if p != q]
                allowed = join(f"@thrown{p}_" for p in sources)
                step(
                    f"Closed{q}{kind}",
                    [f"sub [@chosen{q} @keep{q} @blocked] @proposal' by @blocked;"],
                    f"@chosen{q} @keep{q} @proposal @blocked",
                )
                step(
                    f"Choose{q}{kind}",
                    [f"sub [{allowed}] @proposal' lookup Want{q}{kind};"],
                    "@throws @proposal",
                )
                step(f"UndoBlock{q}{kind}", ["sub @blocked by @proposal;"])
        step(
            "Last",
            ["sub @options' lookup KeepLast1 lookup KeepLast2 lookup KeepLast3;"],
        )
        step(
            "First",
            [
                "ignore sub [@options @pickedSetList] @options';",
                "sub @options' lookup Intend;",
            ],
            "@options @pickedSetList",
        )
        step("Remove", ["sub [@options @safe @proposal] by NULL;"])
        # A new claim replaces the remaining draws of this turn.
        step(
            "Cancel",
            ["sub @pickedSetList [take1 take2 take3]' by NULL;"],
            "@pickedSetList take0 take1 take2 take3 @thrown0_ @liveRequests",
        )
        step(
            "Continue",
            [
                f"sub accepted{q}_{key} by set{q}_{key} "
                + (f"extraDraw{q} " if key.startswith("k") else f"dropAfter{q} ")
                + join(f"take{r}" for r in range(q + 1, 4))
                + ";"
                for q in SEATS
                for key in plans[q]
            ],
        )
        for q in (3, 2):
            req = join("request" + name for name, seat, _, _ in calls if seat < q)
            step(
                f"Claim{q}",
                [f"sub take{q}' [{req}] by NULL;"],
                f"take{q} @liveRequests @thrown0_ take0",
            )

    for n in range(len(SEATS) + 1):

        def step(label, lines, mask=None, n=n):
            emit(f"Plan{n}" + label, lines, mask)

        # The final projection restores any draws suppressed by a rejected
        # East claim, using the same wall, swaps and kong replacements.
        if n == len(SEATS):
            validate_requests(ctx, calls)
        else:
            choose(step)
        step("SetAside", [f"sub give{q} @held{q}_' by @dealt{q}_;" for q in range(4)])
        step(
            "Reset",
            [
                "sub ["
                + join(f"@held{q}_ @picked{q}_" for q in range(4))
                + " @progress overDraw overLive @thrown1_ @thrown2_ @thrown3_] by NULL;"
            ]
            + [f"sub @seed{i}_ by @digit{i};" for i in range(6)],
        )
        step("Return", [f"sub @dealt{q}_ by @held{q}_;" for q in range(4)])
        project_round(ctx, n + 1)
        for q in SEATS:
            # The opening hand is still intact. A pung or chow discards
            # the spare held aside above. A kong draws from the tail.
            step(
                f"Exit{q}",
                [f"sub held{q}_{t} dropAfter{q}' by thrown{q}_{t};" for t in TILES],
                f"@held{q}_ dropAfter{q}",
            )
            step(
                f"Spare{q}",
                [
                    f"sub set{q}_{key} by set{q}_{key} dropAfter{q};"
                    for key in plans[q]
                    if not key.startswith("k")
                ]
                if n < len(SEATS)
                else [f"sub dropAfter{q} by NULL;"],
            )
            step(
                f"Freeze{q}",
                [f"sub [@chosen{q} @prefer{q}_] @picked{q}_' by @prefer{q}_;"],
                f"@chosen{q} @prefer{q}_ @picked{q}_",
            )
            step(f"FreezeHeld{q}", [f"sub @prefer{q}_ @held{q}_' by NULL;"])
            step(f"FreezeRiver{q}", [f"sub @prefer{q}_ @thrown{q}_' by NULL;"])
            step(f"FreezeDraw{q}", [f"sub @prefer{q}_' lookup AfterOpen{q};"])
    # Tag exactly three initial tiles per open seat. Until the actual
    # claim has survived win checks these are still part of the hand.
    for q in SEATS:
        group(f"spare{q}", [f"set{q}_{k}" for k in plans[q] if not k.startswith("k")])
        emit(
            f"ReserveExit{q}",
            [f"sub @held{q}_' @spare{q} by @reserved{q}_;"],
            f"@held{q}_ @spare{q}",
        )
        for i in range(3):
            # For each needed rank take the most recent copy once.
            lookups = []
            for t in TILES:
                eligible = [
                    f"set{q}_{k}" for k in plans[q] if GROUPS[k][1:].count(t) > i
                ]
                define(
                    f"Supply{q}_{t}_{i}",
                    [f"sub held{q}_{t}' [{join(eligible)}] by reserved{q}_{t};"],
                    f"held{q}_{t} @chosen{q}",
                )
                lookups.append(f"sub held{q}_{t}' lookup Supply{q}_{t}_{i};")
            emit(f"Reserve{q}_{i}", lookups)
    return plans
