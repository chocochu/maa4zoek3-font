"""Compile 開枱 + seed + circled discards into a four-seat variable font."""

from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables.C_O_L_R_ import LayerRecord
from fontTools.varLib.featureVars import addFeatureVariations

from . import BASEFONT, FAMILY, REVISION, ROOT
from .rules import WINDS
from .tiles import BASE, GOLD, GREEN, IVORY, JADE, LIGHT, RED, SHADE, box
from .wall import permutations

WIDTH = 10800
N = 84
CIRCLES = "①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭"


def rot(q, x, y):
    return [(x, y), (-y, x), (-x, -y), (y, -x)][q]


def orient(q, scale):
    a, b = rot(q, scale, 0)
    return (a, b, -b, a, round(-372 * a + 360 * b), round(-372 * b - 360 * a))


class Artwork:
    """All tiles have zero advance. GPOS anchors place them on the board."""

    def __init__(self, f):
        self.f = f
        self.g = f["glyf"]
        self.layers = f["COLR"].ColorLayers
        self.parts = {}
        self.empty = TTGlyphPen(None).glyph()

    def put(self, name, pen=None, width=0):
        glyph = pen.glyph() if pen else self.empty
        self.g[name] = glyph
        if pen:
            glyph.recalcBounds(self.g)
        self.f["hmtx"].metrics[name] = (width, getattr(glyph, "xMin", 0))
        return name

    def shape(self, color, x, y, w, h, r):
        key = color, x, y, w, h, r
        if key not in self.parts:
            pen = TTGlyphPen(None)
            box(pen, x, y, w, h, r)
            self.parts[key] = self.put("ink" + str(len(self.parts)), pen)
        return LayerRecord(self.parts[key], color)

    def part(self, base, transform):
        key = base, transform
        if key not in self.parts:
            p = TTGlyphPen(self.g)
            p.addComponent(base, transform)
            self.parts[key] = self.put("ink" + str(len(self.parts)), p)
        return self.parts[key]

    def stack(self, name, layers, mono):
        p = TTGlyphPen(self.g)
        for g in mono:
            p.addComponent(g, (1, 0, 0, 1, 0, 0))
        self.put(name, p)
        self.layers[name] = layers

    def letter(self, c, x, y, w, h, color):
        base = self.f.getBestCmap()[ord(c)]
        g = self.g[base]
        a = w / (g.xMax - g.xMin)
        d = h / (g.yMax - g.yMin)
        return LayerRecord(
            self.part(base, (a, 0, 0, d, round(x - a * g.xMin), round(y - d * g.yMin))),
            color,
        )

    def tiles(self):
        # Inset jade backs, with a warm ivory edge like the engraved faces.
        back = [
            self.shape(*spec)
            for spec in [
                (BASE, 24, -150, 696, 1020, 72),
                (SHADE, 24, -113, 696, 982, 72),
                (IVORY, 24, -66, 696, 936, 72),
                (GREEN, 36, -35, 672, 896, 62),
                (JADE, 62, 0, 620, 832, 45),
                (BASE, 102, 51, 540, 730, 36),
                (JADE, 120, 70, 504, 692, 28),
            ]
        ]
        self.stack("back", back, [back[0].name])
        for q in range(4):
            for kind, scale in [("hand", 0.858), ("river", 0.615), ("wall", 0.43)]:
                transform = orient(q, scale)
                for i in range(35 if kind == "hand" else 34):
                    base = "face" + str(i) if i < 34 and kind != "wall" else "back"
                    name = f"{kind}{q}_{i}"
                    layers = [
                        LayerRecord(self.part(p.name, transform), p.colorID)
                        for p in self.layers[base]
                    ]
                    self.stack(name, layers, [self.part(base, transform)])
                    yield name

    def center(self):
        sq = self.shape
        for seat in range(4):
            for active in range(5):
                parts = [
                    sq(BASE, 4200, -1200, 2400, 2400, 240),
                    sq(GOLD, 4230, -1170, 2340, 2340, 215),
                    sq(BASE, 4254, -1146, 2292, 2292, 200),
                    sq(JADE, 4770, -429, 1260, 858, 130),
                ]
                for i, c in enumerate(WINDS):
                    x, y = rot((i - seat) % 4, 0, -838)
                    x += WIDTH // 2
                    if i == active:
                        parts.append(sq(RED, x - 275, y - 275, 550, 550, 83))
                    parts.append(
                        self.letter(
                            c,
                            x - 181,
                            y - 181,
                            362,
                            362,
                            LIGHT if active == i else GOLD,
                        )
                    )
                self.stack(
                    f"compass{seat}_{active}",
                    parts,
                    [
                        p.name
                        for p in parts
                        if p.colorID in [LIGHT, GOLD] and p != parts[1]
                    ],
                )
        for t in range(N + 1):
            parts = [
                self.letter(
                    c, 4940 + i * 510, -288, 315 if c == "1" else 416, 576, IVORY
                )
                for i, c in enumerate(f"{N - t:02}")
            ]
            self.stack(f"left{t}", parts, [p.name for p in parts])


