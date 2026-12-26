"""Resolve the final status and place hands and rivers on the board."""

from .. import rules
from ..game import SEATS, TILES
from ..hand import MAX_DISCARDS
from ..table import join, series
from .emitter import WALL_SIZE
from .settlement import price, settlement


def resume(ctx, plans):
    ctx.emit(
        "EndOnKong",
        [
            f"sub @supplements @thrown{q}_ won{q}' by supplementWin won{q};"
            for q in SEATS
        ],
        "@supplements @throws @botWins",
    )
    ctx.erase("Results", "@botWins")
    for p in SEATS:
        ctx.emit(
            f"TakeWin{p}",
            [f"sub @thrown{p}_' caught{p}_{q} by @loss{q}_;" for q in SEATS if p != q],
            f"@thrown{p}_",
        )
    ctx.emit(
        "Lose",
        [f"sub @thrown0_' lost{q} by @loss{q}_;" for q in SEATS],
        "@thrown0_",
    )
    ctx.emit(
        "RecallWest",
        ["sub @used2_' [stopped1 ended1] by retract;"],
        "@used2_ @thrown0_",
    )
    ctx.emit(
        "RecallNorth",
        ["sub @used3_' [stopped2 ended2] by retract;"],
        "@used3_ @thrown0_",
    )
    ctx.emit(
        "Unplay",
        ["sub retract [@thrown2_ @held2_ @used3_ @thrown3_ @held3_]' by NULL;"],
    )
    ctx.erase("CloseWindow", "retract @option1_ @option2_ @option3_ @again2_ @again3_")
    # An illegal command cannot pass an earlier offer to a future
    # winner. Once the winning turn is reached, freeze the result.
    ctx.emit("Freeze", ["sub turnError' @ended by NULL;"], "turnError")
    ctx.emit("RevealEnd", ["sub liveFrame' @ended by liveOpen;"], "liveFrame")
    for q in SEATS:
        ctx.emit(
            f"WinningTile{q}",
            [
                f"sub @held{q}_' ended{q} by @victory{q}_;",
                f"sub @thrown{q}_' ended{q} by @victory{q}_;",
            ],
            f"@thrown{q}_ @held{q}_",
        )
        ctx.emit(f"Keep{q}", [f"sub @thrown{q}_' @victory{q}_ by NULL;"])
    ctx.emit("PaidWinner", ["sub pendingBill' @ended by NULL;"], "pendingBill")
    winners = settlement(ctx)
    ctx.emit(
        "Restore",
        [
            "sub [@localBudget @stopLive @ended] by liveRack;",
            "sub @used2_ by @progress;",
            "sub @used3_ by @progress;",
        ],
    )
    for q in SEATS:
        ctx.emit(
            f"Retire{q}",
            [f"sub @held{q}_' " + f"@held{q}_ " * 13 + "by NULL;"],
            f"@held{q}_",
        )
    ctx.emit("Latest", ["sub @progress' @progress by NULL;"], "@progress")
    ctx.field("balance", WALL_SIZE + 1)
    ctx.emit(
        "Balance",
        [
            f"sub liveCount' progress{i} by balance{WALL_SIZE - i};"
            for i in range(WALL_SIZE + 1)
        ],
        "liveCount @progress",
    )
    ctx.field("liveIdle")
    ctx.field("liveFull")
    ctx.field("liveDone")
    ctx.field("liveFinal")
    ctx.group("liveWinHints", [f"live{q}mayWin" for q in SEATS])
    for q in SEATS:
        ctx.field(f"lastLive{q}_", 34)
        ctx.field(f"liveStatus{q}_", 34)
    ctx.emit(
        "EndTile",
        [
            f"sub thrown{q}_{t} by thrown{q}_{t} lastLive{q}_{t};"
            for q in SEATS
            for t in TILES
        ],
    )
    last = "stateStart stateDraw @lastLive1_ @lastLive2_ @lastLive3_"
    ctx.emit("Newest", ["sub [" + last + "]' [" + last + "] by NULL;"], last)
    ctx.emit(
        "Won",
        [
            "sub liveState' [@victory1_ @victory2_ @victory3_ @loss1_ @loss2_ @loss3_] by NULL;"
        ],
        "liveState @victory1_ @victory2_ @victory3_ @loss1_ @loss2_ @loss3_",
    )
    # A player drawing the last tile still gets a turn. A winning
    # discard offer must stay visible until East accepts or passes.
    ctx.emit(
        "LastDiscard",
        ["sub progress84 stateDraw' @thrown0_ by NULL;"],
        "progress84 stateDraw @thrown0_",
    )
    ctx.emit(
        "LastOffer",
        ["sub liveState' progress84 @liveWinHints by liveFinal;"],
        "liveState progress84 @liveWinHints",
    )
    ctx.emit(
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
    ctx.emit(
        "LastStatus",
        [
            f"sub liveFinal' lastLive{q}_{t} by liveStatus{q}_{t};"
            for q in SEATS
            for t in TILES
        ],
        "liveFinal " + last,
    )
    # Keep the last winning offer and let 過 close the game.
    ctx.emit(
        "LastHints",
        [
            "sub progress84 @liveWinHints [drawHint passHint]' by passHint;",
            "sub progress84 @liveWinHints [@liveHints mayChow]' by NULL;",
        ],
        "progress84 @hints @liveHints",
    )
    # A spent wall admits no further draws or melds.
    ctx.emit(
        "WallEnd",
        ["sub liveDone [@hints @liveHints]' by NULL;"],
        "liveDone @hints @liveHints",
    )
    ctx.erase("Indicators", last + " @progress payerLive1 payerLive2 payerLive3")
    rules.carry(ctx.stage, "liveRack")
    ctx.emit("ShowError", ["sub turnError liveRack' by invalid;"], "turnError liveRack")
    ctx.erase("ClearError", "turnError")
    ctx.emit(
        "DrawReceipt",
        ["sub liveDone pendingBill' by bill0_0_-1;"],
        "liveDone pendingBill",
    )
    ctx.emit(
        "EarlySettlement",
        ["sub pendingBill liveRack' by invalid;"],
        "pendingBill liveRack",
    )
    ctx.erase("ClearBill", "pendingBill")
    return price(ctx, plans, *winners)


def place_table(ctx, plans):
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
        ctx.field(prefix, 34)
        if kind == "h":
            ctx.field(f"covered{q}")
            ctx.emit(
                f"Hide{q}",
                [f"sub liveFrame @{src}' by covered{q};"],
                f"liveFrame @{src}",
            )
        for j in range(13 if kind == "h" else MAX_DISCARDS):
            key = f"{kind}{q}_{j}"
            slot, tag = "cell" + key, "pin" + key
            ctx.field(slot)
            ctx.field(tag)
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
            ctx.field(f"hiddenLive{q}")
            render.append(f"sub hiddenLive{q} by hand{q}_34;")
    # Allocate the cells before running the seat passes.
    ctx.emit("Panel", ["sub panel by " + join(panels) + ";"])
    ctx.emit("Pins", positions)
    for args in gathers:
        ctx.emit(*args)
    ctx.group("cellsLive", empty)
    ctx.group("pinsLive", anchors)
    ctx.emit(
        "Exposed",
        [
            f"sub set{q}_{k} by baseh{q}_11 open{q}_{k};"
            for q in SEATS
            for k in plans[q]
        ],
    )
    ctx.emit("Blank", ["sub @pinsLive' @cellsLive by NULL;"])
    ctx.erase("Vacant", "@cellsLive")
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
    ctx.emit(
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
    ctx.emit(
        "Wall",
        [
            f"sub balance{i} by remain{i} "
            + join(f"basew{j // 21}_{j % 21} wall{j // 21}_0" for j in range(i))
            + ";"
            for i in range(WALL_SIZE + 1)
        ],
    )
    ctx.emit(
        "Frame",
        ["sub [liveFrame liveOpen] by frame;", "sub liveRack by rackStart;"],
    )
