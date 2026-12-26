"""Emit the live game in replay order. See docs/en/compiler.md."""

from functools import partial

from ..game import SEATS, plan_calls
from ..table import join
from .claims import route_claims, verify_claims
from .commands import read_commands
from .emitter import Emitter
from .history import pack_history
from .turns import project_round, views
from .wall import request_tiles
from .wins import opponent_wins


def replay(ctx: Emitter):
    """Project the wall, resolve opponents and leave East’s moves for the hand scorer."""
    read_commands(ctx)
    history = request_tiles(ctx)
    calls = route_claims(ctx)
    for q in SEATS:
        ctx.field(f"extraDraw{q}")
        ctx.field(f"shift{q}")
    project_round(ctx, 0)
    plans = plan_calls(
        calls,
        ctx.field,
        ctx.group,
        ctx.emit,
        ctx.definitions,
        partial(project_round, ctx),
    )
    ctx.erase(
        "Sources",
        join(f"give{q} take{q}" for q in range(4))
        + " rear extraDraw1 extraDraw2 extraDraw3 overLive "
        + join(f"@seed{i}_" for i in range(6)),
    )
    views(ctx)
    opponent_wins(ctx, plans)
    # Remember the source before removing any intermediary bot discard.
    # Otherwise South's claimed tile can make the next meld look like East's.
    ctx.field("claimedEast")
    ctx.definitions.append(
        "lookup MarkClaim { "
        + join(
            f"sub set{q}_{k} by claimedEast set{q}_{k};"
            for q in SEATS
            for k in plans[q]
        )
        + " } MarkClaim;"
    )
    ctx.emit("TagEast", ["sub @thrown0_ @chosen' lookup MarkClaim;"], "@throws @chosen")
    ctx.emit(
        "Taken",
        ["sub [@thrown1_ @thrown2_ @thrown3_]' @chosen by NULL;"],
        "@throws @chosen",
    )
    verify_claims(ctx, calls)
    pack_history(ctx, history)
    return plans
