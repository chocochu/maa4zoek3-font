"""Square board layout. All coordinates are relative to the player's baseline."""

from functools import cache
from math import cos, radians, sin

from fontTools.ttLib.tables.C_O_L_R_ import LayerRecord

from .hand import MAX_DISCARDS, PATTERNS, SEALS, TOTALS
from .rules import CAPS, WINDS
from .table import join, rot, series
from .tiles import BASE, GOLD, GREEN, IVORY, JADE, LIGHT, RED, SHADE

CX, CY = 5760, 5470
MARGIN = 552


def layout(a, boards, put, group, stage, score, prefixes):
    anchors = []
    inks = list(a.tiles())
    square = a.shape

    def label(s, x, y, h, color):
        layers = []
        for i, c in enumerate(s):
            g = a.g[a.f.getBestCmap()[ord(c)]]
            w = min(round(h * 0.96), round(1.85 * (g.xMax - g.xMin)))
            height = min(h, round(1.85 * (g.yMax - g.yMin)))
            cx = x + (i - (len(s) - 1) / 2) * h * 1.15
            layers.append(
                a.letter(c, round(cx - w / 2), round(y - height / 2), w, height, color)
            )
        return layers

    def art(g, parts):
        a.stack(g, parts, [p.name for p in parts])
        return g

    def pos(g, x, y):
        put(g)
        anchors.append(f"pos base {g} <anchor {x} {y}> mark @piece;")
        return g

    def spot(k, q, i):
        if k == "h":
            x, y = rot(q, (i - 6) * 682, -4970)
        elif k == "r":
            x, y = rot(q, (i % 8 - 2) * 476, -1620 - (i // 8) * 637)
            x, y = round(x), round(y)
        else:
            x, y = rot(q, (i - 10) * 333, -3790)
        return pos(f"base{k}{q}_{i}", CX + x, CY + y)

    for q in range(4):
        for i in range(MAX_DISCARDS):
            spot("r", q, i)
        for i in range(13):
            spot("h", q, i)
        for i in range(21):
            spot("w", q, i)

    cloth = [
        square(BASE, 0, -1440, 11520, 12490, 330),
        square(GOLD, 70, -1370, 11380, 12350, 280),
        square(BASE, 104, -1336, 11312, 12282, 252),
        square(JADE, 167, -212, 11186, 11132, 190),
    ]
    # A single face-down tile occupies the same line as a played hand.
    # Its right edge is the insertion point in TextEdit.
    cover = [
        *cloth,
        *label("麻雀體", CX, 9300, 875, GOLD),
        *label("輸入", 4620, -784, 510, IVORY),
        *label("開枱", 6310, -784, 674, GOLD),
    ]
    for x in (1680, 7810):
        cover.append(square(GOLD, x, 9270, 2030, 30, 15))
    shadow = square(BASE, -2010, -2780, 4020, 5540, 409)
    tile = [
        shadow,
        square(SHADE, -1990, -2640, 3980, 5440, 395),
        square(IVORY, -1990, -2450, 3980, 5380, 390),
        square(GREEN, -1930, -2230, 3860, 5100, 352),
        square(JADE, -1870, -2080, 3740, 4980, 306),
        square(BASE, -1580, -1800, 3160, 4420, 135),
        square(GREEN, -1530, -1730, 3060, 4300, 102),
        square(JADE, -1460, -1670, 2920, 4160, 78),
    ]
    angle = radians(-9)
    for layers, x, y in (([shadow], CX + 255, 3960), (tile, CX, 4350)):
        transform = (cos(angle), sin(angle), -sin(angle), cos(angle), x, y)
        for layer in layers:
            cover.append(LayerRecord(a.part(layer.name, transform), layer.colorID))
    art("sealed", cover)
    a.f["hmtx"].metrics["sealed"] = (11520, 0)
    parts = [
        *cloth,
        square(BASE, 4430, CY - 1230, 2660, 2460, 240),
        square(GOLD, 4460, CY - 1200, 2600, 2400, 210),
        square(BASE, 4490, CY - 1170, 2540, 2340, 190),
        square(JADE, 4680, CY + 112, 2160, 902, 105),
        *label("東", 9300, -796, 509, GOLD),
        *label("家", 9900, -796, 509, GOLD),
    ]
    for q in (1, 2, 3):
        x, y = rot(q, -4765, -4900)
        parts += label(WINDS[q], CX + x, CY + y, 420, GOLD)
    art("frame", parts)
    a.put("offset", width=MARGIN)
    a.put("pad", width=744)
    a.put("rightEdge", width=MARGIN)
    art(
        "invalid",
        [
            square(RED, 130, -1290, 10110, 1000, 100),
            *label("錯返去", 5200, -812, 630, LIGHT),
        ],
    )
    a.f["hmtx"].metrics["invalid"] = (MARGIN, 130)
    for n in range(85):
        art("remain" + str(n), label(str(n).zfill(2), CX, CY + 576, 669, LIGHT))

    # Legal calls sit on the footer below the current 13-tile rack.
    for i, (name, word) in enumerate(
        [("mayWin", "食糊"), ("mayPung", "碰"), ("mayKong", "槓"), ("mayChow", "上")]
    ):
        art(name, label(word, -8900 + i * 1480, -790, 572, GOLD))
    for q in (1, 2, 3):
        for i, (key, word) in enumerate(
            (("mayWin", "食糊"), ("mayPung", "碰"), ("mayKong", "槓"))
        ):
            name = f"live{q}{key}"
            art(name, label(WINDS[q] + word, -9080 + i * 1610, -790, 478, GOLD))
    for name, word in [("passHint", "過"), ("drawHint", "摸")]:
        art(name, label(word, -3020, -790, 538, LIGHT))
    for i, word in enumerate(prefixes):
        art("typing" + str(i), label(word, -9200, -780, 520, IVORY))
    for kind, word in [("win", "自摸"), ("claimed", "食糊")]:
        x = CX - 10968
        art(
            "finish" + kind,
            [
                square(BASE, x - 1160, CY - 1050, 2320, 1100, 70),
                *label(word, x, CY - 530, 660, GOLD),
            ],
        )

    @cache
    def status(p, t, won):
        name = "status" + str(p) + "_" + str(t) + "_" + str(won)
        if p in (0, 4, 8):
            lines = label({0: "摸牌", 4: "打牌", 8: "流局"}[p], CX, CY - 530, 630, GOLD)
        elif p < 4:
            lines = label(WINDS[p] + "打", CX - 460, CY - 530, 479, GOLD)
        else:
            lines = label(
                WINDS[p - 4] + ("自摸" if won else "食糊"),
                CX - 387,
                CY - 520,
                428,
                GOLD,
            )
        if t >= 0:
            for layer in a.layers["face" + str(t)]:
                lines.append(
                    LayerRecord(
                        a.part(layer.name, (0.85, 0, 0, 0.85, CX + 415, CY - 860)),
                        layer.colorID,
                    )
                )
        return art(name, lines)

    for q in range(1, 4):
        for tile in range(34):
            status(q, tile, False)
            status(q + 4, tile, True)
            status(q + 4, tile, False)

    @cache
    def result(winner, payer, n):
        msg = WINDS[winner] + ("自摸" if payer == winner else "食糊") + str(n) + "番"
        net = -(n + 1) * (1 if payer == winner else 3 if payer == 0 else 0)
        return art(
            f"out{winner}_{payer}_{n}",
            label(msg, 2500, -782, 536, IVORY)
            + label(f"{net:+}", 7000, -782, 535, GOLD),
        )

    @cache
    def receipt(winner, payer, n):
        name = f"bill{winner}_{payer}_{n}"
        base = -10968
        paper = [square(BASE, base + 165, -1300, 11190, 1020, 100)]
        for i, w in enumerate(WINDS):
            delta = (n + 1) * (
                3 if winner == i else -1 if payer == winner else -3 if payer == i else 0
            )
            paper += label(
                w + (f"{delta:+}" if delta else "0"),
                base + 1610 + i * 2760,
                -780,
                509,
                GOLD if delta > 0 else LIGHT,
            )
        return art(name, paper)

    charges = []
    rows = {}

    def row(k, q, tiles):
        key = (k, q, tiles)
        if key not in rows:
            name = put("row" + str(len(rows)))
            prefix = {"r": "river", "h": "hand", "w": "wall"}[k]
            body = join(f"base{k}{q}_{i} {prefix}{q}_{t}" for i, t in enumerate(tiles))
            rows[key] = (name, body or "NULL")
        return rows[key][0]

    @cache
    def open_set(q, key):
        # One sideways tile identifies the claim. Keep the entire set
        # visible even when its owner's loose tiles are face down.
        name = f"open{q}_{key}"
        sx, sy = rot(q, 0.89, 0)
        dx, dy = rot(q, -993, -320)
        matrix = sx, sy, -sy, sx, dx, dy
        art(
            name,
            [
                LayerRecord(a.part(layer.name, matrix), layer.colorID)
                for layer in a.layers["meld" + key]
            ],
        )
        inks.append(name)
        return f"baseh{q}_11 {name}"

    render = []
    # Show the winning discard once, in East's completed hand.
    claims = []
    matches = []
    for s, b in boards.items():
        if 1 <= s.phase <= 3:
            taken = put("taken" + b)
            matches.append(b)
            claims.append(taken)
    group("offers", matches)
    group("taken", claims)
    stage(
        "TakeFromRiver",
        ["sub @offers' @claims by @taken;"],
        "UseMarkFilteringSet @claims",
    )
    terminal = []
    wind_scores, capped_scores = [], []
    for s, b in boards.items():
        p = s.phase
        n = 84 - s.front - s.back
        rack = [row("h", i + 1, h) for i, h in enumerate(s.hands)]
        shown = [open_set(q, key) for q, sets in enumerate(s.melds, 1) for key in sets]
        rack.extend(shown)
        rivers = [row("r", i + 1, r) for i, r in enumerate(s.rivers)]
        walls = [row("w", q, (0,) * min(21, max(0, n - q * 21))) for q in range(4)]
        t = s.rivers[p - 1][-1] if p in (1, 2, 3) else -1
        variants = {b: ""}
        if p >= 5:
            terminal.append(b)
        if s.win:
            payer, t = s.win
            win = p - 4
            nscore, winds = score(
                s.hands[win - 1], win == payer, t, win, s.melds[win - 1], s.replacement
            )
            # Keep only reachable price variants. Change the board once so
            # both the banner and the optional receipt read the same score.
            scores = {nscore: b}
            if winds and nscore < max(CAPS):
                scores[nscore + 1] = put(f"{b}bonus")
                for i in winds:
                    wind_scores.append(
                        f"sub round{i} [closedView seen] {b}' by {scores[nscore + 1]};"
                    )
            for cap in CAPS:
                higher = [g for n, g in scores.items() if n > cap]
                if higher:
                    scores[cap] = put(f"{b}cap{cap}")
                    capped_scores.append(
                        f"sub cap{cap} [closedView seen] [{join(higher)}]' by {scores[cap]};"
                    )
            for nscore, board in scores.items():
                if board != b:
                    terminal.append(board)
                variants[board] = result(win, payer, nscore)
                charges.append(f"sub {board} dobill' by {receipt(win, payer, nscore)};")
        elif p == 8:
            charges.append(f"sub {b} dobill' by {receipt(0, 0, -1)};")
        card = status(p, t, bool(s.win and s.win[0] == p - 4))
        if p in (1, 2, 3):
            reduced = rivers.copy()
            reduced[p - 1] = row("r", p, s.rivers[p - 1][:-1])
            render.append(
                f"sub taken{b} by "
                + join(rack + reduced + walls + ["remain" + str(n), card])
                + ";"
            )
        body = join(rack + rivers + walls + ["remain" + str(n), card])
        for board, banner in variants.items():
            render.append(f"sub {board} by {body} {banner};")
    if wind_scores:
        stage("RoundPrice", wind_scores, "UseMarkFilteringSet @round")
    if capped_scores:
        stage("CapPrice", capped_scores, "UseMarkFilteringSet @cap")
    stage("Bill", charges, "IgnoreMarks")
    stage("RevealEnd", ["sub closedView' [" + join(terminal) + "] by seen;"])
    stage("Layout", render)
    # Hide from farthest to nearest while earlier seats still carry their row tags.
    hide = []
    for q in (1, 2, 3):
        racks = [(v[0], len(h)) for (k, s, h), v in rows.items() if k == "h" and s == q]
        group(f"rack{q}", [g for g, _ in racks])
        before = join(f"@rack{r}" for r in range(1, q))
        replacements = join(row("h", q, (34,) * size) for _, size in racks)
        hide.append(f"sub closedView {before} @rack{q}' by [{replacements}];")
    for i, r in enumerate(reversed(hide)):
        stage("Hide" + str(i), [r])
    stage("DrawRows", [f"sub {name} by {body};" for name, body in rows.values()])
    stage("Cloth", ["sub [closedView seen] by frame;"])
    stage("PlaceEast", [f"sub eastInk{i} by place river0_{i};" for i in range(34)])
    put("place", True)
    indexes = [put("counter" + str(i), True) for i in range(MAX_DISCARDS)]
    stage(
        "CountEast",
        [f"sub counter{i} place' by counter{i + 1};" for i in range(MAX_DISCARDS - 1)]
        + ["sub place' by counter0;"],
        "UseMarkFilteringSet [place " + join(indexes) + "]",
    )
    stage("AnchorEast", [f"sub counter{i} by baser0_{i};" for i in range(MAX_DISCARDS)])
    # Anchor the score row to the end of the fourteen tile advances.
    # Its glyphs do not widen the line or move the edit cursor.
    badges = list(PATTERNS) + list(SEALS) + list(TOTALS)
    for name in badges:
        inks.append(art("printed" + name, a.layers[name]))
    group("inks", inks)
    for i in range(12):
        pos("sealSpot" + str(i), -10416 + 744 * i, -1180)
    put("stamper", True)
    numbers = [put("stamp" + str(i), True) for i in range(12)]
    group("stamps", numbers)
    group("money", [put("plus" + str(i)) for i in range(14)])
    for i in range(14):
        art("plus" + str(i), label(f"+{3 * (i + 1)}", -3440, -780, 536, GOLD))
    group("loose", series("face", 34))

    # Invalid input stays in the document for correction. Suppress its
    # unconsumed suffix so a typo cannot make TextEdit wrap the board.
    errors = [
        "sub offset' " + ("@pieces " * i) + "@input by invalid;" for i in range(15)
    ]
    post = [
        "@pieces = [@loose @exposed];",
        "feature rlig {",
        "lookup CheckFinish { sub win @totals checkWin' by NULL; sub checkWin' by uni932F; } CheckFinish;",
        "lookup AcceptFinish { sub nothing by NULL; } AcceptFinish;",
        "lookup EarlyBill { ignore sub @totals @payers'; sub @payers' by uni932F; } EarlyBill;",
        "lookup BadMove { " + " ".join(errors) + " } BadMove;",
        "lookup TrimBad { sub @pieces @input' by broken; sub broken [@pieces @input bonus @ordinary]' by broken; } TrimBad;",
        "lookup TrimTail { sub broken by NULL; } TrimTail;",
        "lookup Width { ignore sub "
        + "@pieces " * 13
        + " @loose'; ignore sub @loose' @pieces; sub "
        + "@pieces " * 12
        + " @loose' by @padded; } Width;",
        "lookup Pad { "
        + " ".join(f"sub padded{i} by face{i} pad;" for i in range(34))
        + " } Pad;",
        "lookup PayEast { "
        + " ".join(
            f"sub faan{i} pay{p} by {put('paid' + str(i) + '_' + str(p))};"
            for i in range(14)
            for p in range(4)
        )
        + " } PayEast;",
        "lookup ClearPayment { sub @payers by NULL; } ClearPayment;",
        "lookup Earnings { "
        + " ".join(f"sub faan{i} by faan{i} plus{i};" for i in range(14))
        + " ".join(
            f"sub paid{i}_{p} by faan{i} {receipt(0, p, i)};"
            for i in range(14)
            for p in range(4)
        )
        + " } Earnings;",
        "lookup Victory { sub win by finishwin win; sub claimed by finishclaimed claimed; } Victory;",
        "lookup SealMarks { "
        + " ".join(f"sub {b} by stamper printed{b};" for b in badges)
        + " } SealMarks;",
        "lookup CountMarks { lookupflag UseMarkFilteringSet [@stamps stamper]; "
        + " ".join(f"sub stamp{i} stamper' by stamp{i + 1};" for i in range(11))
        + " sub stamper' by stamp0; } CountMarks;",
        "lookup PositionMarks { lookupflag 0; sub @stamps by ["
        + join(series("sealSpot", 12))
        + "]; } PositionMarks;",
        "} rlig;",
        "markClass @inks <anchor 0 0> @piece;",
        "feature mark {",
        *anchors,
        "} mark;",
    ]
    put("broken")
    group("padded", [put("padded" + str(i)) for i in range(34)])
    return "\n".join(post)
