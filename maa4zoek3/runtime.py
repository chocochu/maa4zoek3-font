"""OpenType transitions for all game records."""

from . import rules
from .calls import GROUPS
from .game import SEATS, TILES, keep_draw, plan_calls
from .hand import MAX_DISCARDS, ORPHANS, orphans, solver
from .qualify import qualify
from .table import join, series
from .wall import permutations

CONTESTS = [(p, q) for p in SEATS for q in SEATS if p != q]
N = 84


def opening(letters, put, group, stage, definitions):
    """Recognise a complete seed before tagging the command text."""
    put("live")
    definitions.append(
        "lookup LiveName { "
        + join(f"sub {letters(w)} by live;" for w in ("開枱", "開局"))
        + " } LiveName;"
    )
    guards = []
    for n in (6, 3):
        tail = f"[{letters('枱局')}] " + "@numerals " * n
        guards += [
            f"ignore sub {letters('開')}' {tail}@numerals;",
            f"sub {letters('開')}' lookup LiveName {tail};",
        ]
    stage("LiveGuard", guards)
    for i in range(6):
        group(f"digit{i}", [put(g) for g in series(f"digit{i}_", 10)])
        prev = "live" if not i else f"@digit{i - 1}"
        stage(
            f"LiveSeed{i}",
            [
                f"sub {prev} [{letters(abc)}]' by @digit{i};"
                for abc in ("0123456789", "零一二三四五六七八九")
            ],
        )


