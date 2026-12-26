"""Compile the two game engines and the hand checker into one OpenType program."""

from functools import cache
from string import ascii_letters, ascii_lowercase

import uharfbuzz as hb
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

from . import BASEFONT, ROOT, rules
from .calls import GROUPS, forbidden_discards
from .game import Game
from .hand import (
    CAP,
    FIXED,
    MAX_DISCARDS,
    PATTERNS,
    SEALS,
    TOTALS,
    WARNINGS,
    compile_hand,
)
from .layout import layout
from .offers import call_routes, decisions
from .runtime import opening, runtime
from .table import Artwork, join, series
from .tiles import LANGUAGES, TILES, game_words, stylistic_sets, tile_input

SEEDS = ["852", "134634", "224", "036", "591633", "002", "006819", "699124", "114"]


@cache
def scoring_font():
    return hb.Font(hb.Face(BASEFONT.read_bytes()))


@cache
def score(hand, drawn, t, seat, melds=(), replacement=False):
    # Feed the same scoring font a legal declaration of the exposed set.
    # A neutral spare is discarded before the final winning tile.
    text = "".join(TILES[i] for i in hand)
    for key in melds:
        ts = GROUPS[key]
        spare = next(
            TILES[i]
            for i in range(34)
            if i not in hand + ts + (t,) + forbidden_discards(key)
        )
        text += "".join(TILES[i] for i in ts[1:])
        if key.startswith("k"):
            text += "槓" + TILES[ts[0]]
            if not replacement:
                text += "摸" + spare + "打" + spare
        else:
            call = (
                "碰" + TILES[ts[0]]
                if key.startswith("p")
                else "上" + "".join(TILES[i] for i in ts)
            )
            text += spare + call + "打" + spare
    text += ("摸" if drawn else "食") + TILES[t]
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    checker = scoring_font()
    hb.shape(checker, buf)
    result = [checker.glyph_to_string(x.codepoint) for x in buf.glyph_infos]
    total = next(int(n[4:]) for n in result if n.startswith("faan"))
    # Opponents use the standalone shaper, which has no seat context.
    if any(key in result for group in FIXED.values() for key in group):
        return total, ()
    winds = tuple(
        wind - 27
        for wind in range(27, 31)
        if hand.count(wind) + (t == wind) >= 3
        or any(GROUPS[key][0] == wind for key in melds)
    )
    return min(CAP, total + (seat in winds)), winds


def prepare():
    f = TTFont(BASEFONT, recalcTimestamp=False)
    for key in ("GSUB", "GDEF", "GPOS"):
        if key in f:
            del f[key]
    src = TTFont(ROOT / ".cache/YujiBoku.ttf")
    a = Artwork(f)
    for c in "枱番過睇返去埋單流勝負出請下無完等分輪到零剩還家看輸贏和入十起封頂圈位":
        if ord(c) not in f.getBestCmap():
            name = f"uni{ord(c):04X}"
            pen = TTGlyphPen(None)
            if c == "枱":
                # Yuji Boku lacks 枱. Keep the opening legible as it is typed.
                for part, scale, x in (("木", 0.46, 0), ("台", 0.68, 345)):
                    source = src.getGlyphSet()[src.getBestCmap()[ord(part)]]
                    source.draw(TransformPen(pen, (scale, 0, 0, 1, x, 0)))
            else:
                src.getGlyphSet()[src.getBestCmap()[ord(c)]].draw(pen)
            a.put(name, pen, 1000)
            for t in f["cmap"].tables:
                if t.isUnicode():
                    t.cmap[ord(c)] = name
    return a


