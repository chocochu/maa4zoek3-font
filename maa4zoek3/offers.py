"""Compile the decision window between East's discard and the next draw."""

from .calls import GROUPS
from .table import join


def call_routes(state, edges):
    """A named call can follow an automatically skipped seat."""
    choices = edges[state].copy()
    while "pass" in edges[state]:
        state = edges[state]["pass"][0]
        for k, edge in edges[state].items():
            if k in GROUPS:
                choices.setdefault(k, edge)
    return choices


def decisions(boards, edges, put, group, stage, definitions):
    # The board at the end of the line is the only one needing a prompt.
    # A prior 過 counts decisions, not seats. Revisit the round's first
    # discard with that budget. 摸 already advances to the same next draw.
    parents = {e["pass"][0]: s for s, e in edges.items() if "pass" in e}
    depth = max(3, max(s.turn for s in boards if s.phase in (1, 2, 3)))
    budgets = [put("skip" + str(i)) for i in range(depth)]
    for g in ("passed", "paused", "advance"):
        put(g)
    put("probe", True)
    group("budget", budgets)
    starts = []
    for s, b in boards.items():
        if s.phase in (1, 2, 3):
            first = s
            while first.turn > 1:
                first = parents[first]
            starts.append(f"sub {b} by {budgets[s.turn - 1]} {boards[first]};")
    stage("Review", starts)
    hints = ["mayWin", "mayPung", "mayKong", "mayChow", "passHint", "drawHint"]
    group("hints", [put(n, True) for n in hints])
    tiles = range(34)
    for prefix in ("trial", "ask", "yes", "no", "pairOf", "threeOf", "runOf"):
        group(prefix, [put(prefix + str(i)) for i in tiles])
    # Every tile count check shares one substitution per kind of call.
    for label in ("pairOf", "threeOf", "runOf"):
        definitions.append(
            f"lookup Match{label} {{ sub @{label} by @trial; }} Match{label};"
        )
    for seat in range(1, depth + 1):
        prefix = f"Seat{seat}"

        def emit(name, rules, flag="0", prefix=prefix):
            stage(prefix + name, rules, flag)

        states = [s for s in boards if s.turn == seat and s.phase in (1, 2, 3)]
        # Only loose tile marks count. Insert the offered tile, run the same
        # decomposition as scoring, then remove it before checking melds.
        by_tile = {}
        for s in states:
            by_tile.setdefault(s.rivers[s.phase - 1][-1], []).append(boards[s])
        emit(
            "Offer",
            [f"sub [{join(bs)}] probe' by trial{t};" for t, bs in by_tile.items()],
            "UseMarkFilteringSet [probe]",
        )
        if seat <= 3:
            emit(
                "OpponentWin",
                [f"sub won{seat} @localBudget' by ended{seat};"],
                f"UseMarkFilteringSet [won{seat}]",
            )
            emit(
                "Seeded",
                [f"sub @localBudget @option{seat}_' by @trial;"],
                f"UseMarkFilteringSet @option{seat}_",
            )
            if seat > 1:
                # Passing on this tile rules out winning on its repeat.
                # Still test the ingredients for 碰, 槓 and 上.
                emit(
                    "Repeat",
                    [f"sub @localBudget @again{seat}_' by @no;"],
                    f"UseMarkFilteringSet @again{seat}_",
                )
        emit("Try", [f"sub trial{i} by tile{i} play0;" for i in tiles])
        emit("Score", ["sub play0' lookup TestDiscard;"])
        emit(
            "TakeBack",
            [
                f"sub tile{i} {result} by {answer}{i};"
                for i in tiles
                for result, answer in (("win", "yes"), ("nothing", "no"))
            ],
        )
        if seat <= 3:
            # Win beats every meld. Allow an earlier East win on the same
            # tile only if it qualifies and East has not passed on it.
            emit(
                "DiscardWin",
                [f"ignore sub ron{seat}_{q} local0' @yes;" for q in range(1, seat)]
                + [
                    f"sub ron{seat}_{q} @localBudget' by caught{seat}_{q};"
                    for q in (1, 2, 3)
                    if q != seat
                ],
                "UseMarkFilteringSet [@botWins @yes]",
            )
            emit(
                "Suppress",
                ["sub @ended [@yes @no]' by NULL;"],
                "UseMarkFilteringSet [@yes @no]",
            )
            if seat > 1:
                emit(
                    "FirstWin",
                    [
                        f"sub ron{seat}_{q} local0 @yes' by mayWin paused;"
                        for q in range(1, seat)
                    ],
                    "UseMarkFilteringSet [@botWins @yes]",
                )
        emit(
            "Wait",
            [f"sub yes{i} by mayWin ask{i};" for i in tiles] + ["sub @no by @ask;"],
        )

        for kind, hint in (("p", "mayPung"), ("k", "mayKong"), ("ch", "mayChow")):
            available = {
                k
                for s in states
                for k in edges[s]
                if k.startswith(kind) and k in GROUPS
            }
            live = seat <= 3 and (kind != "ch" or seat == 3)
            if not (available or live):
                continue
            # The graph knows the turn and meld limit. Its possible holdings
            # are an upper bound, so verify the ingredients against the live rack.
            label = {"p": "pairOf", "k": "threeOf", "ch": "runOf"}[kind]
            eligible = join(
                boards[s] for s in states if available.intersection(edges[s])
            )
            if live:
                eligible += " @localBudget"
                available.update(k for k in GROUPS if k.startswith(kind))
            emit(
                label + "Allowed",
                [f"sub [{eligible}] @ask' by @{label};"],
                "IgnoreMarks",
            )
            for key in sorted(available):
                t, *need = GROUPS[key]
                if kind == "ch":
                    u, v = need
                    patterns = [
                        [x] + [y] * n for x, y in ((u, v), (v, u)) for n in range(1, 5)
                    ]
                else:
                    patterns = [need]
                if seat == (3 if kind == "ch" else 1):
                    patterns_text = join(
                        "sub "
                        + join(f"tile{i}" for i in seq)
                        + f" {label}{t}' lookup Match{label};"
                        for seq in patterns
                    )
                    mask = join(f"tile{i}" for i in sorted(set(need)))
                    definitions.append(
                        f"lookup Need{key} {{ lookupflag UseMarkFilteringSet [{mask}]; {patterns_text} }} Need{key};"
                    )
            by_face = {}
            for key in sorted(available):
                by_face.setdefault(GROUPS[key][0], []).append(key)
            emit(
                "Verify" + label,
                [
                    f"sub {label}{t}' "
                    + join("lookup Need" + key for key in names)
                    + ";"
                    for t, names in by_face.items()
                ],
            )
            emit(
                label + "Result",
                [f"sub trial{i} by {hint} ask{i};" for i in tiles]
                + [f"sub @{label} by @ask;"],
            )
        emit(
            "Choice",
            ["sub @hints @ask' by paused;", "sub @ask' by advance;"],
            "UseMarkFilteringSet @hints",
        )
        if seat <= 3:
            put("livePassed")
            emit(
                "Decline", ["sub [local1 local2] paused' by livePassed;"], "IgnoreMarks"
            )
            emit(
                "Charge",
                ["sub [local1 local2]' livePassed by [local0 local1];"],
                "IgnoreMarks",
            )
            emit(
                "StopHere",
                [f"sub @localBudget' paused by stopped{seat};"],
                "IgnoreMarks",
            )
            prompt = "passHint" if seat < 3 else "drawHint"
            emit(
                "Prompt",
                [
                    f"sub stopped{seat} paused' by {prompt};",
                    "sub @localBudget advance' by livePassed;",
                ],
                "IgnoreMarks",
            )
            emit(
                "ClearLive",
                [
                    "sub @hints' " + "@hints " * n + "livePassed by NULL;"
                    for n in range(4)
                ],
                "UseMarkFilteringSet @hints",
            )
            emit(
                "NextLive",
                ["sub livePassed by " + ("drawHint" if seat == 3 else "NULL") + ";"],
            )
        onward = [s for s in states if "pass" in edges[s]]
        if onward:
            own = "@continue" + str(seat)
            group(own[1:], [boards[s] for s in onward])
            has_pass = "[" + join(budgets[1:]) + "]"
            emit(
                "Pass",
                ["sub " + has_pass + " " + own + " paused' by passed;"],
                "IgnoreMarks",
            )
            emit(
                "Consume",
                [
                    "sub "
                    + has_pass
                    + "' "
                    + own
                    + " passed by ["
                    + join(budgets[:-1])
                    + "];"
                ],
                "IgnoreMarks",
            )
            emit("Stop", ["sub " + own + " paused' by passHint;"], "IgnoreMarks")
            emit("Advance", ["sub " + own + " advance' by passed;"], "IgnoreMarks")
            emit(
                "Continue",
                [
                    "sub "
                    + own
                    + "' passed by ["
                    + join(boards[edges[s]["pass"][0]] for s in onward)
                    + "];"
                ],
                "IgnoreMarks",
            )
            emit(
                "Clear",
                ["sub @hints' " + "@hints " * n + "passed by NULL;" for n in range(4)],
                "UseMarkFilteringSet @hints",
            )
            emit("Next", ["sub passed by probe;"])
        emit("Done", ["sub [paused advance] by drawHint;"])
    stage(
        "Dismiss",
        [
            "sub @hints' " + "@hints " * n + "@tokens by NULL;"
            for n in range(len(hints))
        ],
        "UseMarkFilteringSet @hints",
    )
    # Show the complete command. Supplying the seat lets the next edit
    # replay the exact wall consumption without a search over claim trees.
    for seat in (1, 2, 3):
        for key in ("mayWin", "mayPung", "mayKong"):
            stage(
                f"From{seat}{key}",
                [f"sub stopped{seat} {key}' by live{seat}{key};"],
                f"UseMarkFilteringSet [{key}]",
            )
    stage("EndReview", ["sub [@budget probe] by NULL;"])
