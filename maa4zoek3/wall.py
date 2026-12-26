"""Build the standalone wall font from the base tiles."""

from random import Random

from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

from . import BASEFONT, FAMILY, REVISION, ROOT

SIZE = 136
DIGITS = 6


def permutations():
    # Fix the tables for reproducible records. A digit selects a permutation,
    # never a whole wall. Composition happens at shaping time.
    rng = Random(852)
    return [[rng.sample(range(SIZE), SIZE) for _ in range(10)] for _ in range(DIGITS)]


def glyph(c):
    return f"uni{ord(c):04X}"


def rules(blank):
    defs, steps, marks = [], [], []

    def group(name, values):
        defs.append(f"@{name} = [{' '.join(values)}];")

    def new(*names, marked=False):
        for name in names:
            blank(name)
        if marked:
            marks.extend(names)
        return names

    def series(name, size=SIZE, marked=True):
        group(name, new(*(f"w{name}{i}" for i in range(size)), marked=marked))

    def stage(name, body, flag="0"):
        steps.append(
            f"lookup W{name} {{ lookupflag {flag}; {' '.join(body)} }} W{name};"
        )

    # The base font has already read the tile names. Opening commands only
    # fire for exactly three or six digits. Ordinary records pass through.
    modes = {"開枱": "deal", "開局": "deal", "開牌": "reveal", "試牌": "audit"}
    group("modes", new("deal", "reveal", "audit"))
    group("arabic", map(glyph, "0123456789"))
    group("han", map(glyph, "零一二三四五六七八九"))
    group("num", ["@arabic", "@han"])
    defs.append(
        "lookup WStart { "
        + " ".join(
            f"sub {glyph(a)} {glyph(b)} by {mode};" for (a, b), mode in modes.items()
        )
        + " } WStart;"
    )
    guards = []
    for a, b in modes:
        prefix = f"{glyph(a)}' {glyph(b)} "
        for n in (6, 3):
            guards += [
                "ignore sub " + prefix + "@num " * (n + 1) + ";",
                f"sub {glyph(a)}' lookup WStart {glyph(b)} " + "@num " * n + ";",
            ]
    stage("Guard", guards)
    for i in range(DIGITS):
        series("d" + str(i), 10, False)
        prev = "@modes" if i == 0 else f"@d{i - 1}"
        stage(
            f"Read{i}",
            [f"sub {prev} @{alphabet}' by @d{i};" for alphabet in ("arabic", "han")],
        )
    new("head", "full", "probe")
    for mode, tag in (("deal", "head"), ("reveal", "full"), ("audit", "probe")):
        for n in (3, 6):
            name = f"Add{tag}{n}"
            defs.append(
                f"lookup {name} {{ "
                + " ".join(
                    f"sub wd{n - 1}{d} by wd{n - 1}{d} {tag};" for d in range(10)
                )
                + f" }} {name};"
            )
            prefix = mode + " " + " ".join(f"@d{i}" for i in range(n)) + "'"
            stage(
                name,
                ([f"ignore sub {prefix} @d3;"] if n == 3 else [])
                + [f"sub {prefix} lookup {name};"],
            )
    stage("Mode", ["sub @modes by NULL;"])

    # Walk through a seeded record once, skipping the base font's tile marks.
    # Keep command glyphs until each 摸 has a physical position assigned.
    commands = {glyph(c): "v" + glyph(c) for c in "打碰上槓暗加"}
    new(*commands.values(), "ask", "tail", "scan", "endScan")
    group("live", ["head", "ask", "tail", *commands.values()])
    stage(
        "Tag",
        [f"sub @live {src}' by {dst};" for src, dst in commands.items()]
        + [
            "sub @live uni6478' by ask;",
            "sub @live uni88DC' by tail;",
            "sub [probe scan endScan] uni6478' by scan;",
            "sub [probe scan endScan] uni88DC' by endScan;",
        ],
        "IgnoreMarks",
    )
    group("held", [f"tile{i}" for i in range(34)])
    stage("Kong", ["sub vuni69D3 @held ask' by tail;"])
    new("front", "back", "readDraw", "tick", "overflow", "inspectWall", marked=True)
    masked = new(*["m" + c for c in commands], marked=True)
    stage(
        "Mask",
        [f"sub {cmd} by {mask};" for cmd, mask in zip(commands.values(), masked)],
    )
    stage(
        "Expand",
        [
            "sub head by " + "front " * 13 + ";",
            "sub full by inspectWall " + "front " * SIZE + ";",
            "sub probe by inspectWall;",
            "sub scan by front;",
            "sub endScan by back;",
            "sub ask by readDraw front;",
            "sub tail by readDraw back;",
        ],
    )
    # A shared counter stops the two ends ever crossing. A direction-specific
    # counter then numbers only requests from its own end of the wall.
    stage("Clock", ["sub front by tick front;", "sub back by tick back;"])
    for name, request in (("count", "tick"), ("f", "front"), ("b", "back")):
        series(name)
        overflow = (
            ["sub [wcount135 overflow] tick' by overflow;"] if name == "count" else []
        )
        stage(
            "Count" + name,
            overflow
            + [f"sub w{name}{i} {request}' by w{name}{i + 1};" for i in range(SIZE - 1)]
            + [f"sub {request}' by w{name}0;"],
            f"UseMarkFilteringSet [@{name} {request} overflow]",
        )
        if name == "count":
            stage("Exhaust", ["sub overflow [front back]' by NULL;"])
            stage("Clear", ["sub @count by NULL;"])
    series("slot")
    series("done")
    stage(
        "Index",
        [
            "sub @f by @slot;",
            "sub @b by [" + " ".join(f"wslot{i}" for i in reversed(range(SIZE))) + "];",
        ],
    )
    # Consume digits right to left. Filtering hides completed positions from
    # the next one, leaving the same seed digit visible to every position.
    maps = permutations()
    for i in reversed(range(DIGITS)):
        stage(
            f"Digit{i}",
            [
                f"sub wd{i}{d} @slot' by ["
                + " ".join(f"wdone{j}" for j in order)
                + "];"
                for d, order in enumerate(maps[i])
            ],
            "UseMarkFilteringSet @slot",
        )
        stage(f"Reset{i}", ["sub @done by @slot;"])
        stage(f"Pop{i}", [f"sub @d{i} by NULL;"])
    # 開牌 and 試牌 show the wall, not a hand. Emit final faces directly so
    # the hand interpreter never scores or counts these slots as loose tiles.
    group("faces", [f"face{i}" for i in range(34)])
    stage(
        "Inspect",
        [
            "sub [inspectWall @faces] @slot' by ["
            + " ".join(f"face{i // 4}" for i in range(SIZE))
            + "];"
        ],
    )
    stage(
        "Finish",
        [
            "sub inspectWall by NULL;",
            "sub @slot by [" + " ".join(f"tile{i // 4}" for i in range(SIZE)) + "];",
            "sub readDraw by uni6478;",
            "sub overflow by uni932F;",
            *[f"sub {mask} by {cmd};" for cmd, mask in zip(commands, masked)],
        ],
    )
    return "\n".join([*defs, "feature rlig {", *steps, "} rlig;"]), marks


