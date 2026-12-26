"""Route declarations, match source discards and count declined offers."""

from ..calls import GROUPS
from ..game import SEATS, TILES
from ..table import join
from .emitter import RUNS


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


def record_passes(ctx, rivers):
    # The claim ends the opponent sequence. Only earlier discards
    # can pay for a pass. Queue them before the claim in East's replay.
    mask = rivers + " @liveRequests passDue"
    for q in (1, 2):
        name = f"QueueOffer{q}"
        ctx.definitions.append(
            f"lookup {name} {{ "
            + join(
                f"sub thrown{q}_{t} by thrown{q}_{t} skipped history{t};" for t in TILES
            )
            + f" }} {name};"
        )
        ctx.emit(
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
        ctx.definitions.append(
            f"lookup {name} {{ "
            + join(
                f"sub thrown{q}_{t} by {token} thrown{q}_{t};"
                for q in SEATS
                for t in TILES
            )
            + f" }} {name};"
        )
    ctx.emit(
        "Charge",
        [
            f"sub [@thrown1_ @thrown2_ @thrown3_]' lookup ChargePass{n} @liveRequests "
            + "passDue " * n
            + ";"
            for n in (3, 2, 1)
        ],
        mask,
    )
    ctx.erase("ClearPass", "passDue")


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
    for q in SEATS:
        for t in TILES:
            source = f"thrown{q}_{t}"
            for tag in ("hPung", "hKong", "hWin"):
                keys = join(
                    "request" + name
                    for name, seat, key, tile in calls
                    if seat == q and key == tag and tile in (None, t)
                )
                out = ctx.field(f"accept{tag}{q}_{t}")[0]
                remove.append(f"sub {source} [{keys}] by {out};")
                commits.append(
                    f"sub {out} by {tag} history{t} taken{q}_{t}"
                    + (f" payerLive{q}" if tag == "hWin" else "")
                    + ";"
                )
            if q == 3:
                for k in RUNS:
                    if GROUPS[k][0] != t:
                        continue
                    out = ctx.field("accept" + k)[0]
                    remove.append(f"sub {source} requestLdo{k} by {out};")
                    commits.append(
                        f"sub {out} by hChow "
                        + join(f"history{i}" for i in GROUPS[k])
                        + f" taken{q}_{t};"
                    )
    for q in SEATS:
        ctx.field(f"payerLive{q}")
    # 蘇州過後無艇搭. In one uninterrupted round, the same tile
    # would complete exactly the same East rack on either discard.
    # Mark the repeat for both the typed claim and the decision window.
    for q in (2, 3):
        ctx.field(f"repeat{q}")
        ctx.field(f"again{q}_", 34)
        ctx.emit(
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
        ctx.emit(
            f"Missed{q}",
            [f"sub repeat{q} @thrown{q}_ requestLdofinish{q}' by alert;"],
            f"repeat{q} " + rivers + " @liveRequests",
        )
    # After the last draw the discard can only be claimed for a win.
    ctx.group(
        "meldRequests",
        ["request" + name for name, _, op, _ in calls if op != "hWin"],
    )
    ctx.emit(
        "LastClaim",
        [f"sub progress84 @thrown{q}_ @meldRequests' by alert;" for q in SEATS],
        "progress84 " + rivers + " @liveRequests",
    )
    record_passes(ctx, rivers)
    ctx.emit("Verify", remove, rivers + " @liveRequests")
    ctx.emit("Commit", commits + ["sub @liveRequests by alert;"])
    ctx.emit("StartHand", ["sub @held0_ by @history;"])
    ctx.emit("East", [f"sub picked0_{t} by stateDraw hDraw history{t};" for t in TILES])


def pass_rules(ctx):
    # At the exact discard being checked, South and West can offer
    # a win or a pair-based call. Only North can offer a chow.
    ctx.group("passTiles", [ctx.put(f"passTile{i}") for i in TILES])
    for name in (
        "checkOffer",
        "needOnePass",
        "needTwoPass",
        "paidPass",
        "passError",
    ):
        ctx.put(name)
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
    ctx.emit("TagOffers", [f"sub checkOffer tile{i} by passTile{i};" for i in TILES])
    checks = join(f"lookup PairPass{i}" for i in TILES)
    ctx.definitions.append(
        f"lookup CheckPassed {{ sub @passTiles' {checks} lookup CheckPassWin; }} CheckPassed;"
    )
    ctx.definitions.append(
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
