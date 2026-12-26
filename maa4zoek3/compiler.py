"""Compile live play and the hand checker into one OpenType program."""

from io import StringIO
from string import ascii_letters, ascii_lowercase

from fontTools.feaLib.builder import Builder
from fontTools.otlLib.builder import (
    ChainContextSubstBuilder,
    MultipleSubstBuilder,
    SingleSubstBuilder,
)
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

from . import BASEFONT, ROOT, rules
from .calls import GROUPS
from .hand import (
    PATTERNS,
    SEALS,
    TOTALS,
    WARNINGS,
    compile_hand,
)
from .layout import layout
from .offers import decisions
from .runtime import replay
from .runtime.board import place_table, resume
from .runtime.claims import pass_rules
from .runtime.commands import opening
from .runtime.emitter import Emitter
from .runtime.wins import checks
from .table import Artwork, join, series
from .tiles import (
    DIGITS,
    LANGUAGES,
    PLAY,
    SEED_LENGTHS,
    game_words,
    stylistic_sets,
    tile_input,
)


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


def program(a):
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
        steps.append(
            f"lookup {name} {{ lookupflag {flag}; " + "\n".join(lines) + f" }} {name};"
        )

    def rule(src, dst):
        return f"sub {src} by {dst};"

    # Only the text following a deal is command input. Tag it in one
    # left-to-right pass so the default tile parser never sees game keys.
    group("numerals", [letters("".join(DIGITS))])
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
    guards = []
    for word in PLAY:
        initial, rest = letters(word).split(" ", 1)
        guards.append(f"ignore sub @wordChar {initial}' {rest};")
        guards.append(
            f"sub {edge} {digits}{edge} {initial}' lookup EnglishDeal {rest};"
        )
        for gap in ("", "space "):
            tail = f"{rest} {gap}"
            for n in SEED_LENGTHS:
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
            for word in PLAY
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
    opening(letters, put, group, stage, commands)
    keys = {g: put("key" + g) for g in [*raw, "space"]}
    # Only game keys are case-insensitive. Static S and s stay distinct.
    for c in ascii_lowercase:
        keys[letters(c.upper())] = keys[letters(c)]
    group("gameKeys", keys.values())
    stage(
        "Activate",
        ["sub [@digit2 @digit5 @gameKeys] @rawKeys' by @gameKeys;"],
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
    # the engine spends more wall tiles. Undo still sees the raw keys.
    group("declarations", ["dofinish", "dofinish1", "dofinish2", "dofinish3"])
    stage(
        "EndHand",
        [
            "ignore sub @declarations dobill';",
            "sub [@declarations dobill] @actions' by NULL;",
        ],
        "IgnoreMarks",
    )
    live = Emitter(put, group, stage, commands)
    plans = replay(live)
    pass_checks = pass_rules(live)
    stage("CleanShow", ["sub [doshow dosort] by NULL;"])
    put("rackStart", True)
    put("checkWin")
    group("payers", [put("pay" + str(i)) for i in range(4)])
    before = steps
    steps = []
    checks(live)
    decisions(put, group, stage, commands)
    settle = resume(live, plans)
    place_table(live, plans)
    post = layout(a, put, group, sorted(prefixes), plans)
    stage("Clean", ["sub [@tokens @gameKeys] by uni932F;"])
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
        after_score=settle,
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


class GameBuilder(Builder):
    """Share the inline substitutions of contextual rules across passes.

    GSUB offsets to lookups are 16-bit even with extension subtables.
    The enclosing context already filters the exact input glyph(s), so
    identical or disjoint actions can share one unfiltered mapping.
    Explicit named lookups and the order of passes stay untouched.
    """

    def __init__(self, font, features):
        super().__init__(font, StringIO(features))
        self.actions = {SingleSubstBuilder: [], MultipleSubstBuilder: []}

    def action(self, location, prefix, suffix, mapping, kind):
        chain = self.get_lookup_(location, ChainContextSubstBuilder)
        for action in self.actions[kind]:
            if all(action.mapping.get(g, v) == v for g, v in mapping.items()):
                break
        else:
            action = self.get_chained_lookup_(location, kind)
            action.lookupflag = 0
            action.markFilterSet = None
            self.actions[kind].append(action)
        action.mapping.update(mapping)
        self._add_contextual_rule(chain, prefix, [set(mapping)], suffix, [action])

    def add_single_subst_chained_(self, location, prefix, suffix, mapping):
        self.action(location, prefix, suffix, mapping, SingleSubstBuilder)

    def add_multi_subst_chained_(self, location, prefix, glyph, suffix, replacements):
        self.action(
            location, prefix, suffix, {glyph: replacements}, MultipleSubstBuilder
        )


def build():
    a = prepare()
    features = program(a)
    f = a.f
    GameBuilder(f, features).build()
    # WebKit keeps narrow no-break spaces in the same shaping run as commands.
    for table in f["cmap"].tables:
        if table.isUnicode():
            table.cmap[0x202F] = "space"
    return f
