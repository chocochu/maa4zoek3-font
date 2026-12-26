"""Resolve competing wins and validate the winning rack."""

from ..calls import GROUPS
from ..game import SEATS, TILES, keep_draw
from ..hand import MAX_DISCARDS, ORPHANS, orphans, solver
from ..qualify import qualify
from ..table import join, series
from .emitter import CONTESTS
from .history import rollback

# Test honours first. A lone wind or dragon ends the standard
# hand check early, keeping long replays within shaping limits.
COUNT_FACES = (
    join(f"lookup BotplayCount{t}" for t in (*range(27, 34), *range(27)))
    + " lookup BotVerdict lookup BotOrphanTry "
    + join(f"lookup BotOrphan{t}" for t in ORPHANS)
    + " lookup BotOrphanDone"
)


def opponent_wins(ctx, plans):
    # Settlement survives truncation at the first winning event.
    ctx.field("invoice")
    ctx.emit(
        "Invoice",
        ["sub liveCount' [hBill pendingBill] by invoice liveCount;"],
        "liveCount hBill pendingBill",
    )

    # Evaluate both ways of winning at each point in the draw stream.
    # A seat holds the last thirteen tiles it kept. Keep a temporary
    # copy so the normal discard pass can paint the original history.
    ctx.field("botHand", 34)
    ctx.field("pledged", 34)
    ctx.field("frozenDraw")
    ctx.field("botOffer", 34)
    for g in ("testBot", "keepBot", "hitBot", "missBot", "forced"):
        ctx.field(g)
    for q in SEATS:
        ctx.field(f"won{q}")
        ctx.field(f"fell{q}")
        ctx.put(f"ended{q}")
        ctx.put(f"lost{q}")
        ctx.field(f"victory{q}_", 34)
        ctx.field(f"loss{q}_", 34)
    for p, q in CONTESTS:
        ctx.field(f"ron{p}_{q}")
        ctx.put(f"caught{p}_{q}")
    ctx.group(
        "ended",
        [f"{out}{q}" for out in ("lost", "ended") for q in SEATS]
        + [f"caught{p}_{q}" for p, q in CONTESTS],
    )
    ctx.group(
        "botWins",
        [f"{k}{q}" for k in ("won", "fell") for q in SEATS]
        + [f"ron{p}_{q}" for p, q in CONTESTS],
    )

    def symbols(t):
        return f"botHand{t} pledged{t} botOffer{t} tile{t}"

    defs, counts = solver(
        ctx.put,
        tag="Bot",
        symbols=symbols,
        prefix="play",
    )
    ctx.definitions.extend(defs)
    counts.extend(orphans("BotOrphan", "win", symbols))
    ctx.definitions.extend(x for x in counts if x != "lookupflag 0;")
    ctx.definitions.append("lookup TryBot { sub testBot by play0; } TryBot;")
    ctx.definitions.append(
        "lookup BotResult { sub win by hitBot; sub nothing by missBot; } BotResult;"
    )
    ctx.group("localBudget", [ctx.put("local" + str(i)) for i in range(3)])
    qualify(ctx.put, ctx.group, ctx.definitions, symbols)
    ctx.definitions.append(
        f"lookup TestDiscard {{ sub play0' {COUNT_FACES} lookup Qualify0; }} TestDiscard;"
    )

    def step(label, rules, visible):
        ctx.definitions.append(
            f"lookup {label} {{ lookupflag UseMarkFilteringSet [{visible}]; "
            + join(rules)
            + f" }} {label};"
        )

    for q in SEATS:
        test = f"lookup TryBot {COUNT_FACES} lookup Qualify{q} lookup BotResult"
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
    ctx.field("hitMark")
    ctx.definitions.append(
        "lookup ClearTest { sub hitBot by hitMark; sub missBot by NULL; } ClearTest;"
    )
    # An offer is inserted immediately after its source. Process
    # North first so South comes first on a shared winning discard.
    for q in reversed(SEATS):
        active = join(ctx.field(f"pending{q}_{k}")[0] for k in plans[q])
        ctx.group(f"pending{q}", active.split())
        ctx.definitions.append(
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
        ctx.emit(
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
        ctx.emit(
            f"Initial{q}",
            [f"sub @picked{q}_ @held{q}_ @botHand' by NULL;"],
            f"@picked{q}_ @held{q}_ @botHand",
        )
        ctx.emit(
            f"FreezeKeep{q}",
            [f"sub [@chosen{q} frozenDraw] keepBot' by frozenDraw;"],
            f"@chosen{q} frozenDraw keepBot",
        )
        for turn in range(4 * MAX_DISCARDS):
            ctx.emit(
                f"Try{q}_{turn}",
                [
                    "sub @botHand' lookup RetireOldest;",
                    f"sub @pledged' lookup Unpledge{q};",
                    f"sub @pending{q}' lookup Unlock{q};",
                    f"sub testBot' lookup OneTest{q};",
                ],
            )
            ctx.emit(
                f"Accept{q}_{turn}",
                [
                    "sub @botOffer' lookup Kept lookup ClearOffer;",
                    "sub [hitBot missBot]' lookup ClearTest;",
                ],
            )
        ctx.erase(
            f"Scratch{q}",
            f"@botHand keepBot frozenDraw @pledged @pending{q} "
            + join(plans[q])
            + " "
            + join(series("lock", 34)),
        )
        ctx.emit(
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
    ctx.emit("Nearest", ["sub ron2_1' ron2_3 by NULL;"])
    ctx.emit("FirstWinner", ["sub @botWins @botWins' by NULL;"])
    # East may outrank a later winner on West or North's discard.
    # Retain that winner until East's declaration passes the rack test.
    ctx.group("rival", [ctx.field(f"rival{p}_{q}")[0] for p, q in CONTESTS if q < p])
    ctx.emit(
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
    ctx.emit(
        "Committed",
        ["sub @botWins [" + later + "]' by forced;"],
        "@botWins forced " + later,
    )
    suffix = (
        join(f"@picked{q}_" for q in SEATS)
        + " @thrown0_ @progress @history @botWins @thrown1_ @thrown2_ @thrown3_ @held1_ @held2_ @held3_ @chosen passDue "
        + later
    )
    ctx.emit(
        "Stop",
        ["sub [@botWins forced] [" + suffix + "]' by NULL;"],
        "forced " + suffix,
    )
    ctx.emit(
        "StopPoll",
        ["sub forced [@poll reviewTurn livePass]' by NULL;"],
        "forced @poll reviewTurn livePass",
    )
    ctx.erase("ClearForced", "forced")
    for q in SEATS:
        # A self-draw stopped before the tentative swap and discard.
        ctx.emit(f"SelfTile{q}", [f"sub @picked{q}_' won{q} by @thrown{q}_;"])
    ctx.erase("ClearPicks", "@picked1_ @picked2_ @picked3_")


def check_win_claim(ctx):
    # Check every discard win before committing the tile, even when
    # no opponent is competing. A miss must go through ReturnClaim.
    ctx.group("contested", [ctx.put(f"contested{t}") for t in TILES])
    ctx.definitions.append(
        "lookup TestClaim { "
        + join(f"sub uni98DF tile{t} by contested{t};" for t in TILES)
        + " } TestClaim;"
    )
    ctx.emit(
        "CheckWinClaim",
        ["sub liveRack " + "@rack " * 13 + "uni98DF' lookup TestClaim;"],
        "liveRack @rack",
    )
    ctx.emit("TestClaim", [f"sub contested{t} by tile{t} play0;" for t in TILES])
    ctx.emit("ScoreClaim", ["sub play0' lookup TestDiscard;"])
    ctx.emit(
        "Verdict",
        [f"sub tile{t} win by contested{t};" for t in TILES]
        + ["sub @tiles nothing by uni932F;"],
    )
    ctx.emit("ValidClaim", [f"sub contested{t} by uni98DF tile{t};" for t in TILES])


def checks(ctx):
    check_win_claim(ctx)
    rollback(ctx)
    ctx.emit(
        "WinningClaim",
        ["sub @pendingClaim' [payerLive1 payerLive2 payerLive3] by NULL;"],
        "@pendingClaim payerLive1 payerLive2 payerLive3",
    )
    ctx.emit(
        "TakenEast", ["sub @thrown0_' claimedEast by NULL;"], "@throws claimedEast"
    )
    ctx.erase("ClearEast", "claimedEast")
    for q in SEATS:
        ctx.emit(
            f"KeepMeld{q}",
            [
                f"sub @reserved{q}_' " + f"@reserved{q}_ " * i + f"@chosen{q} by NULL;"
                for i in (2, 1, 0)
            ],
            f"@reserved{q}_ @chosen{q}",
        )
        ctx.emit(f"ReturnMeld{q}", [f"sub @reserved{q}_ by @held{q}_;"])
    ctx.emit("AcceptClaim", ["sub @pendingClaim by stateDraw;"])
    # A later move commits the previous decision window. A self-draw
    # in the current window still waits for East to pass earlier offers.
    for q in SEATS:
        ctx.emit(
            f"Ron{q}",
            [f"sub fell{q} [liveRack @localBudget]' by lost{q};"],
            f"fell{q} liveRack",
        )
        ctx.emit(f"Self{q}", [f"sub won{q} liveRack' by ended{q};"], f"won{q} liveRack")
    ctx.emit(
        "CommittedWin",
        [f"sub ron{p}_{q} liveRack' by caught{p}_{q};" for p, q in CONTESTS],
        "@botWins liveRack",
    )
    ctx.erase("Lost", "fell1 fell2 fell3")