def shift(table, amount, start=0):
    if hasattr(table, "LookupListIndex") and table.LookupListIndex >= start:
        table.LookupListIndex += amount
    for child in table.iterSubTables():
        shift(child.value, amount, start)


def build():
    font = TTFont(BASEFONT, recalcTimestamp=False)
    base = font["GSUB"].table
    gdef = font["GDEF"].table
    glyf = font["glyf"]
    metrics = font["hmtx"].metrics

    def put(name, pen, width=0):
        glyf[name] = pen.glyph()
        metrics[name] = (width, 0)

    source = TTFont(ROOT / ".cache/YujiBoku.ttf")
    glyphs = source.getGlyphSet()
    for c in "零補枱":
        pen = TTGlyphPen(None)
        for i, letter in enumerate("木台" if c == "枱" else c):
            outline = glyphs[source.getBestCmap()[ord(letter)]]
            scale = 1000 / outline.width
            outline.draw(
                TransformPen(
                    pen, (scale / (2 if c == "枱" else 1), 0, 0, scale, 500 * i, 0)
                )
            )
        put(glyph(c), pen, 1000)
        for table in font["cmap"].tables:
            if table.isUnicode():
                table.cmap[ord(c)] = glyph(c)
    features, marks = rules(lambda name: put(name, TTGlyphPen(None)))
    font.setGlyphOrder(glyf.glyphOrder)
    overlay = TTFont()
    overlay.setGlyphOrder(font.getGlyphOrder())
    addOpenTypeFeaturesFromString(overlay, features)
    new = overlay["GSUB"].table
    # Insert immediately after name ligatures, before the ordinary game
    # interpreter. Retain all original optional features and artwork.
    insert = 1
    extra = new.LookupList.Lookup
    for lookup in base.LookupList.Lookup:
        shift(lookup, len(extra), insert)
    sets = gdef.MarkGlyphSetsDef
    for lookup in extra:
        shift(lookup, insert)
        if lookup.LookupFlag & 16:
            lookup.MarkFilteringSet += sets.MarkSetCount
    sets.Coverage.extend(overlay["GDEF"].table.MarkGlyphSetsDef.Coverage)
    sets.MarkSetCount = len(sets.Coverage)
    gdef.GlyphClassDef.classDefs.update(dict.fromkeys(marks, 3))
    base.LookupList.Lookup[insert:insert] = extra
    base.LookupList.LookupCount = len(base.LookupList.Lookup)
    for rec in base.FeatureList.FeatureRecord:
        indices = [
            i + len(extra) if i >= insert else i for i in rec.Feature.LookupListIndex
        ]
        if rec.FeatureTag == "rlig":
            indices[1:1] = [
                insert + i
                for i in new.FeatureList.FeatureRecord[0].Feature.LookupListIndex
            ]
        rec.Feature.LookupListIndex = indices
        rec.Feature.LookupCount = len(indices)
    for row in font["name"].names:
        if row.nameID in (1, 3, 4, 6):
            row.string = {
                1: f"{FAMILY} Wall",
                3: f"{FAMILY} Wall {REVISION}",
                4: f"{FAMILY} Wall",
                6: f"{FAMILY}Wall-Regular",
            }[row.nameID]
    font.save(ROOT / f"experiments/wall/{FAMILY}Wall.ttf")
    font.flavor = "woff2"
    font.save(ROOT / f"experiments/wall/{FAMILY}Wall.woff2")