def join(names):
    return " ".join(names)


def series(prefix, n):
    return [prefix + str(i) for i in range(n)]


def cells():
    # Winds run counterclockwise, with the viewing seat at the bottom.
    for kind, count in [("h", 13), ("r", 21), ("w", 21)]:
        for seat in range(4):
            for j in range(count):
                if kind == "h":
                    x, y = (j - 6) * 660, -4880
                if kind == "r":
                    x, y = (j % 7 - 2) * 478, -1590 - (j // 7) * 644
                if kind == "w":
                    x, y = (j - 10) * 331, -3770
                x, y = rot(seat, x, y)
                yield f"{kind}{seat}_{j}", seat, x + WIDTH // 2, y


def rules(art):
    # Every working symbol is a mark so each pass can read just one field.
    marks = []
    defs = []
    steps = []

    def group(name, gs):
        defs.append(f"@{name} = [{join(gs)}];")

    def field(name, gs):
        group(name, gs)
        marks.extend(art.put(g) for g in gs)
        return gs

    def stage(name, lines, see=None):
        flag = f"lookupflag UseMarkFilteringSet [{see}];" if see else "lookupflag 0;"
        steps.append(f"lookup {name} {{ {flag}\n" + "\n".join(lines) + f"\n}} {name};")

    art.center()
    inks = list(art.tiles())
    group("inks", inks)
    art.put("advance", width=WIDTH)
    field("times", series("time", N + 1))
    field("views", series("view", 8))
    field("hidden", series("v", 4))
    field("show", series("show", 10))
    field("choices", series("choice", 14))
    field("work", ["head", "clock", "skip", "end"])
    field("steps", series("step", N + 1))
    field("tails", series("tail", N + 1))
    group("digits", [art.f.getBestCmap()[ord(c)] for c in "0123456789"])
    field("slot", series("slot", 136))
    for digit in range(10):
        field(f"out{digit}", series(f"out{digit}_", 136))
    group("out", [f"@out{d}" for d in range(10)])
    field("tile", series("tile", 34))
    locations = list(cells())
    places = [k for k, _, _, _ in locations]
    field("places", places)
    field("rotated", ["a" + k for k in places])
    for i in range(6):
        field(f"d{i}", series(f"d{i}_", 10))
    stage(
        "Reveal",
        [
            "sub @hidden' @show by [view4 view5 view6 view7];",
            "sub @hidden' by [view0 view1 view2 view3];",
        ],
    )
    for i in range(6):
        prev = "@views" if i == 0 else f"@d{i - 1}"
        stage(f"Seed{i}", [f"sub {prev} @{g}' by @d{i};" for g in ["digits", "show"]])

    def append(name, src, extra, guards):
        defs.append(
            f"lookup {name} {{ "
            + join(f"sub {g} by {g} {extra};" for g in src)
            + f" }} {name};"
        )
        stage("Do" + name, guards)

    for n in [2, 5]:
        append(
            f"Boot{n}",
            series(f"d{n}_", 10),
            "head",
            ([f"ignore sub @d{n}' @d3;"] if n == 2 else [])
            + [f"sub @d{n}' lookup Boot{n};"],
        )
    append(
        "End",
        ["head", *series("choice", 14)],
        "end",
        ["ignore sub [head @choices]' @choices;", "sub [head @choices]' lookup End;"],
    )

    # Consume one unit of TURN per input choice, then drop the future.
    stage("Tick", [f"sub choice{i} by clock choice{i};" for i in range(14)])
    stage(
        "Budget",
        ["sub [time0 skip] clock' by skip;"]
        + [f"sub time{i} clock' by time{i - 1};" for i in range(1, N + 1)],
        "@times clock skip",
    )
    stage("Trim", ["sub skip @choices' by NULL;"])
    stage("Clear", ["sub [skip @times] by NULL;"])
    stage(
        "TickAgain",
        [f"sub choice{i} by clock choice{i};" for i in range(14)]
        + ["sub end by clock end;"],
    )
    stage(
        "Number",
        [f"sub step{i} clock' by step{i + 1};" for i in range(N)]
        + ["sub clock' by step0;"],
        "clock @steps",
    )
    stage("Remaining", [f"sub step{i} end by tail{i};" for i in range(N + 1)])

    # Deal three packets of four and a single to each player. Each occupied
    # slot has a location and a physical wall index, still independent of seed.
    deal = []
    for s in range(4):
        for j in range(13):
            pos = 16 * (j // 4) + 4 * s + j % 4 if j < 12 else 48 + s
            deal.extend([f"h{s}_{j}", f"slot{pos}"])
    actions = []
    expand = [f"sub head by {join(deal)};"]
    events = []
    for i in range(N):
        for j in range(14):
            event = f"move{i}_{j}"
            events.append(event)
            actions.append(f"sub step{i} choice{j} by {event};")
            dest = f"to{i}_{j}" if j < 13 else f"r{i % 4}_{i // 4}"
            expand.append(f"sub {event} by {dest} slot{52 + i};")
    field("moves", events)
    stage("Actions", actions)
    field("targets", [f"to{i}_{j}" for i in range(N) for j in range(13)])
    # Keep remaining wall positions as well, so a diagnostic pass can verify
    # all 136 tiles. The last glyph supplies the entire table's width.
    stage("Expand", expand)
    tails = []
    for i in range(N + 1):
        rest = join(f"w{k // 21}_{k % 21} slot{52 + k}" for k in range(i, N))
        tails.append(f"sub tail{i} by left{i} {rest} advance;")
    # Keep the center counter a mark until the shuffle is complete.
    marks.extend(series("left", N + 1))
    for s in range(4):
        for j in range(13):
            # The next replacement of a slot sends its previous occupant
            # to that turn's river. The last occupant stays in the rack.
            key = f"h{s}_{j}"
            changes = [f"to{i}_{j}" for i in range(s, N, 4)]
            fieldset = join([key, *changes])
            stage(
                f"Flow{s}_{j}",
                [f"sub [{fieldset}]' {g} by r{s}_{t};" for t, g in enumerate(changes)]
                + [f"sub [{join(changes)}]' by {key};"],
                fieldset,
            )

    stage("Wall", tails)
    # Carry the current digit on the preceding result. This bounds each
    # lookup to one neighboring tile even when there are 136 to shuffle.
    for i, orders in reversed(list(enumerate(permutations()))):
        stage(
            f"Mix{i}",
            [
                f"sub [d{i}_{d} @out{d}] @slot' by [{join(f'out{d}_{n}' for n in order)}];"
                for d, order in enumerate(orders)
            ],
            f"@d{i} @slot @out",
        )
        stage(
            f"Reset{i}",
            [f"sub @out{d} by @slot;" for d in range(10)] + [f"sub @d{i} by NULL;"],
        )
    stage(
        "Faces", ["sub @slot by [" + join(f"tile{i // 4}" for i in range(136)) + "];"]
    )

    # Propagate the perspective the same way. Use distinct outputs for
    # opponents' hands so that hiding never changes the underlying deal.
    for v in range(8):
        field(f"map{v}", [f"m{v}{k}" for k in places])
    group("maps", [f"@map{v}" for v in range(8)])
    stage(
        "Rotate",
        [f"sub [view{v} @map{v}] @places' by @map{v};" for v in range(8)],
        "@views @places @maps",
    )

    def destination(v, k, seat):
        q = (seat - v) % 4
        prefix = "b" if k[0] == "h" and q and v < 4 else "a"
        return f"{prefix}{k[0]}{q}{k[2:]}"

    stage(
        "Resolve",
        [
            f"sub @map{v} by ["
            + join(destination(v, k, s) for k, s, _, _ in locations)
            + "];"
            for v in range(8)
        ],
    )
    group("remaining", series("left", N + 1))
    stage(
        "Seat",
        [
            f"sub [view{s} view{s + 4}]' left{i} by compass{s}_{i % 4 if i < N else 4};"
            for s in range(4)
            for i in range(N + 1)
        ],
        "@views @remaining",
    )
    paint = []
    anchors = []
    for q in range(4):
        for k, kind, n in [("h", "hand", 13), ("r", "river", 21), ("w", "wall", 21)]:
            src = join(f"a{k}{q}_{j}" for j in range(n))
            target = "[" + join(series(f"{kind}{q}_", 34)) + "]"
            paint.append(f"sub [{src}] @tile' by {target};")
        if q:
            hidden = series(f"bh{q}_", 13)
            for g in hidden:
                marks.append(art.put(g))
            paint.append(f"sub [{join(hidden)}] @tile' by hand{q}_34;")
    stage("Paint", paint)
    # Move final location tags out of GDEF's working marks, making them
    # anchor bases. GPOS puts their following zero-width tile at the anchor.
    bases = []
    for k, q, x, y in locations:
        base = art.put("base" + k)
        bases.append(base)
        anchors.append(f"pos base {base} <anchor {x} {y}> mark @piece;")
    stage(
        "Bases",
        ["sub @rotated by [" + join(bases) + "];"]
        + [f"sub bh{s}_{i} by baseh{s}_{i};" for s in range(1, 4) for i in range(13)],
    )
    # Keep the face id in each wall back. The inspector can isolate just
    # the front of the wall without dealing a second layout in the page.
    group(
        "board",
        bases
        + ["advance", "@inks", "@remaining"]
        + [f"compass{s}_{t}" for s in range(4) for t in range(5)],
    )
    group("front", [g for g in bases if g.startswith("basew")])
    group("faces", series("face", 34))
    peek = [
        f"sub @remaining @front [{join(series(f'wall{q}_', 34))}]' by @faces;"
        for q in range(4)
    ]
    return "\n".join(
        [
            *defs,
            "markClass @inks <anchor 0 0> @piece;",
            "table GDEF { GlyphClassDef , , [" + join(marks) + " @inks], ; } GDEF;",
            "feature rlig {",
            *steps,
            "} rlig;",
            "feature mark {",
            *anchors,
            "} mark;",
            "feature ss01 {",
            *peek,
            "sub @board by NULL; } ss01;",
        ]
    )


def build():
    f = TTFont(BASEFONT, recalcTimestamp=False)
    for t in ["GSUB", "GPOS", "GDEF"]:
        del f[t]
    art = Artwork(f)
    features = rules(art)
    for t in f["cmap"].tables:
        if t.isUnicode():
            t.cmap[ord("枱")] = t.cmap[ord("局")]
            for i, c in enumerate(CIRCLES):
                t.cmap[ord(c)] = f"choice{i}"
    f.setGlyphOrder(art.g.glyphOrder)
    addOpenTypeFeaturesFromString(f, features)
    b = FontBuilder(font=f)
    axes = [
        ("TURN", 0, N, N, "Turn"),
        ("SEAT", 0, 0, 3, "Viewing seat"),
        ("OPEN", 0, 0, 1, "Reveal hands"),
    ]
    b.setupFvar(axes, [])
    b.setupGvar({g: [] for g in f.getGlyphOrder()})
    b.setupStat([{"tag": t, "name": n} for t, _, _, _, n in axes])
    cmap = f.getBestCmap()
    changes = []
    for tag, c, token, maximum in [("TURN", "開", "time", N), ("SEAT", "枱", "v", 3)]:
        for i in range(maximum + 1):
            v = (i - (N if tag == "TURN" else 0)) / maximum
            d = 0.5 / maximum
            changes.append(
                (
                    [{tag: (max(-1, v - d), min(1, v + d))}],
                    {cmap[ord(c)]: token + str(i)},
                )
            )
    changes.append(
        ([{"OPEN": (0.5, 1)}], {cmap[ord(str(i))]: f"show{i}" for i in range(10)})
    )
    addFeatureVariations(f, changes)
    for r in f["name"].names:
        if r.nameID in (1, 3, 4, 6):
            r.string = {
                1: f"{FAMILY} Table",
                3: f"{FAMILY} Table {REVISION}",
                4: f"{FAMILY} Table",
                6: f"{FAMILY}Table-Regular",
            }[r.nameID]
    f.save(ROOT / f"experiments/table/{FAMILY}Table.ttf")
    f.flavor = "woff2"
    f.save(ROOT / f"experiments/table/{FAMILY}Table.woff2")
