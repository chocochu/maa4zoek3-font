"""Read moves after a seed and validate their order."""

from ..game import SEATS
from ..table import join, series
from .emitter import RUNS


def read_commands(ctx):
    pungs = ["pong", *series("p", 34), *[f"pong{q}" for q in SEATS]]
    kongs = ["kong", *series("k", 34), *[f"kong{q}" for q in SEATS]]
    private = [*series("hide", 34), *series("add", 34)]
    drops = series("play", 34)
    claims = [*pungs, *kongs, *RUNS, *[f"finish{q}" for q in SEATS]]
    actions = ["draw", "finish", "bill", "pass", *drops, *private, *claims]
    ctx.group("liveKeys", ["do" + a for a in actions])
    inputs = ["Ldo" + a for a in actions]
    for g in inputs:
        ctx.put(g)
    ctx.group("liveMoves", inputs)
    ctx.stage(
        "LiveRead",
        ["sub [@digit5 @liveMoves] @liveKeys' by @liveMoves;"],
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
        ("calledLive", [*pungs, *RUNS]),
    ):
        ctx.group(name, ["Ldo" + key for key in keys])
    ctx.field("badTurn")
    ctx.emit(
        "Turn",
        [
            "sub badTurn @liveMoves' by badTurn;",
            "ignore sub @digit5 Ldodraw';",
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
    ctx.field("tailRecord")
    ctx.definitions.append(
        "lookup LiveEnd { "
        + join(f"sub {g} by {g} tailRecord;" for g in inputs)
        + " } LiveEnd;"
    )
    ctx.stage(
        "LiveEndOfInput",
        ["ignore sub @liveMoves' @liveMoves;", "sub @liveMoves' lookup LiveEnd;"],
        "IgnoreMarks",
    )
    ctx.field("begin")
    ctx.emit("Begin", [f"sub digit5_{d} by digit5_{d} begin;" for d in range(10)])
    # Until the wall has been shuffled, only the seed digits are bases.
    for g in (
        "liveFrame",
        "liveOpen",
        "liveCount",
        "liveState",
        "panel",
        "liveRack",
    ):
        ctx.field(g)
    ctx.emit("Header", ["sub live by liveFrame liveCount liveState;"])
