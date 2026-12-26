"""Score the winning rack and select the matching payment receipt."""

from .. import rules
from ..calls import GROUPS
from ..game import SEATS, TILES
from ..table import join


def settlement(ctx):
    # The status tile and the winner's final loose tiles form a second
    # scoring input. Only the shared hand scorer assigns faan and caps.
    reports = []
    invoices = []
    finish = []
    reports_by_seat = {}
    for q in SEATS:
        reports_by_seat[q] = []
        for payer in range(4):
            source = (
                f"ended{q}"
                if payer == q
                else f"lost{q}"
                if not payer
                else f"caught{payer}_{q}"
            )
            report = ctx.field(f"report{q}_{payer}")[0]
            reports.append(report)
            reports_by_seat[q].append(report)
            invoices.append(ctx.field(f"invoice{q}_{payer}")[0])
            ctx.put(f"paidBot{q}_{payer}")
            finish.append(f"sub {source} by {report} liveRack;")
    ctx.group("reports", reports)
    ctx.group("invoices", invoices)
    ctx.emit("Winner", finish)
    return reports_by_seat, reports


def price(ctx, plans, reports_by_seat, reports):
    ctx.field("priceHead")
    ctx.field("priceLast")
    ctx.field("supplementWin")
    ctx.field("priceDraw")
    ctx.field("priceClaim")
    for q in SEATS:
        ctx.field(f"source{q}_", 34)
        ctx.emit(
            f"PriceRack{q}",
            [
                f"sub {rep} by {rep} seat{q} priceHead"
                + (" priceDraw" if payer == q else " priceClaim")
                + " priceLast;"
                for payer, rep in enumerate(reports_by_seat[q])
            ],
        )
        ctx.emit(
            f"OpenPrice{q}",
            [
                f"sub set{q}_{k} seat{q} priceHead' by {k} lock{GROUPS[k][1]} lock{GROUPS[k][2]} priceHead;"
                for k in plans[q]
            ],
            f"@chosen{q} @seat priceHead",
        )
        ctx.emit(
            f"LastTile{q}",
            [f"sub [loss{q}_{t} victory{q}_{t}] priceLast' by tile{t};" for t in TILES],
            f"@loss{q}_ @victory{q}_ priceLast",
        )
        ctx.emit(
            f"CopyHeld{q}",
            [
                f"sub @held{q}_' "
                + f"@held{q}_ " * i
                + f"[{join(reports_by_seat[q])}] by @source{q}_;"
                for i in range(13)
            ],
            f"@held{q}_ @reports",
        )
    for t in TILES:
        ctx.definitions.append(
            f"lookup PushPrice{t} {{ sub priceHead by priceHead tile{t}; }} PushPrice{t};"
        )
    for q in SEATS:
        ctx.definitions.append(
            f"lookup ReturnPrice{q} {{ sub @source{q}_ by @held{q}_; }} ReturnPrice{q};"
        )
    for i in range(13):
        ctx.emit(
            f"PriceTile{i}",
            [
                f"sub source{q}_{t}' lookup ReturnPrice{q} priceHead' lookup PushPrice{t};"
                for q in SEATS
                for t in TILES
            ],
            "@source1_ @source2_ @source3_ priceHead",
        )
    ctx.erase("PriceHead", "priceHead")
    ctx.emit(
        "SupplementPrice",
        ["sub supplementWin priceDraw' by bonus;"],
        "supplementWin priceDraw",
    )
    ctx.erase("SupplementPriceEnd", "supplementWin")
    ctx.emit("DecidePrice", ["sub invoice @reports' by @invoices;"], "invoice @reports")
    ctx.erase("ClearInvoice", "invoice")
    # Keep a base glyph before the temporary hand so unrelated shelves
    # cannot enter the count. Copy the rules across the board anchors.
    for g in reports:
        ctx.put("start" + g)
    ctx.group("reportStart", ["start" + g for g in reports])

    # A base before East's rack would block rule propagation, so copy
    # the settings to this second rack only after East has received them.
    for kind in ("round", "cap"):
        ctx.emit(
            "Price" + kind,
            [
                f"sub {g} @seat' lookup Copy{g};"
                for g, _, _ in rules.vocabulary()
                if g.startswith(kind)
            ],
            f"@{kind} @seat",
        )
    for g, _, _ in rules.vocabulary():
        if g.startswith(("round", "cap")):
            ctx.definitions.append(
                f"lookup Copy{g} {{ "
                + join(f"sub seat{q} by seat{q} {g};" for q in SEATS)
                + f" }} Copy{g};"
            )
    ctx.group("paidBots", [f"paidBot{q}_{p}" for q in SEATS for p in range(4)])
    ctx.emit(
        "PreparePayment",
        [
            "sub @reports by @reportStart;",
            "sub @invoices by @paidBots;",
            "sub priceDraw by uni6478;",
            "sub priceClaim by uni98DF;",
        ],
    )
    return [
        "lookup ClearPriceTiles { lookupflag UseMarkFilteringSet [@rack @hits]; sub [@reportStart @paidBots] [@rack @hits]' by NULL; } ClearPriceTiles;",
        "lookup PriceTotal { lookupflag IgnoreMarks; "
        + join(
            f"sub {tag}{q}_{payer} faan{n} by {art}{q}_{payer}_{n};"
            for tag, art in (("startreport", "out"), ("paidBot", "bill"))
            for q in SEATS
            for payer in range(4)
            for n in range(14)
        )
        + " } PriceTotal;",
        "lookupflag 0;",
    ]
