"""Route declarations, match source discards and count declined offers."""

from ..calls import GROUPS
from ..game import SEATS, TILES
from ..table import join
from .emitter import REVIEW, RUNS


def route_claims(ctx):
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
    for k in RUNS:
        calls.append(("Ldo" + k, 3, k, GROUPS[k][0]))
    for name, q, key, t in calls:
        token = ctx.field("request" + name)[0]
        requests.append(token)
        middle = ctx.field("route" + name)[0]
        links.append("sub take1 take2 take3 " + name + " by " + middle + ";")
    ctx.emit("Route", links, "take0 take1 take2 take3")
    ctx.group("unmatched", [name for name, q, key, t in calls])
    ctx.emit("BadClaim", ["sub @unmatched by alert;"])
    ctx.emit(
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
    ctx.group("liveRequests", requests)
    return calls


def claim_sources(calls):
    """Group every spelling by the actual discard it can take."""
    sources = {}
    for name, seat, tag, tile in calls:
        for t in TILES if tile is None else (tile,):
            sources.setdefault((seat, t, tag), []).append("request" + name)
    for (seat, t, tag), keys in sources.items():
        yield seat, t, tag, join(keys)


def repeats(q):
    # 蘇州過後無艇搭. In one uninterrupted turn the same tile would
    # complete exactly the same East rack on either discard.
    for p in range(1, q):
        gap = join(f"@thrown{j}_" for j in range(p + 1, q))
        for t in TILES:
            yield f"thrown{p}_{t} {gap}", f"thrown{q}_{t}"


def validate_requests(ctx, calls):
    # Routing a claim shortens the turn. Check the settled chain before
    # committing that shorter wall, while the draw requests still exist.
    ctx.group(
        "meldRequests",
        ["request" + name for name, _, op, _ in calls if op != "hWin"],
    )
    ctx.group("previewRack", [f"tile{t}" for t in TILES])
    ctx.group("previewSets", [*GROUPS, *[f"lock{t}" for t in TILES]])
    ctx.field("offerGate")
    ctx.field("checkedGate")
    ctx.field("winProbe", 34)
    ctx.field("passProbe", 34)
    ctx.field("badProbe")
    ctx.field("spendLive", 34)
    ctx.field("matchedSource")
    ctx.field("cancelled")
    ctx.field("rejected")
    ctx.emit(
        "Missed",
        [
            f"sub {earlier} {source} requestLdofinish{q}' by rejected;"
            for q in (2, 3)
            for earlier, source in repeats(q)
        ],
        "@throws @chosen @liveRequests",
    )
    # After the last draw the discard can only be claimed for a win.
    ctx.emit(
        "LastClaim",
        [f"sub progress84 @thrown{q}_ @meldRequests' by rejected;" for q in SEATS],
        "progress84 @throws @liveRequests",
    )
    ctx.emit(
        "BalanceRack",
        [
            f"sub {src}{t} by {src}{t} {dst}{t};"
            for src, dst in (
                ("held0_", "tile"),
                ("picked0_", "tile"),
                ("thrown0_", "spendLive"),
            )
            for t in TILES
        ],
    )

    def spend(tiles):
        return join(f"spendLive{t}" for t in tiles)

    ctx.emit(
        "PrivateCost",
        [
            f"sub {op} history{t}' by history{t} {spend([t] * n)} "
            + (f"h{t} lock{t} lock{t}" if n == 4 else "")
            + ";"
            for t in TILES
            for op, n in (("hHidden", 4), ("hAdd", 1))
        ],
    )
    costs = []
    for q, t, tag, keys in claim_sources(calls):
        if tag == "hWin":
            costs.append(
                f"sub thrown{q}_{t}' [{keys}] by thrown{q}_{t} winProbe{t} matchedSource;"
            )
            continue
        meld = {"hPung": f"p{t}", "hKong": f"k{t}"}.get(tag, tag)
        need = spend(GROUPS[meld][1:])
        costs.append(
            f"sub thrown{q}_{t}' [{keys}] by thrown{q}_{t} matchedSource {need} {meld} lock{GROUPS[meld][1]} lock{GROUPS[meld][2]};"
        )
    ctx.emit("MeldCost", costs, "@throws @chosen @liveRequests")
    check_passes(ctx)
    # A win ends the input. Use the same test as the live offers,
    # including the minimum, wind and previously exposed sets.
    ctx.emit("TrialWin", [f"sub winProbe{t} by botOffer{t} play0;" for t in TILES])
    ctx.emit("CheckTrial", ["sub play0' lookup ScorePassed;"])
    ctx.emit(
        "TrialReject",
        ["sub unavailable by badProbe;", "sub [offered @botOffer] by NULL;"],
    )
    ctx.emit(
        "RejectRequest",
        [
            "sub badProbe matchedSource @liveRequests' by rejected;",
            "ignore sub matchedSource @liveRequests';",
            "sub @liveRequests' by rejected;",
        ],
        "@throws badProbe matchedSource @spendLive @liveRequests",
    )
    ctx.erase(
        "ClearCosts",
        "matchedSource cancelled @spendLive @previewRack @previewSets badProbe @passProbe offerGate",
    )
    restore_turn(ctx)


def check_passes(ctx):
    # Open the rack at each claim with a pass. Until we have checked
    # that offer, later commands cannot spend the tiles visible here.
    ctx.emit(
        "Gate",
        ["sub matchedSource' @liveRequests passDue by offerGate matchedSource;"],
        "matchedSource @liveRequests passDue",
    )
    for p in (1, 2):
        ctx.emit(
            f"ProbeSeat{p}",
            [
                f"sub thrown{p}_{t}' "
                + join(f"@thrown{r}_" for r in range(p + 1, q + 1))
                + f" offerGate by thrown{p}_{t} passProbe{t};"
                for t in TILES
                for q in range(p + 1, 4)
            ],
            "@throws @chosen offerGate",
        )
    # A later cost consumes one earlier loose copy. Four sweeps cover
    # every physical copy, even if all four were held before any were used.
    # The next offer blocks spending across it until its passes are checked.
    cancel = []
    for t in TILES:
        pair = f"tile{t} spendLive{t}"
        ctx.definitions.append(
            f"lookup Spend{t} {{ lookupflag UseMarkFilteringSet [{pair} offerGate]; sub {pair} by cancelled; }} Spend{t};"
        )
        cancel.append(f"sub tile{t}' lookup Spend{t};")
    # At most four melds and a final win. Check earlier offers one
    # at a time so each trial sees only East's rack and one discard.
    for n in range(5):

        def step(name, lines, visible=None, n=n):
            ctx.emit(f"Preflight{n}" + name, lines, visible)

        for i in range(4):
            step(f"Spend{i}", cancel)
        step(
            "First",
            [
                "ignore sub [offerGate checkedGate] offerGate';",
                "sub offerGate' by checkedGate;",
            ],
            "offerGate checkedGate",
        )
        for i in (1, 0):
            step(
                f"Pass{i}",
                ["sub @passProbe' " + "@passProbe " * i + "checkedGate by @passTiles;"],
                "@passProbe checkedGate offerGate",
            )
            step(f"Pair{i}", ["sub @passTiles' lookup CheckPassed;"])
            step(f"Score{i}", ["sub play0' lookup ScorePassed;"])
            step(f"Remove{i}", ["sub @botOffer by NULL;"])
        step(
            "PassCheck",
            [
                "sub checkedGate' @liveRequests passDue passDue passDue by badProbe;",
                "ignore sub offered offered checkedGate' @liveRequests passDue passDue;",
                "sub checkedGate' @liveRequests passDue passDue by badProbe;",
                "ignore sub offered @passVerdict checkedGate';",
                "ignore sub offered checkedGate';",
                "sub checkedGate' by badProbe;",
            ],
            "@passVerdict checkedGate @liveRequests passDue",
        )
        step("Done", ["sub [checkedGate @passVerdict] by NULL;"])


def restore_turn(ctx):
    # Freeze at the first error, retaining passes before it. Resume after
    # the last actual discarder, which may differ from the requested seat.
    ctx.emit(
        "KeepPass",
        [
            "sub rejected' passDue passDue by livePass livePass rejected;",
            "sub rejected' passDue by livePass rejected;",
        ],
        "rejected passDue @throws @liveRequests",
    )
    tail = (
        "@chosen @liveRequests take0 take1 take2 take3 rear extraDraw1 extraDraw2 extraDraw3 "
        "dropAfter1 dropAfter2 dropAfter3 @thrown0_ @history hCut hHidden hAdd hSelf hBill "
        "pendingBill alert livePass passDue @poll reviewTurn gather badTurn rejected"
    )
    ctx.emit("CutRejected", [f"sub rejected [{tail}]' by NULL;"], tail)
    ctx.emit(
        "RestoreTurn",
        [
            f"sub @thrown{q}_ rejected' by "
            + join(f"take{r}" for r in range(q + 1, 4))
            + f" {REVIEW} badTurn;"
            for q in (1, 2)
        ]
        + [f"sub rejected' by {REVIEW} badTurn;"],
        "@throws rejected",
    )


def verify_claims(ctx, calls):
    # Each claim must come from the correct seat and match the discard.
    # Mark the source in place and retain just the player's instructions.
    rivers = join(f"@thrown{q}_" for q in range(4))
    # Keep the source until replay confirms that East actually had
    # the matching tiles. The river needs it back on a failed claim.
    ctx.group("pendingClaim", [g for q in SEATS for g in ctx.field(f"taken{q}_", 34)])
    ctx.group("claimedFrom", [f"thrown{q}_{t}" for q in SEATS for t in TILES])
    commits = []
    remove = []
    for q, t, tag, keys in claim_sources(calls):
        out = ctx.field(f"accept{tag}{q}_{t}")[0]
        remove.append(f"sub thrown{q}_{t} [{keys}] by {out};")
        if tag in RUNS:
            move = "hChow " + join(f"history{i}" for i in GROUPS[tag])
        else:
            move = f"{tag} history{t}"
        payer = f" payerLive{q}" if tag == "hWin" else ""
        commits.append(f"sub {out} by {move} taken{q}_{t}{payer};")
    for q in SEATS:
        ctx.field(f"payerLive{q}")
    # Recheck the actual rivers for the prompts after restoring any draws.
    for q in (2, 3):
        ctx.field(f"repeat{q}")
        ctx.field(f"again{q}_", 34)
        ctx.emit(
            f"Repeat{q}",
            [
                f"sub {earlier} {source}' by repeat{q} {source};"
                for earlier, source in repeats(q)
            ],
            rivers,
        )
    ctx.erase("ClearPass", "passDue")
    ctx.emit("Verify", remove, rivers + " @liveRequests")
    ctx.emit("Commit", commits + ["sub @liveRequests by alert;"])
    ctx.emit("StartHand", ["sub @held0_ by @history;"])
    ctx.emit("East", [f"sub picked0_{t} by stateDraw hDraw history{t};" for t in TILES])


def pass_rules(ctx):
    # At the exact discard being checked, South and West can offer
    # a win or a pair-based call. Only North can offer a chow.
    ctx.group("passTiles", [ctx.put(f"passTile{i}") for i in TILES])
    ctx.field("offered")
    ctx.field("unavailable")
    ctx.group("passVerdict", ["offered", "unavailable"])
    ctx.definitions.append(
        "lookup RecordPass { sub @passTiles by offered; } RecordPass;"
    )
    for i in TILES:
        ctx.definitions.append(
            f"lookup PairPass{i} {{ lookupflag UseMarkFilteringSet [tile{i}]; sub tile{i} tile{i} passTile{i}' lookup RecordPass; }} PairPass{i};"
        )
    ctx.definitions.append(
        "lookup CheckPassWin { "
        + join(f"sub passTile{i} by botOffer{i} play0;" for i in TILES)
        + " } CheckPassWin;"
    )
    ctx.definitions.append(
        "lookup ResolvePass { sub win by offered; sub nothing by unavailable; } ResolvePass;"
    )
    checks = join(f"lookup PairPass{i}" for i in TILES)
    ctx.definitions.append(
        f"lookup CheckPassed {{ sub @passTiles' {checks} lookup CheckPassWin; }} CheckPassed;"
    )
    ctx.definitions.append(
        "lookup ScorePassed { sub play0' lookup TestDiscard lookup ResolvePass; } ScorePassed;"
    )