def program(a, seeds):
    commands, steps, marks = [], [], []
    cmap = a.f.getBestCmap()

    def letters(s):
        return join(cmap[ord(c)] for c in s)

    def put(g, mark=False):
        if g not in a.f["hmtx"].metrics:
            a.put(g)
            if mark:
                marks.append(g)
        return g

    def group(name, items):
        commands.append(f"@{name} = [{join(items)}];")

    def stage(name, lines, flag="0"):
        # Keep multiple substitution offsets within the OpenType 16-bit limit.
        if name in ("Layout", "Slots", "DrawRows") and len(lines) > 640:
            for i in range(0, len(lines), 640):
                stage(name + str(i), lines[i : i + 640], flag)
            return
        steps.append(
            f"lookup {name} {{ lookupflag {flag}; " + "\n".join(lines) + f" }} {name};"
        )

    def rule(src, dst):
        return f"sub {src} by {dst};"

    games = {seed: Game(seed).build() for seed in seeds}
    print("Deals", {k: len(g.nodes) for k, g in games.items()}, flush=True)
    histories = {}

    def past(event, text):
        if event not in histories:
            histories[event] = (put("past" + str(len(histories)), True), text)
        return histories[event][0]

    def event_name(e):
        if e == "taken":
            return past(e, "NULL")
        if not e:
            return past("none", "NULL")
        if e.startswith("draw"):
            return past(e, "uni6478 tile" + e[4:])
        if e.startswith("k"):
            k, t = e.split("_")
            return past(e, "uni69D3 tile" + k[1:] + " uni6478 tile" + t)
        return past(
            e,
            ("uni4E0A " if e.startswith("ch") else "uni78B0 ")
            + join(
                "tile" + str(i)
                for i in (GROUPS[e] if e.startswith("ch") else GROUPS[e][:1])
            ),
        )

    states = {}
    boards = {}

    def state(s, h):
        if (s, h) not in states:
            states[s, h] = put("q" + str(len(states)))
            if s not in boards:
                boards[s] = put("board" + str(len(boards)))
        return states[s, h]

    starts = {}
    for seed, g in games.items():
        h = past(seed, join("tile" + str(i) for i in g.east))
        q = state(g.start, h)
        han = "".join("零一二三四五六七八九"[int(c)] for c in seed)
        for name in ("開枱", "開局"):
            for code in (seed, han):
                starts.setdefault(len(seed), []).append(rule(letters(name + code), q))
        for edges in g.nodes.values():
            for s, event in edges.values():
                state(s, event_name(event))
    print("States", len(states), flush=True)
    group("states", states.values())
    group("boards", boards.values())
    # Only the text following a deal is command input. Tag it in one
    # left-to-right pass so the default tile parser never sees game keys.
    group("numerals", [letters("0123456789零一二三四五六七八九")])
    guard = []
    for n in sorted(starts, reverse=True):
        commands.append(f"lookup Deal{n} {{ " + " ".join(starts[n]) + f" }} Deal{n};")
        tail = f"[{letters('枱局')}] " + "@numerals " * n
        guard.extend(
            [
                f"ignore sub {letters('開')}' {tail}@numerals;",
                f"sub {letters('開')}' lookup Deal{n} {tail};",
            ]
        )
    # A pre-shuffled paragraph stores #dddddd# in the RTF. Only the
    # display changes. On opening, feed the six digits straight into
    # the existing live shuffle, consuming the trailing # and 開枱.
    group("ticketDigit", [letters("0123456789")])
    edge = letters("#")
    digits = "@ticketDigit " * 6
    start, table = letters("開枱").split()
    for g in ("ticket", "covered", "sealed", "opened"):
        put(g)
    # Translate a leading play + seed or a ticket's play into the same
    # opening as 開枱. Leave ordinary words (including "display") alone.
    put("playStart")
    group("wordChar", [letters(ascii_letters + "0123456789")])
    raw = sorted(set(cmap.values()) - {"space"})
    group("rawKeys", [*raw, "space"])
    rules.prefixes(letters, put, group, stage, commands)
    # These deals have precomputed opponent wins. A minimum requires
    # checking every win at runtime, using the same wall permutation.
    guard.insert(0, f"ignore sub @min {letters('開')}' [{letters('枱局')}];")
    guards = []
    openers = ("play", "Play", "PLAY")
    for word in openers:
        initial, rest = letters(word).split(" ", 1)
        guards.append(f"ignore sub @wordChar {initial}' {rest};")
        guards.append(
            f"sub {edge} {digits}{edge} {initial}' lookup EnglishDeal {rest};"
        )
        for gap in ("", "space "):
            tail = f"{rest} {gap}"
            for n in (6, 3):
                follow = tail + "@numerals " * n
                guards.extend(
                    [
                        f"ignore sub {initial}' {follow}@numerals;",
                        f"sub {initial}' lookup EnglishDeal {follow};",
                    ]
                )
    commands.append(
        "lookup EnglishDeal { "
        + join(
            rule(letters(word) + gap, "playStart")
            for word in openers
            for gap in (" space", "")
        )
        + " } EnglishDeal;"
    )
    stage("PlayGuard", guards, "IgnoreMarks")
    stage("PlayStart", [rule("playStart", letters("開枱"))])
    stage(
        "Ticket",
        [
            f"sub {edge}' {digits}{edge} {start} {table} by live;",
            f"sub {edge}' {digits}{edge} by ticket;",
        ],
        "IgnoreMarks",
    )
    # Do not form a ligature across a setting. It would attach the
    # mark to that ligature and prevent later cross-command tile moves.
    stage("TicketEdge", [f"sub live {digits}{edge}' by NULL;"])
    stage(
        "OpenTicket",
        [f"sub live {digits}{start}' {table}' by opened;"],
        "IgnoreMarks",
    )
    stage("RemoveTicket", ["sub opened by NULL;"])
    stage("Conceal", ["sub [ticket covered] @ticketDigit' by covered;"])
    # Keep the advance on the final character. A single eight-character
    # ligature would place clicks on the green area inside the seed.
    stage("TileBack", [f"sub covered {edge}' by sealed;"])
    stage("Start", guard, "UseMarkFilteringSet @min")
    opening(letters, put, group, stage, commands)
    keys = {g: put("key" + g) for g in [*raw, "space"]}
    # Only game keys are case-insensitive. Static S and s stay distinct.
    for c in ascii_lowercase:
        keys[letters(c.upper())] = keys[letters(c)]
    group("gameKeys", keys.values())
    stage(
        "Activate",
        ["sub [@states @digit2 @digit5 @gameKeys] @rawKeys' by @gameKeys;"],
        "IgnoreMarks",
    )

    stage("GameSpace", ["sub keyspace by NULL;"])

    def command(w):
        return join(keys[cmap[ord(c)]] for c in w)

    words = game_words()
    singles = {command(w): put("do" + v) for w, v in words.items() if len(w) == 1}
    stage(
        "Read",
        [rule(command(w), put("do" + v)) for w, v in words.items() if len(w) > 1],
    )
    stage("Keys", [rule(g, dst) for g, dst in singles.items()])
    # Keep incomplete prefixes visible in the footer as an IME commits
    # characters, without interpreting a partly typed discard as a move.
    prefixes = {"打" + n for n in "一二三四五六七八九123456789"} | set("打食返睇埋")
    prefixes.update({"x", *("x" + d for d in "123456789")})
    stage(
        "Typing",
        [
            rule(command(word), put("typing" + str(i)))
            for i, word in enumerate(sorted(prefixes))
            if len(word) > 1
        ],
    )
    stage(
        "Partial",
        [
            rule(command(word), put("typing" + str(i)))
            for i, word in enumerate(sorted(prefixes))
            if len(word) == 1
        ],
    )

    tokens = sorted({"do" + v for v in words.values()})
    group("tokens", tokens)
    group("actions", [g for g in tokens if g != "doundo"])
    # Reveal and sort are viewing preferences, transparent to subsequent plays.
    hints = [f"live{q}{k}" for q in (1, 2, 3) for k in ("mayWin", "mayPung", "mayKong")]
    group("liveHints", hints)
    marks.extend(hints)
    marks.extend(["dosort", "doshow", "finishclaimed", "finishwin"])
    for i in range(8):
        stage(
            f"Undo{i}",
            [
                "sub @actions' doundo by " + put("gone") + ";",
                "sub gone doundo' by " + put("erased") + ";",
            ],
        )
        stage(f"Erase{i}", ["sub [gone erased] by NULL;"])
    # Freeze the record at an explicit declaration or settlement before
    # either engine spends more wall tiles. Undo still sees the raw keys.
    group("declarations", ["dofinish", "dofinish1", "dofinish2", "dofinish3"])
    stage(
        "EndHand",
        [
            "ignore sub @declarations dobill';",
            "sub [@declarations dobill] @actions' by NULL;",
        ],
        "IgnoreMarks",
    )
    check_live, paint_live, pass_checks = runtime(put, group, stage, commands)
    # Preserve the command as a hand instruction and a separate river tile.
    echoes = [put("echo" + str(i), True) for i in range(34)]
    group("echoes", echoes)
    group("plays", series("doplay", 34))
    stage(
        "Echo",
        [
            rule(
                f"doplay{i}",
                f"{echoes[i]} "
                + past("cut" + str(i), "uni6253 tile" + str(i))
                + f" doplay{i}",
            )
            for i in range(34)
        ],
    )
    # A single left-to-right traversal. A move reads only the preceding
    # position. Already accepted hand events are marks skipped by this pass.
    routes = {}

    def route(q, move, target):
        routes.setdefault((move, target), []).append(q)

    edges = {s: e for g in games.values() for s, e in g.nodes.items()}
    for (s, h), q in states.items():
        choices = call_routes(s, edges)
        for key, (after, e) in choices.items():
            if key == "drop":
                continue
            v = key.replace("drop", "play")
            dest = states[after, event_name(e)]
            route(q, "do" + v, dest)
            if key == "draw" and s.phase in (1, 2, 3) and "pass" not in choices:
                route(q, "dopass", dest)
            if key[0] in "pk" and key != "pass":
                route(q, "dopong" if key[0] == "p" else "dokong", dest)
            if key.startswith("ch") and sum(k.startswith("ch") for k in choices) == 1:
                route(q, "dochow", dest)
        if "drop" in choices:
            after, e = choices["drop"]
            route(q, "@plays", states[after, event_name(e)])
    # Keep single-glyph contexts in a compact subtable. Mixing in
    # the @plays class forces a separate subtable for every transition.
    # A specific discard still takes precedence over the catch-all.
    stage(
        "Route",
        [
            f"sub {origin} {move}' by {target};"
            for (move, target), origins in sorted(routes.items())
            if move != "@plays"
            for origin in origins
        ]
        + ["subtable;"]
        + [
            f"sub [{join(origins)}] @plays' by {target};"
            for (move, target), origins in routes.items()
            if move == "@plays"
        ],
        "IgnoreMarks",
    )
    # The current position feeds the board. Prior positions emit only the
    # associated event for the existing hand validator and faan calculator.
    for c in ["start", "seen", "closedView"]:
        put(c)
    snaps = {s: put("snap" + str(i)) for i, s in enumerate(boards)}
    front = []
    for (s, h), q in states.items():
        if not s.phase:
            front.append(rule(q, "start " + q))
    stage("Prefix", front)
    stage(
        "History",
        ["sub @states' @states by [" + join(h for s, h in states) + "];"],
        "IgnoreMarks",
    )
    stage(
        "Last",
        [
            rule(q, h + " " + snaps[s] + (" probe" if s.phase in (1, 2, 3) else ""))
            for (s, h), q in states.items()
        ],
    )
    stage(
        "Carry",
        [rule("start " + snaps[s], b) for s, b in boards.items()],
        "IgnoreMarks",
    )
    stage("Frame", [rule(b, "closedView " + b) for b in boards.values()])
    stage(
        "OrderBoard",
        [
            f"sub closedView' @boards {suffix} dosort by sortView closedView;"
            for suffix in ("", "@actions", "dofinish dobill")
        ],
        "UseMarkFilteringSet [dosort]",
    )
    stage(
        "Show",
        [
            f"sub closedView' @boards {suffix} doshow by seen;"
            for suffix in ("", "dofinish", "dobill", "dofinish dobill")
        ],
        "UseMarkFilteringSet [doshow]",
    )
    stage("CleanShow", ["sub [doshow dosort] by NULL;"])
    # Stolen and winning discards are still removed from East's hand,
    # but belong to the opponent even on later turns.
    if "taken" in histories:
        group("eastCuts", [h for k, (h, _) in histories.items() if k.startswith("cut")])
        stage("Consumed", [f"sub @echoes' @eastCuts {histories['taken'][0]} by NULL;"])

    # Move East's discards to the table, preserving the order of the rack.
    slots = [put("riverSlot" + str(i), True) for i in range(MAX_DISCARDS)]
    group("slots", slots)
    for i in range(34):
        put("eastInk" + str(i), True)
    stage("Slots", [rule(b, b + " " + join(slots)) for b in boards.values()])
    for i, slot in enumerate(slots):
        stage(
            "River" + str(i),
            [rule(slot + " " + e, "eastInk" + str(t)) for t, e in enumerate(echoes)],
            "UseMarkFilteringSet [" + slot + " @echoes]",
        )
    stage("NoSlots", ["sub @slots by NULL;"])

    # First replay the rack. Keep its leading spacer a mark until the
    # opponent checks finish so it won't break filtered lookups.
    put("rackStart", True)
    stage(
        "Replay",
        [
            rule(h, ("rackStart " if name in seeds else "") + text)
            for name, (h, text) in histories.items()
        ],
    )
    before = steps
    steps = []
    rules.carry(stage, "rackStart", "[closedView seen] @boards ")
    check_live()
    decisions(boards, edges, put, group, stage, commands)
    paint_live()
    # Suffix commands apply to the last position.
    put("checkWin")
    stage(
        "Finish",
        [
            f"sub {b} dofinish' by "
            + past(
                "claim" + str(s.rivers[s.phase - 1][-1]),
                "uni98DF tile" + str(s.rivers[s.phase - 1][-1]),
            )
            + ";"
            for s, b in boards.items()
            if s.phase in (1, 2, 3)
        ]
        + ["sub [uni6478 bonus] dofinish' by checkWin;"],
        "IgnoreMarks",
    )
    # Billing is a suffix, so a settled hand can be recovered with Undo.
    group("payers", [put("pay" + str(i)) for i in range(4)])
    group("claims", [h for k, (h, text) in histories.items() if k.startswith("claim")])
    payers = []
    for i in range(4):
        group(
            "fromSeat" + str(i), [b for s, b in boards.items() if s.phase == (i or 4)]
        )
        payers.append(f"sub @fromSeat{i} dobill' by pay{i};")
    stage(
        "Payer",
        payers + ["sub [checkWin uni6478 bonus] dobill' by pay0;"],
        "IgnoreMarks",
    )

    post = layout(a, boards, put, group, stage, score, sorted(prefixes))
    stage("Clean", ["sub [@tokens @gameKeys] by uni932F;"])
    stage(
        "Claim",
        [rule(h, text) for k, (h, text) in histories.items() if k.startswith("claim")],
    )
    stage("Spacer", ["sub rackStart by offset;"])
    # Reuse the same tile, move and scoring features for both modes.
    # The table footer needs its own widths and positioning. Protect
    # ordinary output from those lookups unless the rack starts at offset.
    output = [
        *series("face", 34),
        *series("excess", 34),
        *WARNINGS,
        *("meld" + k for k in GROUPS),
        *PATTERNS,
        *SEALS,
        *TOTALS,
        "nothing",
        *raw,
    ]
    group("output", output)
    group("ordinary", [put("ordinary" + g) for g in output])
    shield = """feature rlig {
        lookup StripRules { sub @settings by NULL; } StripRules;
        lookup Protect { ignore sub [offset invalid @output] @output';
            sub @output' by @ordinary; } Protect;
    } rlig;"""
    restore = "feature rlig { sub @ordinary by @output; } rlig;"
    tiles = tile_input(cmap, put)
    hand = compile_hand(
        put,
        configured=True,
        before_move=pass_checks,
        after_moves=steps,
        extra_marks=" @inks " + join(marks),
    )
    return "\n".join(
        [
            LANGUAGES,
            *commands,
            "feature rlig {",
            *before,
            "} rlig;",
            tiles,
            hand,
            shield,
            post,
            restore,
            stylistic_sets(),
            # Some browsers paint the large frame over the smaller colour
            # glyphs. Let the specimen paint the same art in two text runs.
            "feature ss07 { sub frame by NULL; } ss07;",
            "feature ss08 { sub uni67B1 by frame; } ss08;",
        ]
    )


def build():
    a = prepare()
    features = program(a, SEEDS)
    f = a.f
    addOpenTypeFeaturesFromString(f, features)
    # WebKit keeps narrow no-break spaces in the same shaping run as commands.
    for table in f["cmap"].tables:
        if table.isUnicode():
            table.cmap[0x202F] = "space"
    return f