def runtime(put, group, stage, definitions):
    """Compile a stream of draws and discards, independent of seed value.

    All fields except the current instruction are GDEF marks. Each pass
    reads selected fields with a mark filter, leaving other fields intact.
    After East's ordinary replay, the two returned passes run on either
    side of the shared offer checks.
    """

    def field(name, count=0):
        gs = series(name, count) if count else [name]
        for g in gs:
            put(g, True)
        if count:
            group(name, gs)
        return gs

    def emit(name, rules, visible=None):
        stage(
            "Live" + name,
            rules,
            "UseMarkFilteringSet [" + visible + "]" if visible else "0",
        )

    def erase(name, symbols):
        emit(name, [f"sub [{symbols}] by NULL;"])

    runs = [k for k in GROUPS if k.startswith("ch")]

    # Test honours first. A lone wind or dragon ends the standard
    # hand check early, keeping long replays within shaping limits.
    count_faces = (
        join(f"lookup BotplayCount{t}" for t in (*range(27, 34), *range(27)))
        + " lookup BotVerdict lookup BotOrphanTry "
        + join(f"lookup BotOrphan{t}" for t in ORPHANS)
        + " lookup BotOrphanDone"
    )

    def read_commands():
        pungs = ["pong", *series("p", 34), *[f"pong{q}" for q in SEATS]]
        kongs = ["kong", *series("k", 34), *[f"kong{q}" for q in SEATS]]
        private = [*series("hide", 34), *series("add", 34)]
        drops = series("play", 34)
        claims = [*pungs, *kongs, *runs, *[f"finish{q}" for q in SEATS]]
        actions = ["draw", "finish", "bill", "pass", *drops, *private, *claims]
        group("liveKeys", ["do" + a for a in actions])
        inputs = ["Ldo" + a for a in actions]
        for g in inputs:
            put(g)
        group("liveMoves", inputs)
        stage(
            "LiveRead",
            ["sub [@digit2 @digit5 @liveMoves] @liveKeys' by @liveMoves;"],
            "IgnoreMarks",
        )

        # Reject out-of-turn moves before allocating draws. Preserve the
        # valid prefix, including any pending opponent offers, until Undo.
        for name, keys in (
            ("drops", drops),
            ("privateKongs", private),
            ("allKongs", [*private, *kongs]),
            ("callsLive", claims),
            ("drawnLive", ["draw", *private, *kongs]),
            ("calledLive", [*pungs, *runs]),
        ):
            group(name, ["Ldo" + key for key in keys])
        field("badTurn")
        emit(
            "Turn",
            [
                "sub badTurn @liveMoves' by badTurn;",
                "ignore sub [@digit2 @digit5] Ldodraw';",
                "ignore sub [@drops Ldopass] [Ldodraw Ldopass @callsLive]';",
                "ignore sub [@drawnLive @calledLive] @drops';",
                "sub " + "@allKongs " * 4 + "@privateKongs' by badTurn;",
                "ignore sub @drawnLive @privateKongs';",
                "sub [Ldodraw Ldopass @callsLive @drops @privateKongs]' by badTurn;",
            ],
            "badTurn",
        )

        # Mark the last action so the remaining offers can be decided from the
        # actual rack after East's discard has been applied.
        field("tailRecord")
        definitions.append(
            "lookup LiveEnd { "
            + join(f"sub {g} by {g} tailRecord;" for g in inputs)
            + " } LiveEnd;"
        )
        stage(
            "LiveEndOfInput",
            ["ignore sub @liveMoves' @liveMoves;", "sub @liveMoves' lookup LiveEnd;"],
            "IgnoreMarks",
        )
        field("begin")
        for n in (2, 5):
            name = f"LiveBoot{n}"
            definitions.append(
                f"lookup {name} {{ "
                + join(f"sub digit{n}_{d} by digit{n}_{d} begin;" for d in range(10))
                + f" }} {name};"
            )
            emit(
                f"Begin{n}",
                (["ignore sub @digit2' @digit3;"] if n == 2 else [])
                + [f"sub @digit{n}' lookup {name};"],
            )
        # A ticket carries its seed before the typed settings. Start the
        # wall after the last setting so wind checks see all thirteen tiles.
        definitions.append(
            "lookup TicketBegin { "
            + join(f"sub {g} by {g} begin;" for g, _, _ in rules.vocabulary())
            + " } TicketBegin;"
        )
        emit(
            "TicketRules",
            [
                "ignore sub @settings' @settings;",
                *[
                    "sub begin " + "@settings " * n + "@settings' lookup TicketBegin;"
                    for n in range(4)
                ],
            ],
        )
        emit("TicketMove", ["sub begin' @settings by NULL;"])
        # Until the wall has been shuffled, only the seed digits are bases.
        for g in (
            "liveFrame",
            "liveOpen",
            "liveCount",
            "liveState",
            "panel",
            "liveRack",
        ):
            field(g)
        emit("Header", ["sub live by liveFrame liveCount liveState;"])

    def request_tiles():
        # The packet order is the same as the variable table. The first
        # 52 physical positions are dealt before any front/back counters.
        for q in range(4):
            field(f"give{q}")
            field(f"take{q}")
            field(f"held{q}_", 34)
            field(f"picked{q}_", 34)
            field(f"thrown{q}_", 34)
        field("stateDraw")
        field("stateStart")
        field("rear")
        field("frontLive")
        field("backLive")
        field("tickLive")
        field("overLive")
        field("progress", 85)
        field("fromHead", 84)
        field("fromTail", 84)
        field("wallSlot", 136)
        field("permuted", 136)
        field("physical", 34)
        field("shuffleKey")
        field("keyDigit", 10)
        for q in range(4):
            field(f"dealt{q}_", 34)
        for i in range(6):
            field(f"seed{i}_", 10)
        deal = ["panel", "stateStart"]
        for i in range(52):
            q = (i // 4) % 4 if i < 48 else i - 48
            deal.extend([f"give{q}", f"wallSlot{i}"])
        field("livePass")
        field("passDue")
        field("poll", 3)
        field("reviewTurn")
        field("gather")
        replay = {f"history{i}": f"tile{i}" for i in TILES}
        replay.update(
            hDraw="uni6478",
            hCut="uni6253",
            hPung="uni78B0",
            hKong="uni69D3",
            hHidden="uni6697 uni69D3",
            hAdd="uni52A0 uni69D3",
            hChow="uni4E0A",
            hWin="uni98DF",
            hSelf="checkWin",
            hBill="pay0",
            alert="uni932F",
            overDraw="uni932F",
            skipped="checkOffer",
            needOne="needOnePass",
            needTwo="needTwoPass",
        )
        for name in replay:
            field(name)
        group("history", series("history", 34))
        # East's draw / discard alternation is validated by the same hand
        # interpreter used for static records. A new offer follows each discard.
        emit(
            "Passes",
            [
                "sub [@drops livePass] Ldopass' by livePass;",
                "sub Ldopass' by alert;",
            ],
            "livePass",
        )
        # A settlement request cannot pass an offer or commit a later win.
        # Keep it outside the hand replay until this discard is resolved.
        field("pendingBill")
        emit(
            "DeferBill", ["sub [@drops livePass] Ldobill' by pendingBill;"], "livePass"
        )
        # Remember passes before a claim. They count actionable offers,
        # so West may still be available after passing on South.
        emit(
            "SavePass",
            [
                "ignore sub livePass' Ldodraw;",
                "sub livePass' @liveMoves by passDue;",
            ],
            "livePass",
        )
        emit(
            "SaveEarlier",
            [
                "sub livePass' livePass passDue by passDue;",
                "sub livePass' passDue by passDue;",
            ],
            "livePass passDue",
        )
        emit("TrimPass", ["sub livePass' @liveMoves by NULL;"], "livePass")
        emit("TrimAgain", ["sub livePass' @liveMoves by NULL;"], "livePass")
        field("preEnd")
        emit(
            "Preview",
            [
                "sub @drops " + "livePass " * n + "tailRecord' by preEnd;"
                for n in (2, 1, 0)
            ],
            "livePass tailRecord",
        )
        field("initialOnly")
        emit(
            "NoMoves",
            [
                "ignore sub begin' [@liveMoves alert livePass];",
                "sub begin' by initialOnly;",
            ],
            "begin alert livePass",
        )
        # A bare 食糊 after a discard refers to North, even after 過.
        stage("LiveRon", ["sub @drops Ldofinish' by Ldofinish3;"], "IgnoreMarks")
        emit(
            "Program",
            ["sub initialOnly by " + join(deal) + " gather;"]
            + [
                "sub begin by " + join(deal) + ";",
                "sub Ldodraw by take0;",
                "sub Ldofinish by hSelf;",
                "sub Ldobill by hBill;",
                "sub tailRecord by gather;",
                "sub preEnd by gather poll0 poll1 poll2 reviewTurn;",
            ]
            + [
                f"sub Ldoplay{t} by hCut history{t} thrown0_{t} take1 take2 take3;"
                for t in TILES
            ]
            + [
                f"sub Ldo{kind}{t} by {tag} history{t} rear;"
                for kind, tag in (("hide", "hHidden"), ("add", "hAdd"))
                for t in TILES
            ],
        )
        return replay

    def route_claims():
        # A seat-qualified claim cancels draws by later seats before numbering
        # the wall. The source tile is read from the actual discard below.
        links = []
        requests = []
        calls = []
        for q in SEATS:
            for k, tag in (("pong", "hPung"), ("kong", "hKong"), ("finish", "hWin")):
                names = [f"Ldo{k}{q}"]
                if q == 3 and k != "finish":
                    names.append("Ldo" + k)
                for name in names:
                    calls.append((name, q, tag, None))
        for t in TILES:
            calls.extend([(f"Ldop{t}", 3, "hPung", t), (f"Ldok{t}", 3, "hKong", t)])
        for k in runs:
            calls.append(("Ldo" + k, 3, k, GROUPS[k][0]))
        for name, q, key, t in calls:
            token = field("request" + name)[0]
            requests.append(token)
            middle = field("route" + name)[0]
            links.append("sub take1 take2 take3 " + name + " by " + middle + ";")
        emit("Route", links, "take0 take1 take2 take3")
        group("unmatched", [name for name, q, key, t in calls])
        emit("BadClaim", ["sub @unmatched by alert;"])
        emit(
            "RouteTo",
            [
                "sub route"
                + name
                + " by "
                + join(f"take{i}" for i in range(1, q + 1))
                + " request"
                + name
                + (" rear" if key == "hKong" else "")
                + ";"
                for name, q, key, t in calls
            ],
        )
        group("liveRequests", requests)
        return calls

    def project_round(n):
        """Assign draws provisionally, retaining the requests for claim chains."""

        def step(name, lines, visible=None):
            emit(f"Project{n}" + name, lines, visible)

        step("StartClock", ["sub stateStart by stateStart progress0;"])
        step(
            "Requests",
            [f"sub take{q} by take{q} tickLive frontLive;" for q in range(4)]
            + [
                "sub rear by rear tickLive backLive;",
                *[
                    f"sub extraDraw{q} by extraDraw{q} tickLive backLive;"
                    for q in SEATS
                ],
            ],
        )
        step(
            "Clock",
            ["sub [progress84 overLive] tickLive' by overLive;"]
            + [f"sub progress{i} tickLive' by progress{i + 1};" for i in range(N)],
            "@progress tickLive overLive",
        )
        step("Over", ["sub overLive [frontLive backLive]' by NULL;"])
        step(
            "Overflow",
            ["sub [take0 rear] overLive' by overDraw;"],
        )

        for side, req in (("Head", "frontLive"), ("Tail", "backLive")):
            step(
                side,
                [
                    f"sub from{side}{i} {req}' by from{side}{i + 1};"
                    for i in range(N - 1)
                ]
                + [f"sub {req}' by from{side}0;"],
                f"@from{side} {req}",
            )
        step(
            "Indices",
            [
                "sub @fromHead by ["
                + join(f"wallSlot{i}" for i in range(52, 136))
                + "];",
                "sub @fromTail by ["
                + join(f"wallSlot{i}" for i in reversed(range(52, 136)))
                + "];",
            ],
        )
        for i, orders in reversed(list(enumerate(permutations()))):
            # Propagate each seed digit beside the slots in a linear walk.
            # Looking back to the seed for every slot exhausts HarfBuzz's
            # shaping budget when reassigning the queue after a call.
            step(
                f"Copy{i}",
                [f"sub wallSlot{j} by shuffleKey wallSlot{j};" for j in range(136)],
            )
            step(
                f"Carry{i}",
                [
                    f"sub [digit{i}_{d} keyDigit{d}] shuffleKey' by keyDigit{d};"
                    for d in range(10)
                ],
                "shuffleKey @keyDigit",
            )

            step(
                f"Mix{i}",
                [
                    f"sub keyDigit{d} @wallSlot' by ["
                    + join(f"permuted{j}" for j in order)
                    + "];"
                    for d, order in enumerate(orders)
                ],
                "@keyDigit @wallSlot",
            )
            step(
                f"Reset{i}",
                [
                    "sub [@keyDigit shuffleKey] by NULL;",
                    "sub @permuted by @wallSlot;",
                    f"sub @digit{i} by @seed{i}_;",
                ],
            )
        step(
            "Faces",
            [
                "sub @wallSlot by ["
                + join(f"physical{i // 4}" for i in range(136))
                + "];"
            ],
        )
        # Ignore the surviving count between the last draw and its face.
        sources = (
            "rear "
            + join(f"give{q} take{q}" for q in range(4))
            + " extraDraw1 extraDraw2 extraDraw3"
        )
        step(
            "Deal",
            [
                f"sub {action}{q} @physical' by @{name}{q}_;"
                for q in range(4)
                for action, name in (("give", "held"), ("take", "picked"))
            ]
            + ["sub rear @physical' by @picked0_;"]
            + [f"sub extraDraw{q} @physical' by @picked{q}_;" for q in SEATS],
            sources + " @physical",
        )

        # A seat keeps numbered tiles of its preferred suit and cycles the
        # oldest loose tile out. Other draws go directly to the river.
        for q in SEATS:
            step(
                f"Choose{q}",
                [
                    f"sub picked{q}_{t} by picked{q}_{t} "
                    + (
                        f"held{q}_{t} shift{q};"
                        if keep_draw(q, t)
                        else f"thrown{q}_{t};"
                    )
                    for t in TILES
                ],
            )
            step(
                f"Swap{q}",
                [
                    f"sub held{q}_{t} "
                    + f"@held{q}_ " * 13
                    + f"shift{q}' by thrown{q}_{t};"
                    for t in TILES
                ],
                f"@held{q}_ shift{q}",
            )

    def opponent_wins():
        # Settlement survives truncation at the first winning event.
        field("invoice")
        emit(
            "Invoice",
            ["sub liveCount' [hBill pendingBill] by invoice liveCount;"],
            "liveCount hBill pendingBill",
        )

        # Evaluate both ways of winning at each point in the draw stream.
        # A seat holds the last thirteen tiles it kept. Keep a temporary
        # copy so the normal discard pass can paint the original history.
        field("botHand", 34)
        field("pledged", 34)
        field("frozenDraw")
        field("botOffer", 34)
        for g in ("testBot", "keepBot", "hitBot", "missBot", "forced"):
            field(g)
        for q in SEATS:
            field(f"won{q}")
            field(f"fell{q}")
            put(f"ended{q}")
            put(f"lost{q}")
            field(f"victory{q}_", 34)
            field(f"loss{q}_", 34)
        for p, q in CONTESTS:
            field(f"ron{p}_{q}")
            put(f"caught{p}_{q}")
        group(
            "ended",
            [f"{out}{q}" for out in ("lost", "ended") for q in SEATS]
            + [f"caught{p}_{q}" for p, q in CONTESTS],
        )
        group(
            "botWins",
            [f"{k}{q}" for k in ("won", "fell") for q in SEATS]
            + [f"ron{p}_{q}" for p, q in CONTESTS],
        )

        def symbols(t):
            return f"botHand{t} pledged{t} botOffer{t} tile{t}"

        defs, counts = solver(
            put,
            tag="Bot",
            symbols=symbols,
            prefix="play",
        )
        definitions.extend(defs)
        counts.extend(orphans("BotOrphan", "win", symbols))
        definitions.extend(x for x in counts if x != "lookupflag 0;")
        definitions.append("lookup TryBot { sub testBot by play0; } TryBot;")
        definitions.append(
            "lookup BotResult { sub win by hitBot; sub nothing by missBot; } BotResult;"
        )
        group("localBudget", [put("local" + str(i)) for i in range(3)])
        qualify(put, group, definitions, symbols)
        definitions.append(
            f"lookup TestDiscard {{ sub play0' {count_faces} lookup Qualify0; }} TestDiscard;"
        )

        def step(label, rules, visible):
            definitions.append(
                f"lookup {label} {{ lookupflag UseMarkFilteringSet [{visible}]; "
                + join(rules)
                + f" }} {label};"
            )

        for q in SEATS:
            test = f"lookup TryBot {count_faces} lookup Qualify{q} lookup BotResult"
            step(
                f"OneTest{q}",
                [
                    "ignore sub [testBot hitBot missBot] testBot';",
                    f"sub testBot' {test};",
                ],
                "testBot hitBot missBot",
            )
        step(
            "Kept",
            ["sub keepBot @botOffer' [hitBot missBot] by @botHand;"],
            "keepBot @botHand @botOffer hitBot missBot",
        )
        step(
            "ClearOffer",
            ["sub @botOffer' [hitBot missBot] by NULL;"],
            "@botOffer hitBot missBot",
        )
        step(
            "RetireOldest",
            ["sub @botHand' " + "@botHand " * 13 + "by NULL;"],
            "@botHand",
        )
        field("hitMark")
        definitions.append(
            "lookup ClearTest { sub hitBot by hitMark; sub missBot by NULL; } ClearTest;"
        )
        # An offer is inserted immediately after its source. Process
        # North first so South comes first on a shared winning discard.
        for q in reversed(SEATS):
            active = join(field(f"pending{q}_{k}")[0] for k in plans[q])
            group(f"pending{q}", active.split())
            definitions.append(
                f"lookup UnlockSet{q} {{ "
                + join(
                    f"sub pending{q}_{k} by {k} lock{GROUPS[k][1]} lock{GROUPS[k][2]};"
                    for k in plans[q]
                )
                + f" }} UnlockSet{q};"
            )
            step(
                f"Unlock{q}",
                [
                    f"ignore sub [testBot hitBot missBot] @pending{q}';",
                    f"sub @pending{q}' lookup UnlockSet{q};",
                ],
                f"testBot hitBot missBot @pending{q}",
            )
            step(
                f"Unpledge{q}",
                [
                    "sub @pledged' " + "@pledged " * i + f"@pending{q} by NULL;"
                    for i in (2, 1, 0)
                ],
                f"@pledged testBot @pending{q}",
            )
            emit(
                f"TestSeat{q}",
                [f"sub held{q}_{t} by held{q}_{t} botHand{t};" for t in TILES]
                + [f"sub reserved{q}_{t} by reserved{q}_{t} pledged{t};" for t in TILES]
                + [f"sub set{q}_{k} by set{q}_{k} pending{q}_{k};" for k in plans[q]]
                + [
                    f"sub thrown{p}_{t} by thrown{p}_{t} botOffer{t} testBot;"
                    for p in range(4)
                    if p != q
                    for t in TILES
                ]
                + [
                    f"sub picked{q}_{t} by picked{q}_{t} "
                    + ("keepBot " if keep_draw(q, t) else "")
                    + f"botOffer{t} testBot;"
                    for t in TILES
                ],
            )
            # A kept draw enters the test rack only after testing self-draw.
            # Only the original thirteen held tiles start in the test rack.
            emit(
                f"Initial{q}",
                [f"sub @picked{q}_ @held{q}_ @botHand' by NULL;"],
                f"@picked{q}_ @held{q}_ @botHand",
            )
            emit(
                f"FreezeKeep{q}",
                [f"sub [@chosen{q} frozenDraw] keepBot' by frozenDraw;"],
                f"@chosen{q} frozenDraw keepBot",
            )
            for turn in range(4 * MAX_DISCARDS):
                emit(
                    f"Try{q}_{turn}",
                    [
                        "sub @botHand' lookup RetireOldest;",
                        f"sub @pledged' lookup Unpledge{q};",
                        f"sub @pending{q}' lookup Unlock{q};",
                        f"sub testBot' lookup OneTest{q};",
                    ],
                )
                emit(
                    f"Accept{q}_{turn}",
                    [
                        "sub @botOffer' lookup Kept lookup ClearOffer;",
                        "sub [hitBot missBot]' lookup ClearTest;",
                    ],
                )
            erase(
                f"Scratch{q}",
                f"@botHand keepBot frozenDraw @pledged @pending{q} "
                + join(plans[q])
                + " "
                + join(series("lock", 34)),
            )
            emit(
                f"Result{q}",
                [
                    f"sub @thrown0_ hitMark' by fell{q};",
                    f"sub @picked{q}_ hitMark' by won{q};",
                ]
                + [f"sub @thrown{p}_ hitMark' by ron{p}_{q};" for p in SEATS if p != q],
                f"@thrown0_ @thrown1_ @thrown2_ @thrown3_ @picked{q}_ hitMark",
            )
        # Winners appear in seat order. Only a West discard wraps around
        # between the two possible bot winners (North comes before South).
        emit("Nearest", ["sub ron2_1' ron2_3 by NULL;"])
        emit("FirstWinner", ["sub @botWins @botWins' by NULL;"])
        # East may outrank a later winner on West or North's discard.
        # Retain that winner until East's declaration passes the rack test.
        group("rival", [field(f"rival{p}_{q}")[0] for p, q in CONTESTS if q < p])
        emit(
            "EastFirst",
            [
                f"sub ron{p}_{q}' requestLdofinish{p} by rival{p}_{q};"
                for p, q in CONTESTS
                if q < p
            ],
            "@botWins @liveRequests @thrown0_",
        )
        # Remove everything after the first win except the replay buffer
        # and, on the last turn, the markers that control earlier offers.
        later = "@picked0_ @liveRequests hBill hCut hHidden hAdd hSelf alert overDraw"
        emit(
            "Committed",
            ["sub @botWins [" + later + "]' by forced;"],
            "@botWins forced " + later,
        )
        suffix = (
            join(f"@picked{q}_" for q in SEATS)
            + " @thrown0_ @progress @history @botWins @thrown1_ @thrown2_ @thrown3_ @held1_ @held2_ @held3_ @chosen passDue "
            + later
        )
        emit(
            "Stop",
            ["sub [@botWins forced] [" + suffix + "]' by NULL;"],
            "forced " + suffix,
        )
        emit(
            "StopPoll",
            ["sub forced [@poll reviewTurn livePass]' by NULL;"],
            "forced @poll reviewTurn livePass",
        )
        erase("ClearForced", "forced")
        for q in SEATS:
            # A self-draw stopped before the tentative swap and discard.
            emit(f"SelfTile{q}", [f"sub @picked{q}_' won{q} by @thrown{q}_;"])
        erase("ClearPicks", "@picked1_ @picked2_ @picked3_")

    def views():
        stage(
            "LiveOrder",
            ["sub liveFrame' dosort by sortView liveFrame;"],
            "UseMarkFilteringSet [liveFrame dosort]",
        )
        stage(
            "LiveReveal",
            ["sub liveFrame' doshow by liveOpen;"],
            "UseMarkFilteringSet [liveFrame doshow]",
        )

    def record_passes(rivers):
        # The claim ends the opponent sequence. Only earlier discards
        # can pay for a pass. Queue them before the claim in East's replay.
        mask = rivers + " @liveRequests passDue"
        for q in (1, 2):
            name = f"QueueOffer{q}"
            definitions.append(
                f"lookup {name} {{ "
                + join(
                    f"sub thrown{q}_{t} by thrown{q}_{t} skipped history{t};"
                    for t in TILES
                )
                + f" }} {name};"
            )
            emit(
                name,
                [
                    f"sub @thrown{q}_' lookup {name} "
                    + join(f"@thrown{p}_" for p in range(q + 1, last + 1))
                    + " @liveRequests passDue;"
                    for last in range(q + 1, 4)
                ],
                mask,
            )
        for n, token in [(3, "alert"), (2, "needTwo"), (1, "needOne")]:
            name = f"ChargePass{n}"
            definitions.append(
                f"lookup {name} {{ "
                + join(
                    f"sub thrown{q}_{t} by {token} thrown{q}_{t};"
                    for q in SEATS
                    for t in TILES
                )
                + f" }} {name};"
            )
        emit(
            "Charge",
            [
                f"sub [@thrown1_ @thrown2_ @thrown3_]' lookup ChargePass{n} @liveRequests "
                + "passDue " * n
                + ";"
                for n in (3, 2, 1)
            ],
            mask,
        )
        erase("ClearPass", "passDue")

    def verify_claims(calls):
        # Each claim must come from the correct seat and match the discard.
        # Mark the source in place and retain just the player's instructions.
        rivers = join(f"@thrown{q}_" for q in range(4))
        # Keep the source until replay confirms that East actually had
        # the matching tiles. The river needs it back on a failed claim.
        group("pendingClaim", [g for q in SEATS for g in field(f"taken{q}_", 34)])
        group("claimedFrom", [f"thrown{q}_{t}" for q in SEATS for t in TILES])
        commits = []
        remove = []
        for q in SEATS:
            for t in TILES:
                source = f"thrown{q}_{t}"
                for tag in ("hPung", "hKong", "hWin"):
                    keys = join(
                        "request" + name
                        for name, seat, key, tile in calls
                        if seat == q and key == tag and tile in (None, t)
                    )
                    out = field(f"accept{tag}{q}_{t}")[0]
                    remove.append(f"sub {source} [{keys}] by {out};")
                    commits.append(
                        f"sub {out} by {tag} history{t} taken{q}_{t}"
                        + (f" payerLive{q}" if tag == "hWin" else "")
                        + ";"
                    )
                if q == 3:
                    for k in runs:
                        if GROUPS[k][0] != t:
                            continue
                        out = field("accept" + k)[0]
                        remove.append(f"sub {source} requestLdo{k} by {out};")
                        commits.append(
                            f"sub {out} by hChow "
                            + join(f"history{i}" for i in GROUPS[k])
                            + f" taken{q}_{t};"
                        )
        for q in SEATS:
            field(f"payerLive{q}")
        # 蘇州過後無艇搭. In one uninterrupted round, the same tile
        # would complete exactly the same East rack on either discard.
        # Mark the repeat for both the typed claim and the decision window.
        for q in (2, 3):
            field(f"repeat{q}")
            field(f"again{q}_", 34)
            emit(
                f"Repeat{q}",
                [
                    f"sub thrown{p}_{t} "
                    + join(f"@thrown{j}_" for j in range(p + 1, q))
                    + f" thrown{q}_{t}' by repeat{q} thrown{q}_{t};"
                    for p in range(1, q)
                    for t in TILES
                ],
                rivers,
            )
            emit(
                f"Missed{q}",
                [f"sub repeat{q} @thrown{q}_ requestLdofinish{q}' by alert;"],
                f"repeat{q} " + rivers + " @liveRequests",
            )
        # After the last draw the discard can only be claimed for a win.
        group(
            "meldRequests",
            ["request" + name for name, _, op, _ in calls if op != "hWin"],
        )
        emit(
            "LastClaim",
            [f"sub progress84 @thrown{q}_ @meldRequests' by alert;" for q in SEATS],
            "progress84 " + rivers + " @liveRequests",
        )
        record_passes(rivers)
        emit("Verify", remove, rivers + " @liveRequests")
        emit("Commit", commits + ["sub @liveRequests by alert;"])
        emit("StartHand", ["sub @held0_ by @history;"])
        emit("East", [f"sub picked0_{t} by stateDraw hDraw history{t};" for t in TILES])

    def pack_history(replay):
        # Move only East's history to a contiguous suffix. Pop the newest
        # instruction first. All other state is transparent to this pass.
        tokens = list(replay)
        group("histLive", tokens)
        packed = field("packed", len(tokens))
        # Each turn contributes a draw and discard (two symbols each).
        # A kong can add its declaration and supplement. Each of the four
        # sets can add two symbols, plus the final draw and settlement.
        # A claim may also check two earlier offers (two symbols
        # apiece) and a count of the passes the player actually made.
        depth = 13 + 4 * MAX_DISCARDS + (2 + 5) * 4 + 4
        field("turnError")
        emit("Reject", ["sub gather' badTurn by turnError gather;"], "gather badTurn")
        erase("ClearTurn", "badTurn")
        emit("Stack", ["sub gather by liveRack;"])
        for n in range(len(tokens)):
            definitions.append(
                f"lookup Pack{n} {{ sub liveRack by liveRack packed{n}; }} Pack{n};"
            )
        # Each pass consumes the last instruction and inserts it just after
        # liveRack. A transparent mark keeps both substitution positions stable.
        field("popped")
        definitions.append("lookup PopLive { sub @histLive by popped; } PopLive;")
        for i in range(depth):
            emit(
                "Pop" + str(i),
                [
                    f"sub {g}' lookup PopLive liveRack' lookup Pack{n};"
                    for n, g in enumerate(tokens)
                ],
                "@histLive liveRack",
            )
        erase("StackRest", "popped")
        # Only the most recent unclaimed discard needs a decision. Copy the
        # three candidate discards to the end, beyond the held tiles, where
        # the shared win and meld checks can inspect them in turn.
        for q in SEATS:
            field(f"option{q}_", 34)
            emit(
                f"Option{q}",
                [f"sub thrown{q}_{t} poll{q - 1}' by option{q}_{t};" for t in TILES],
                f"@thrown0_ @thrown{q}_ poll{q - 1}",
            )
        for q in (2, 3):
            emit(
                f"Again{q}",
                [f"sub repeat{q} @thrown{q}_ @option{q}_' by @again{q}_;"],
                f"repeat{q} @thrown0_ @thrown{q}_ @option{q}_",
            )
        erase("Repeats", "repeat2 repeat3")
        erase("NoPoll", "@poll")
        group("stopLive", [put("stopped" + str(q)) for q in SEATS])
        emit(
            "Review",
            [
                "sub livePass livePass liveRack' reviewTurn by local2;",
                "sub livePass liveRack' reviewTurn by local1;",
                "sub liveRack' reviewTurn by local0;",
            ],
            "livePass liveRack reviewTurn",
        )
        erase("NoMarkers", "reviewTurn livePass")
        field("retract")
        # Label West and North's draws so that an early call can retract
        # both the discard and the change of hand, even at wall exhaustion.
        for q in (2, 3):
            field(f"used{q}_", 85)
        emit(
            "Identify",
            [f"sub @progress' @thrown{q}_ by @used{q}_;" for q in (2, 3)],
            "@progress @thrown0_ @thrown1_ @thrown2_ @thrown3_ @pendingClaim stateDraw",
        )
        bill = packed[tokens.index("hBill")]
        emit(
            "Pay",
            [f"sub payerLive{q} {bill}' by pay{q};" for q in SEATS],
            f"payerLive1 payerLive2 payerLive3 {bill}",
        )
        emit(
            "Replay",
            [
                f"sub {g} by {value};"
                for g, value in zip(packed, replay.values(), strict=True)
            ],
        )

    def check_win_claim():
        # Check every discard win before committing the tile, even when
        # no opponent is competing. A miss must go through ReturnClaim.
        group("contested", [put(f"contested{t}") for t in TILES])
        definitions.append(
            "lookup TestClaim { "
            + join(f"sub uni98DF tile{t} by contested{t};" for t in TILES)
            + " } TestClaim;"
        )
        emit(
            "CheckWinClaim",
            ["sub liveRack " + "@rack " * 13 + "uni98DF' lookup TestClaim;"],
            "liveRack @rack",
        )
        emit("TestClaim", [f"sub contested{t} by tile{t} play0;" for t in TILES])
        emit("ScoreClaim", ["sub play0' lookup TestDiscard;"])
        emit(
            "Verdict",
            [f"sub tile{t} win by contested{t};" for t in TILES]
            + ["sub @tiles nothing by uni932F;"],
        )
        emit("ValidClaim", [f"sub contested{t} by uni98DF tile{t};" for t in TILES])

    def rollback():
        # The wall is dealt before replay checks the rack. On failure, the
        # rack still contains every unexecuted command. Pair each remaining
        # 打 with a provisional East discard, working back from the newest.
        for name in (
            "failedCut",
            "failedClaim",
            "failedKong",
            "unplayedCut",
            "skippedMove",
            "skippedDraw",
            "recalledCut",
        ):
            field(name)
        group("failedMove", ["failedCut", "failedClaim", "failedKong"])
        start = "[liveRack @localBudget]' " + "@rack " * 13
        emit(
            "Failed",
            [
                "sub " + start + "@rack [uni6253 uni932F] @tiles by failedCut;",
                "sub " + start + "@rack uni932F [bonus uni6478] by failedKong;",
                "sub " + start + "uni932F by failedClaim;",
            ],
            "liveRack @rack",
        )
        emit(
            "FirstBad",
            [
                "sub failedCut [uni6253 uni932F]' by unplayedCut;",
                "sub [failedClaim failedKong] uni932F' by skippedMove;",
            ],
            "@failedMove unplayedCut skippedMove",
        )
        tail = "[unplayedCut skippedMove skippedDraw]"
        emit(
            "Unplayed",
            [
                f"sub {tail} [uni6478 bonus]' by skippedDraw;",
                f"sub {tail} uni6253' by unplayedCut;",
                f"sub {tail} uni932F' @tiles by unplayedCut;",
                f"sub {tail} [@input @rack checkWin pay0 pay1 pay2 pay3 @passTiles needOnePass needTwoPass]' by skippedMove;",
            ],
        )
        definitions.extend(
            [
                "lookup RecallCut { sub @thrown0_ by retract; } RecallCut;",
                "lookup PairCut { sub unplayedCut by recalledCut; } PairCut;",
            ]
        )
        for i in range(MAX_DISCARDS):
            emit(
                f"Recall{i}",
                ["sub @thrown0_' lookup RecallCut unplayedCut' lookup PairCut;"],
                "@thrown0_ unplayedCut",
            )

        emit(
            "CancelRound",
            [
                (
                    "sub retract [retract @progress @thrown0_ @thrown1_ @held1_ @used2_ "
                    "@thrown2_ @held2_ @used3_ @thrown3_ @held3_ @pendingClaim "
                    "stateDraw @botWins @chosen claimedEast payerLive1 payerLive2 payerLive3]' by NULL;"
                )
            ],
        )
        erase("ClearCut", "retract")
        # A failed kong cannot consume its supplement. A failed exposed
        # call also returns its source tile to the discarder.
        mask = "@pendingClaim @progress stateDraw @failedMove @thrown0_"
        definitions.append(
            "lookup Refund { sub [@progress stateDraw skippedDraw] by skippedMove; } Refund;"
        )
        # A hand can have four consecutive supplements at most. Stop at
        # the first discard, whose entire round was already retracted.
        for i in range(4):
            emit(
                f"Refund{i}",
                [
                    (
                        "sub [stateDraw @pendingClaim] @progress' lookup Refund "
                        "stateDraw' lookup Refund [failedKong failedClaim]' skippedDraw' lookup Refund;"
                    )
                ],
                mask + " skippedDraw recalledCut",
            )
        erase("ClearSuffix", "unplayedCut skippedMove skippedDraw recalledCut")
        emit(
            "ReturnClaim",
            ["sub @pendingClaim' failedClaim by @claimedFrom;"],
            mask,
        )
        emit(
            "Fallback",
            [
                f"sub rival{p}_{q}' failedClaim by ron{p}_{q};"
                for p, q in CONTESTS
                if q < p
            ],
            "@rival failedClaim",
        )
        erase("ClearRival", "@rival")
        emit("KeepRack", ["sub @failedMove by turnError liveRack;"])

    def checks():
        check_win_claim()
        rollback()
        emit(
            "WinningClaim",
            ["sub @pendingClaim' [payerLive1 payerLive2 payerLive3] by NULL;"],
            "@pendingClaim payerLive1 payerLive2 payerLive3",
        )
        emit(
            "TakenEast", ["sub @thrown0_' claimedEast by NULL;"], "@throws claimedEast"
        )
        erase("ClearEast", "claimedEast")
        for q in SEATS:
            emit(
                f"KeepMeld{q}",
                [
                    f"sub @reserved{q}_' "
                    + f"@reserved{q}_ " * i
                    + f"@chosen{q} by NULL;"
                    for i in (2, 1, 0)
                ],
                f"@reserved{q}_ @chosen{q}",
            )
            emit(f"ReturnMeld{q}", [f"sub @reserved{q}_ by @held{q}_;"])
        emit("AcceptClaim", ["sub @pendingClaim by stateDraw;"])
        # A later move commits the previous decision window. A self-draw
        # in the current window still waits for East to pass earlier offers.
        for q in SEATS:
            emit(
                f"Ron{q}",
                [f"sub fell{q} [liveRack @localBudget]' by lost{q};"],
                f"fell{q} liveRack",
            )
            emit(f"Self{q}", [f"sub won{q} liveRack' by ended{q};"], f"won{q} liveRack")
        emit(
            "CommittedWin",
            [f"sub ron{p}_{q} liveRack' by caught{p}_{q};" for p, q in CONTESTS],
            "@botWins liveRack",
        )
        erase("Lost", "fell1 fell2 fell3")

    def settlement():
        # The status tile and the winner's final loose tiles form a second
        # scoring input. Only the shared hand scorer assigns faan and caps.
        reports = []
        invoices = []
        finish = []
        reports_by_seat = {}
        for q in SEATS:
            reports_by_seat[q] = []
            for payer in range(4):
                source = (
                    f"ended{q}"
                    if payer == q
                    else f"lost{q}"
                    if not payer
                    else f"caught{payer}_{q}"
                )
                report = field(f"report{q}_{payer}")[0]
                reports.append(report)
                reports_by_seat[q].append(report)
                invoices.append(field(f"invoice{q}_{payer}")[0])
                put(f"paidBot{q}_{payer}")
                finish.append(f"sub {source} by {report} liveRack;")
        group("reports", reports)
        group("invoices", invoices)
        emit("Winner", finish)
        return reports_by_seat, reports

    def price(reports_by_seat, reports):
        field("priceHead")
        field("priceLast")
        field("supplementWin")
        field("priceDraw")
        field("priceClaim")
        for q in SEATS:
            field(f"source{q}_", 34)
            emit(
                f"PriceRack{q}",
                [
                    f"sub {rep} by {rep} seat{q} priceHead"
                    + (" priceDraw" if payer == q else " priceClaim")
                    + " priceLast;"
                    for payer, rep in enumerate(reports_by_seat[q])
                ],
            )
            emit(
                f"OpenPrice{q}",
                [
                    f"sub set{q}_{k} seat{q} priceHead' by {k} lock{GROUPS[k][1]} lock{GROUPS[k][2]} priceHead;"
                    for k in plans[q]
                ],
                f"@chosen{q} @seat priceHead",
            )
            emit(
                f"LastTile{q}",
                [
                    f"sub [loss{q}_{t} victory{q}_{t}] priceLast' by tile{t};"
                    for t in TILES
                ],
                f"@loss{q}_ @victory{q}_ priceLast",
            )
            emit(
                f"CopyHeld{q}",
                [
                    f"sub @held{q}_' "
                    + f"@held{q}_ " * i
                    + f"[{join(reports_by_seat[q])}] by @source{q}_;"
                    for i in range(13)
                ],
                f"@held{q}_ @reports",
            )
        for t in TILES:
            definitions.append(
                f"lookup PushPrice{t} {{ sub priceHead by priceHead tile{t}; }} PushPrice{t};"
            )
        for q in SEATS:
            definitions.append(
                f"lookup ReturnPrice{q} {{ sub @source{q}_ by @held{q}_; }} ReturnPrice{q};"
            )
        for i in range(13):
            emit(
                f"PriceTile{i}",
                [
                    f"sub source{q}_{t}' lookup ReturnPrice{q} priceHead' lookup PushPrice{t};"
                    for q in SEATS
                    for t in TILES
                ],
                "@source1_ @source2_ @source3_ priceHead",
            )
        erase("PriceHead", "priceHead")
        emit(
            "SupplementPrice",
            ["sub supplementWin priceDraw' by bonus;"],
            "supplementWin priceDraw",
        )
        erase("SupplementPriceEnd", "supplementWin")
        emit("DecidePrice", ["sub invoice @reports' by @invoices;"], "invoice @reports")
        erase("ClearInvoice", "invoice")
        # Keep a base glyph before the temporary hand so unrelated shelves
        # cannot enter the count. Copy the rules across the board anchors.
        for g in reports:
            put("start" + g)
        group("reportStart", ["start" + g for g in reports])

        # A base before East's rack would block rule propagation, so copy
        # the settings to this second rack only after East has received them.
        for kind in ("round", "cap"):
            emit(
                "Price" + kind,
                [
                    f"sub {g} @seat' lookup Copy{g};"
                    for g, _, _ in rules.vocabulary()
                    if g.startswith(kind)
                ],
                f"@{kind} @seat",
            )
        for g, _, _ in rules.vocabulary():
            if g.startswith(("round", "cap")):
                definitions.append(
                    f"lookup Copy{g} {{ "
                    + join(f"sub seat{q} by seat{q} {g};" for q in SEATS)
                    + f" }} Copy{g};"
                )
        group("paidBots", [f"paidBot{q}_{p}" for q in SEATS for p in range(4)])
        emit(
            "PreparePayment",
            [
                "sub @reports by @reportStart;",
                "sub @invoices by @paidBots;",
                "sub priceDraw by uni6478;",
                "sub priceClaim by uni98DF;",
            ],
        )
        return [
            "lookup ClearPriceTiles { lookupflag UseMarkFilteringSet [@rack @hits]; sub [@reportStart @paidBots] [@rack @hits]' by NULL; } ClearPriceTiles;",
            "lookup PriceTotal { lookupflag IgnoreMarks; "
            + join(
                f"sub {tag}{q}_{payer} faan{n} by {art}{q}_{payer}_{n};"
                for tag, art in (("startreport", "out"), ("paidBot", "bill"))
                for q in SEATS
                for payer in range(4)
                for n in range(14)
            )
            + " } PriceTotal;",
            "lookupflag 0;",
        ]

    def resume():
        emit(
            "EndOnKong",
            [
                f"sub @supplements @thrown{q}_ won{q}' by supplementWin won{q};"
                for q in SEATS
            ],
            "@supplements @throws @botWins",
        )
        erase("Results", "@botWins")
        for p in SEATS:
            emit(
                f"TakeWin{p}",
                [
                    f"sub @thrown{p}_' caught{p}_{q} by @loss{q}_;"
                    for q in SEATS
                    if p != q
                ],
                f"@thrown{p}_",
            )
        emit(
            "Lose",
            [f"sub @thrown0_' lost{q} by @loss{q}_;" for q in SEATS],
            "@thrown0_",
        )
        emit(
            "RecallWest",
            ["sub @used2_' [stopped1 ended1] by retract;"],
            "@used2_ @thrown0_",
        )
        emit(
            "RecallNorth",
            ["sub @used3_' [stopped2 ended2] by retract;"],
            "@used3_ @thrown0_",
        )
        emit(
            "Unplay",
            ["sub retract [@thrown2_ @held2_ @used3_ @thrown3_ @held3_]' by NULL;"],
        )
        erase("CloseWindow", "retract @option1_ @option2_ @option3_ @again2_ @again3_")
        # An illegal command cannot pass an earlier offer to a future
        # winner. Once the winning turn is reached, freeze the result.
        emit("Freeze", ["sub turnError' @ended by NULL;"], "turnError")
        emit("RevealEnd", ["sub liveFrame' @ended by liveOpen;"], "liveFrame")
        for q in SEATS:
            emit(
                f"WinningTile{q}",
                [
                    f"sub @held{q}_' ended{q} by @victory{q}_;",
                    f"sub @thrown{q}_' ended{q} by @victory{q}_;",
                ],
                f"@thrown{q}_ @held{q}_",
            )
            emit(f"Keep{q}", [f"sub @thrown{q}_' @victory{q}_ by NULL;"])
        emit("PaidWinner", ["sub pendingBill' @ended by NULL;"], "pendingBill")
        winners = settlement()
        emit(
            "Restore",
            [
                "sub [@localBudget @stopLive @ended] by liveRack;",
                "sub @used2_ by @progress;",
                "sub @used3_ by @progress;",
            ],
        )
        for q in SEATS:
            emit(
                f"Retire{q}",
                [f"sub @held{q}_' " + f"@held{q}_ " * 13 + "by NULL;"],
                f"@held{q}_",
            )
        emit("Latest", ["sub @progress' @progress by NULL;"], "@progress")
        field("balance", 85)
        emit(
            "Balance",
            [f"sub liveCount' progress{i} by balance{N - i};" for i in range(85)],
            "liveCount @progress",
        )
        field("liveIdle")
        field("liveFull")
        field("liveDone")
        field("liveFinal")
        group("liveWinHints", [f"live{q}mayWin" for q in SEATS])
        for q in SEATS:
            field(f"lastLive{q}_", 34)
            field(f"liveStatus{q}_", 34)
        emit(
            "EndTile",
            [
                f"sub thrown{q}_{t} by thrown{q}_{t} lastLive{q}_{t};"
                for q in SEATS
                for t in TILES
            ],
        )
        last = "stateStart stateDraw @lastLive1_ @lastLive2_ @lastLive3_"
        emit("Newest", ["sub [" + last + "]' [" + last + "] by NULL;"], last)
        emit(
            "Won",
            [
                "sub liveState' [@victory1_ @victory2_ @victory3_ @loss1_ @loss2_ @loss3_] by NULL;"
            ],
            "liveState @victory1_ @victory2_ @victory3_ @loss1_ @loss2_ @loss3_",
        )
        # A player drawing the last tile still gets a turn. A winning
        # discard offer must stay visible until East accepts or passes.
        emit(
            "LastDiscard",
            ["sub progress84 stateDraw' @thrown0_ by NULL;"],
            "progress84 stateDraw @thrown0_",
        )
        emit(
            "LastOffer",
            ["sub liveState' progress84 @liveWinHints by liveFinal;"],
            "liveState progress84 @liveWinHints",
        )
        emit(
            "State",
            [
                "sub liveState' progress84 stateDraw by liveFull;",
                "sub liveState' progress84 by liveDone;",
                "sub liveState' stateStart by liveIdle;",
                "sub liveState' stateDraw by liveFull;",
            ]
            + [
                f"sub liveState' lastLive{q}_{t} by liveStatus{q}_{t};"
                for q in SEATS
                for t in TILES
            ],
            "liveState progress84 " + last,
        )
        emit(
            "LastStatus",
            [
                f"sub liveFinal' lastLive{q}_{t} by liveStatus{q}_{t};"
                for q in SEATS
                for t in TILES
            ],
            "liveFinal " + last,
        )
        # Keep the last winning offer and let 過 close the game.
        emit(
            "LastHints",
            [
                "sub progress84 @liveWinHints [drawHint passHint]' by passHint;",
                "sub progress84 @liveWinHints [@liveHints mayChow]' by NULL;",
            ],
            "progress84 @hints @liveHints",
        )
        # A spent wall admits no further draws or melds.
        emit(
            "WallEnd",
            ["sub liveDone [@hints @liveHints]' by NULL;"],
            "liveDone @hints @liveHints",
        )
        erase("Indicators", last + " @progress payerLive1 payerLive2 payerLive3")
        rules.carry(stage, "liveRack")
        emit("ShowError", ["sub turnError liveRack' by invalid;"], "turnError liveRack")
        erase("ClearError", "turnError")
        emit(
            "DrawReceipt",
            ["sub liveDone pendingBill' by bill0_0_-1;"],
            "liveDone pendingBill",
        )
        emit(
            "EarlySettlement",
            ["sub pendingBill liveRack' by invalid;"],
            "pendingBill liveRack",
        )
        erase("ClearBill", "pendingBill")
        post_score.extend(price(*winners))
        place_table()

    def place_table():
        # Gather each seat into fixed positions before the scored rack.
        panels = []
        gathers = []
        empty = []
        anchors = []
        render = []
        positions = []
        for kind, q in [("h", q) for q in SEATS] + [("r", q) for q in range(4)]:
            src = ("held" if kind == "h" else "thrown") + str(q) + "_"
            prefix = f"loc{kind}{q}_"
            target = ("hand" if kind == "h" else "river") + str(q) + "_"
            field(prefix, 34)
            if kind == "h":
                field(f"covered{q}")
                emit(
                    f"Hide{q}",
                    [f"sub liveFrame @{src}' by covered{q};"],
                    f"liveFrame @{src}",
                )
            for j in range(13 if kind == "h" else MAX_DISCARDS):
                key = f"{kind}{q}_{j}"
                slot, tag = "cell" + key, "pin" + key
                field(slot)
                field(tag)
                empty.append(slot)
                anchors.append(tag)
                panels.append(slot)
                positions.append(f"sub {slot} by {tag} {slot};")
                match = [f"sub {slot} {src}{t} by {prefix}{t};" for t in TILES]
                see = f"{slot} @{src}"
                if kind == "h":
                    match.append(f"sub {slot} covered{q} by hiddenLive{q};")
                    see += f" covered{q}"
                gathers.append(("Place" + key, match, see))
                render.append(f"sub {tag} by base{key};")
            render.append(f"sub @{prefix} by [" + join(series(target, 34)) + "];")
            if kind == "h":
                field(f"hiddenLive{q}")
                render.append(f"sub hiddenLive{q} by hand{q}_34;")
        # Allocate the cells before running the seat passes.
        emit("Panel", ["sub panel by " + join(panels) + ";"])
        emit("Pins", positions)
        for args in gathers:
            emit(*args)
        group("cellsLive", empty)
        group("pinsLive", anchors)
        emit(
            "Exposed",
            [
                f"sub set{q}_{k} by baseh{q}_11 open{q}_{k};"
                for q in SEATS
                for k in plans[q]
            ],
        )
        emit("Blank", ["sub @pinsLive' @cellsLive by NULL;"])
        erase("Vacant", "@cellsLive")
        for q in SEATS:
            render.append(
                f"sub @loss{q}_ by ["
                + join(f"status{4 + q}_{t}_False" for t in TILES)
                + "];"
            )
            render.append(
                f"sub @victory{q}_ by ["
                + join(f"status{4 + q}_{t}_True" for t in TILES)
                + "];"
            )
        emit(
            "Paint",
            render
            + [
                "sub liveIdle by status0_-1_False;",
                "sub liveFull by status4_-1_False;",
                "sub liveDone by status8_-1_False;",
            ]
            + [
                f"sub liveStatus{q}_{t} by status{q}_{t}_False;"
                for q in SEATS
                for t in TILES
            ],
        )
        emit(
            "Wall",
            [
                f"sub balance{i} by remain{i} "
                + join(f"basew{j // 21}_{j % 21} wall{j // 21}_0" for j in range(i))
                + ";"
                for i in range(85)
            ],
        )
        emit(
            "Frame",
            ["sub [liveFrame liveOpen] by frame;", "sub liveRack by rackStart;"],
        )

    def pass_rules():
        # At the exact discard being checked, South and West can offer
        # a win or a pair-based call. Only North can offer a chow.
        group("passTiles", [put(f"passTile{i}") for i in TILES])
        for name in (
            "checkOffer",
            "needOnePass",
            "needTwoPass",
            "paidPass",
            "passError",
        ):
            put(name)
        field("offered")
        field("unavailable")
        group("passVerdict", ["offered", "unavailable"])
        definitions.append(
            "lookup RecordPass { sub @passTiles by offered; } RecordPass;"
        )
        for i in TILES:
            definitions.append(
                f"lookup PairPass{i} {{ lookupflag UseMarkFilteringSet [tile{i}]; sub tile{i} tile{i} passTile{i}' lookup RecordPass; }} PairPass{i};"
            )
        definitions.append(
            "lookup CheckPassWin { "
            + join(f"sub passTile{i} by botOffer{i} play0;" for i in TILES)
            + " } CheckPassWin;"
        )
        definitions.append(
            "lookup ResolvePass { sub win by offered; sub nothing by unavailable; } ResolvePass;"
        )
        emit("TagOffers", [f"sub checkOffer tile{i} by passTile{i};" for i in TILES])
        checks = join(f"lookup PairPass{i}" for i in TILES)
        definitions.append(
            f"lookup CheckPassed {{ sub @passTiles' {checks} lookup CheckPassWin; }} CheckPassed;"
        )
        definitions.append(
            "lookup ScorePassed { sub play0' lookup TestDiscard lookup ResolvePass; } ScorePassed;"
        )
        return [
            "lookupflag UseMarkFilteringSet [@rack]; sub "
            + "@rack " * 13
            + "@passTiles' lookup CheckPassed;",
            "lookupflag 0; sub play0' lookup ScorePassed;",
            "sub @botOffer by NULL;",
            (
                "sub offered offered needTwoPass' by paidPass; "
                "sub offered @passVerdict needOnePass' by paidPass; "
                "sub offered needOnePass' by paidPass; "
                "sub [@passVerdict @rack] [needOnePass needTwoPass]' by passError;"
            ),
            (
                "sub @passVerdict' @passVerdict [paidPass passError uni932F] by NULL; "
                "sub @passVerdict' [paidPass passError uni932F] by NULL;"
            ),
            "sub paidPass by NULL; sub passError by uni932F;",
        ]

    post_score = []
    read_commands()
    replay = request_tiles()
    calls = route_claims()
    for q in SEATS:
        field(f"extraDraw{q}")
        field(f"shift{q}")
    project_round(0)
    plans = plan_calls(calls, field, group, emit, definitions, project_round)
    erase(
        "Sources",
        join(f"give{q} take{q}" for q in range(4))
        + " rear extraDraw1 extraDraw2 extraDraw3 overLive "
        + join(f"@seed{i}_" for i in range(6)),
    )
    views()
    opponent_wins()
    # Remember the source before removing any intermediary bot discard.
    # Otherwise South's claimed tile can make the next meld look like East's.
    field("claimedEast")
    definitions.append(
        "lookup MarkClaim { "
        + join(
            f"sub set{q}_{k} by claimedEast set{q}_{k};"
            for q in SEATS
            for k in plans[q]
        )
        + " } MarkClaim;"
    )
    emit("TagEast", ["sub @thrown0_ @chosen' lookup MarkClaim;"], "@throws @chosen")
    emit(
        "Taken",
        ["sub [@thrown1_ @thrown2_ @thrown3_]' @chosen by NULL;"],
        "@throws @chosen",
    )
    verify_claims(calls)
    pack_history(replay)
    return checks, resume, pass_rules(), post_score, plans
