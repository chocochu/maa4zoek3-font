"""Deal packets and reserve draws from the front or back."""

from ..game import TILES
from ..table import join, series
from .emitter import WALL_SIZE


def request_tiles(ctx):
    # The packet order is the same as the variable table. The first
    # 52 physical positions are dealt before any front/back counters.
    for q in range(4):
        ctx.field(f"give{q}")
        ctx.field(f"take{q}")
        ctx.field(f"held{q}_", 34)
        ctx.field(f"picked{q}_", 34)
        ctx.field(f"thrown{q}_", 34)
    ctx.field("stateDraw")
    ctx.field("stateStart")
    ctx.field("rear")
    ctx.field("frontLive")
    ctx.field("backLive")
    ctx.field("tickLive")
    ctx.field("overLive")
    ctx.field("progress", WALL_SIZE + 1)
    ctx.field("fromHead", WALL_SIZE)
    ctx.field("fromTail", WALL_SIZE)
    ctx.field("wallSlot", 136)
    ctx.field("permuted", 136)
    ctx.field("physical", 34)
    ctx.field("shuffleKey")
    ctx.field("keyDigit", 10)
    for q in range(4):
        ctx.field(f"dealt{q}_", 34)
    for i in range(6):
        ctx.field(f"seed{i}_", 10)
    deal = ["panel", "stateStart"]
    for i in range(52):
        q = (i // 4) % 4 if i < 48 else i - 48
        deal.extend([f"give{q}", f"wallSlot{i}"])
    ctx.field("livePass")
    ctx.field("passDue")
    ctx.field("poll", 3)
    ctx.field("reviewTurn")
    ctx.field("gather")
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
        ctx.field(name)
    ctx.group("history", series("history", 34))
    # East's draw / discard alternation is validated by the same hand
    # interpreter used for static records. A new offer follows each discard.
    ctx.emit(
        "Passes",
        [
            "sub [@drops livePass] Ldopass' by livePass;",
            "sub Ldopass' by alert;",
        ],
        "livePass",
    )
    # A settlement request cannot pass an offer or commit a later win.
    # Keep it outside the hand replay until this discard is resolved.
    ctx.field("pendingBill")
    ctx.emit(
        "DeferBill", ["sub [@drops livePass] Ldobill' by pendingBill;"], "livePass"
    )
    # Remember passes before a claim. They count actionable offers,
    # so West may still be available after passing on South.
    ctx.emit(
        "SavePass",
        [
            "ignore sub livePass' Ldodraw;",
            "sub livePass' @liveMoves by passDue;",
        ],
        "livePass",
    )
    ctx.emit(
        "SaveEarlier",
        [
            "sub livePass' livePass passDue by passDue;",
            "sub livePass' passDue by passDue;",
        ],
        "livePass passDue",
    )
    ctx.emit("TrimPass", ["sub livePass' @liveMoves by NULL;"], "livePass")
    ctx.emit("TrimAgain", ["sub livePass' @liveMoves by NULL;"], "livePass")
    ctx.field("preEnd")
    ctx.emit(
        "Preview",
        ["sub @drops " + "livePass " * n + "tailRecord' by preEnd;" for n in (2, 1, 0)],
        "livePass tailRecord",
    )
    ctx.field("initialOnly")
    ctx.emit(
        "NoMoves",
        [
            "ignore sub begin' [@liveMoves alert livePass];",
            "sub begin' by initialOnly;",
        ],
        "begin alert livePass",
    )
    # A bare 食糊 after a discard refers to North, even after 過.
    ctx.stage("LiveRon", ["sub @drops Ldofinish' by Ldofinish3;"], "IgnoreMarks")
    ctx.emit(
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
