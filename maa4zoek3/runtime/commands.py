"""Recognise a seed and validate the order of live commands."""

from .. import rules
from ..game import SEATS
from ..table import join, series
from .emitter import RUNS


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
        ("calledLive", [*pungs, *RUNS]),
    ):
        ctx.group(name, ["Ldo" + key for key in keys])
    ctx.field("badTurn")
    ctx.emit(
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
    for n in (2, 5):
        name = f"LiveBoot{n}"
        ctx.definitions.append(
            f"lookup {name} {{ "
            + join(f"sub digit{n}_{d} by digit{n}_{d} begin;" for d in range(10))
            + f" }} {name};"
        )
        ctx.emit(
            f"Begin{n}",
            (["ignore sub @digit2' @digit3;"] if n == 2 else [])
            + [f"sub @digit{n}' lookup {name};"],
        )
    # A ticket carries its seed before the typed settings. Start the
    # wall after the last setting so wind checks see all thirteen tiles.
    ctx.definitions.append(
        "lookup TicketBegin { "
        + join(f"sub {g} by {g} begin;" for g, _, _ in rules.vocabulary())
        + " } TicketBegin;"
    )
    ctx.emit(
        "TicketRules",
        [
            "ignore sub @settings' @settings;",
            *[
                "sub begin " + "@settings " * n + "@settings' lookup TicketBegin;"
                for n in range(4)
            ],
        ],
    )
    ctx.emit("TicketMove", ["sub begin' @settings by NULL;"])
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
