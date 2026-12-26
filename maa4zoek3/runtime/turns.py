"""Project a provisional draw and discard stream for each round."""

from ..game import SEATS, TILES, keep_draw
from ..table import join
from ..wall import permutations
from .emitter import WALL_SIZE


def project_round(ctx, n):
    """Assign draws provisionally, retaining the requests for claim chains."""

    def step(name, lines, visible=None):
        ctx.emit(f"Project{n}" + name, lines, visible)

    step("StartClock", ["sub stateStart by stateStart progress0;"])
    step(
        "Requests",
        [f"sub take{q} by take{q} tickLive frontLive;" for q in range(4)]
        + [
            "sub rear by rear tickLive backLive;",
            *[f"sub extraDraw{q} by extraDraw{q} tickLive backLive;" for q in SEATS],
        ],
    )
    step(
        "Clock",
        ["sub [progress84 overLive] tickLive' by overLive;"]
        + [f"sub progress{i} tickLive' by progress{i + 1};" for i in range(WALL_SIZE)],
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
                for i in range(WALL_SIZE - 1)
            ]
            + [f"sub {req}' by from{side}0;"],
            f"@from{side} {req}",
        )
    step(
        "Indices",
        [
            "sub @fromHead by [" + join(f"wallSlot{i}" for i in range(52, 136)) + "];",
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
        ["sub @wallSlot by [" + join(f"physical{i // 4}" for i in range(136)) + "];"],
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
                + (f"held{q}_{t} shift{q};" if keep_draw(q, t) else f"thrown{q}_{t};")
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


def views(ctx):
    ctx.stage(
        "LiveOrder",
        ["sub liveFrame' dosort by sortView liveFrame;"],
        "UseMarkFilteringSet [liveFrame dosort]",
    )
    ctx.stage(
        "LiveReveal",
        ["sub liveFrame' doshow by liveOpen;"],
        "UseMarkFilteringSet [liveFrame doshow]",
    )
