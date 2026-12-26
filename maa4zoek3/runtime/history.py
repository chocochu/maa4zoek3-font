"""Pack East’s replay and roll back rejected instructions."""

from ..game import SEATS, TILES
from ..hand import MAX_DISCARDS
from .emitter import CONTESTS, WALL_SIZE


def pack_history(ctx, replay):
    # Move only East's history to a contiguous suffix. Pop the newest
    # instruction first. All other state is transparent to this pass.
    tokens = list(replay)
    ctx.group("histLive", tokens)
    packed = ctx.field("packed", len(tokens))
    # Each turn contributes a draw and discard (two symbols each).
    # A kong can add its declaration and supplement. Each of the four
    # sets can add two symbols, plus the final draw and settlement.
    # A claim may also check two earlier offers (two symbols
    # apiece) and a count of the passes the player actually made.
    depth = 13 + 4 * MAX_DISCARDS + (2 + 5) * 4 + 4
    ctx.field("turnError")
    ctx.emit("Reject", ["sub gather' badTurn by turnError gather;"], "gather badTurn")
    ctx.erase("ClearTurn", "badTurn")
    ctx.emit("Stack", ["sub gather by liveRack;"])
    for n in range(len(tokens)):
        ctx.definitions.append(
            f"lookup Pack{n} {{ sub liveRack by liveRack packed{n}; }} Pack{n};"
        )
    # Each pass consumes the last instruction and inserts it just after
    # liveRack. A transparent mark keeps both substitution positions stable.
    ctx.field("popped")
    ctx.definitions.append("lookup PopLive { sub @histLive by popped; } PopLive;")
    for i in range(depth):
        ctx.emit(
            "Pop" + str(i),
            [
                f"sub {g}' lookup PopLive liveRack' lookup Pack{n};"
                for n, g in enumerate(tokens)
            ],
            "@histLive liveRack",
        )
    ctx.erase("StackRest", "popped")
    # Only the most recent unclaimed discard needs a decision. Copy the
    # three candidate discards to the end, beyond the held tiles, where
    # the shared win and meld checks can inspect them in turn.
    for q in SEATS:
        ctx.field(f"option{q}_", 34)
        ctx.emit(
            f"Option{q}",
            [f"sub thrown{q}_{t} poll{q - 1}' by option{q}_{t};" for t in TILES],
            f"@thrown0_ @thrown{q}_ poll{q - 1}",
        )
    for q in (2, 3):
        ctx.emit(
            f"Again{q}",
            [f"sub repeat{q} @thrown{q}_ @option{q}_' by @again{q}_;"],
            f"repeat{q} @thrown0_ @thrown{q}_ @option{q}_",
        )
    ctx.erase("Repeats", "repeat2 repeat3")
    ctx.erase("NoPoll", "@poll")
    ctx.group("stopLive", [ctx.put("stopped" + str(q)) for q in SEATS])
    ctx.emit(
        "Review",
        [
            "sub livePass livePass liveRack' reviewTurn by local2;",
            "sub livePass liveRack' reviewTurn by local1;",
            "sub liveRack' reviewTurn by local0;",
        ],
        "livePass liveRack reviewTurn",
    )
    ctx.erase("NoMarkers", "reviewTurn livePass")
    ctx.field("retract")
    # Label West and North's draws so that an early call can retract
    # both the discard and the change of hand, even at wall exhaustion.
    for q in (2, 3):
        ctx.field(f"used{q}_", WALL_SIZE + 1)
    ctx.emit(
        "Identify",
        [f"sub @progress' @thrown{q}_ by @used{q}_;" for q in (2, 3)],
        "@progress @thrown0_ @thrown1_ @thrown2_ @thrown3_ @pendingClaim stateDraw",
    )
    bill = packed[tokens.index("hBill")]
    ctx.emit(
        "Pay",
        [f"sub payerLive{q} {bill}' by pay{q};" for q in SEATS],
        f"payerLive1 payerLive2 payerLive3 {bill}",
    )
    ctx.emit(
        "Replay",
        [
            f"sub {g} by {value};"
            for g, value in zip(packed, replay.values(), strict=True)
        ],
    )


def rollback(ctx):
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
        ctx.field(name)
    ctx.group("failedMove", ["failedCut", "failedClaim", "failedKong"])
    start = "[liveRack @localBudget]' " + "@rack " * 13
    ctx.emit(
        "Failed",
        [
            "sub " + start + "@rack [uni6253 uni932F] @tiles by failedCut;",
            "sub " + start + "@rack uni932F [bonus uni6478] by failedKong;",
            "sub " + start + "uni932F by failedClaim;",
        ],
        "liveRack @rack",
    )
    ctx.emit(
        "FirstBad",
        [
            "sub failedCut [uni6253 uni932F]' by unplayedCut;",
            "sub [failedClaim failedKong] uni932F' by skippedMove;",
        ],
        "@failedMove unplayedCut skippedMove",
    )
    tail = "[unplayedCut skippedMove skippedDraw]"
    ctx.emit(
        "Unplayed",
        [
            f"sub {tail} [uni6478 bonus]' by skippedDraw;",
            f"sub {tail} uni6253' by unplayedCut;",
            f"sub {tail} uni932F' @tiles by unplayedCut;",
            f"sub {tail} [@input @rack checkWin pay0 pay1 pay2 pay3 @passTiles needOnePass needTwoPass]' by skippedMove;",
        ],
    )
    ctx.definitions.extend(
        [
            "lookup RecallCut { sub @thrown0_ by retract; } RecallCut;",
            "lookup PairCut { sub unplayedCut by recalledCut; } PairCut;",
        ]
    )
    for i in range(MAX_DISCARDS):
        ctx.emit(
            f"Recall{i}",
            ["sub @thrown0_' lookup RecallCut unplayedCut' lookup PairCut;"],
            "@thrown0_ unplayedCut",
        )

    ctx.emit(
        "CancelRound",
        [
            (
                "sub retract [retract @progress @thrown0_ @thrown1_ @held1_ @used2_ "
                "@thrown2_ @held2_ @used3_ @thrown3_ @held3_ @pendingClaim "
                "stateDraw @botWins @chosen claimedEast payerLive1 payerLive2 payerLive3]' by NULL;"
            )
        ],
    )
    ctx.erase("ClearCut", "retract")
    # A failed kong cannot consume its supplement. A failed exposed
    # call also returns its source tile to the discarder.
    mask = "@pendingClaim @progress stateDraw @failedMove @thrown0_"
    ctx.definitions.append(
        "lookup Refund { sub [@progress stateDraw skippedDraw] by skippedMove; } Refund;"
    )
    # A hand can have four consecutive supplements at most. Stop at
    # the first discard, whose entire round was already retracted.
    for i in range(4):
        ctx.emit(
            f"Refund{i}",
            [
                (
                    "sub [stateDraw @pendingClaim] @progress' lookup Refund "
                    "stateDraw' lookup Refund [failedKong failedClaim]' skippedDraw' lookup Refund;"
                )
            ],
            mask + " skippedDraw recalledCut",
        )
    ctx.erase("ClearSuffix", "unplayedCut skippedMove skippedDraw recalledCut")
    ctx.emit(
        "ReturnClaim",
        ["sub @pendingClaim' failedClaim by @claimedFrom;"],
        mask,
    )
    ctx.emit(
        "Fallback",
        [f"sub rival{p}_{q}' failedClaim by ron{p}_{q};" for p, q in CONTESTS if q < p],
        "@rival failedClaim",
    )
    ctx.erase("ClearRival", "@rival")
    ctx.emit("KeepRack", ["sub @failedMove by turnError liveRack;"])
