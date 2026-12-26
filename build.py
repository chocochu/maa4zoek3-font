# /// script
# requires-python = ">=3.11"
# dependencies = ["fonttools==4.69.1", "brotli==1.2.1"]
# ///
"""Build 麻雀體 from brush outlines and original geometric tile faces."""

from hashlib import sha256
from pathlib import Path
from urllib.request import urlretrieve

from fontTools.colorLib.builder import buildCOLR, buildCPAL
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

from hand import compile_hand

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / ".cache/YujiBoku.ttf"
REV = "d50d12f162efc7bde4ce60f64b03949c56c9f317"
NUM = "一二三四五六七八九"
HONOURS = "東南西北中發白"
TILES = [n + s for s in "萬筒索" for n in NUM] + list(HONOURS)
ALIASES = {n + "條": n + "索" for n in NUM} | {n + "餅": n + "筒" for n in NUM}
ALIASES.update({"白板": "白", "發財": "發", "紅中": "中"})
INK, RED, GREEN, IVORY, EDGE, BASE, LIGHT, SHADE = range(8)
COLORS = [
    "122e41",
    "c1281e",
    "007455",
    "fff7da",
    "ddc89b",
    "075744",
    "fffff4",
    "b09869",
]
WIDTH = 744
glyphs, metrics, layers = {}, {}, {}


def put(name, pen, advance=0):
    g = pen.glyph()
    g.recalcBounds(glyphs)
    glyphs[name] = g
    metrics[name] = (advance, getattr(g, "xMin", 0))


def box(p, x, y, w, h, r):
    p.moveTo((x + r, y))
    for corner, end, start in [
        ((x, y), (x, y + r), (x, y + h - r)),
        ((x, y + h), (x + r, y + h), (x + w - r, y + h)),
        ((x + w, y + h), (x + w, y + h - r), (x + w, y + r)),
        ((x + w, y), (x + w - r, y), (x + r, y)),
    ]:
        p.qCurveTo(corner, end)
        p.lineTo(start)
    p.closePath()


def circle(p, x, y, r):
    # Eight quadratic arcs
    k = r * 0.414214
    d = r * 0.707107
    p.moveTo((x + r, y))
    for i, j, a, b in [
        (r, -k, d, -d),
        (k, -r, 0, -r),
        (-k, -r, -d, -d),
        (-r, -k, -r, 0),
        (-r, k, -d, d),
        (-k, r, 0, r),
        (k, r, d, d),
        (r, k, r, 0),
    ]:
        p.qCurveTo((x + i, y + j), (x + a, y + b))
    p.closePath()


def brush(p, c, x, y, w, h):
    g = source[source.font.getBestCmap()[ord(c)]]
    b = source.font["glyf"][g.name]
    sx, sy = w / (b.xMax - b.xMin), h / (b.yMax - b.yMin)
    g.draw(TransformPen(p, (sx, 0, 0, sy, x - sx * b.xMin, y - sy * b.yMin)))


def layer(stack, color):
    pen = TTGlyphPen(None)
    stack.append((pen, color))
    return pen


def finish(stack):
    parts = []
    for pen, color in stack:
        name = f"part{len(glyphs)}"
        put(name, pen)
        parts.append((name, color))
    return parts


def dots(stack, rank):
    if rank == 1:
        for r, c in [
            (252, GREEN),
            (226, IVORY),
            (212, GREEN),
            (145, IVORY),
            (134, INK),
            (113, IVORY),
            (102, RED),
            (37, IVORY),
            (21, RED),
        ]:
            circle(layer(stack, c), 372, 407, r)
        p = layer(stack, IVORY)
        for x, y in [
            (180, 0),
            (156, 90),
            (90, 156),
            (0, 180),
            (-90, 156),
            (-156, 90),
            (-180, 0),
            (-156, -90),
            (-90, -156),
            (0, -180),
            (90, -156),
            (156, -90),
        ]:
            circle(p, 372 + x, 407 + y, 21)
        return
    # Top to bottom. A dot is a blank position.
    pattern = [
        "",
        "",
        "G/R",
        "G../.R./..B",
        "GB/BG",
        "GB/.R./BG",
        "GG/RR/RR",
        "G../.G./..G/R.R/R.R",
        "BB/BB/BB/BB",
        "GGG/RRR/BBB",
    ][rank]
    rows = pattern.split("/")
    dx = {1: 0, 2: 274, 3: 181}[len(rows[0])]
    dy = {2: 328, 3: 240, 4: 185, 5: 148}[len(rows)]
    radius = [0, 0, 149, 113, 117, 108, 107, 78, 85, 84][rank]
    for i, row in enumerate(rows):
        for j, col in enumerate(row):
            if col == ".":
                continue
            x = 372 + (j - (len(row) - 1) / 2) * dx
            y = 407 + ((len(rows) - 1) / 2 - i) * dy
            color = {"G": GREEN, "B": INK, "R": RED}[col]
            for factor, c in [(1, color), (0.71, IVORY), (0.58, color), (0.16, IVORY)]:
                circle(layer(stack, c), x, y, radius * factor)


def bird(stack):
    # A long-tailed sparrow looking left, on a red bamboo branch.
    def shape(color, start, *segments):
        p = layer(stack, color)
        p.moveTo(start)
        for s in segments:
            if len(s) == 2:
                p.lineTo(s)
            else:
                p.qCurveTo(s[:2], s[2:])
        p.closePath()

    shape(RED, (91, 269), (498, 231), (508, 199), (92, 230))
    shape(RED, (227, 243), (269, 367), (299, 338), (265, 235))
    shape(INK, (313, 416), (575, 69), (475, 119), (291, 355))
    shape(GREEN, (290, 380), (634, 170), (548, 152), (300, 317))
    shape(INK, (167, 649), (69, 584), (175, 589))
    shape(
        GREEN,
        (140, 593),
        (143, 760, 281, 741),
        (382, 724, 380, 606),
        (510, 558, 537, 316),
        (335, 284, 224, 371),
        (135, 445, 140, 593),
    )
    shape(
        IVORY,
        (146, 574),
        (204, 565, 249, 520),
        (203, 456, 290, 367),
        (142, 412, 146, 574),
    )
    shape(RED, (149, 539), (222, 497), (198, 415, 156, 442), (125, 483, 149, 539))
    shape(IVORY, (252, 552), (370, 654, 502, 344), (264, 348, 252, 552))
    shape(INK, (274, 546), (388, 595, 477, 364), (286, 387, 274, 546))
    shape(GREEN, (323, 514), (389, 484), (430, 408))
    circle(layer(stack, IVORY), 223, 653, 49)
    circle(layer(stack, INK), 217, 655, 29)
    circle(layer(stack, LIGHT), 210, 667, 9)


def sticks(stack, rank):
    if rank == 1:
        return bird(stack)
    pattern = [
        "",
        "",
        "G/G",
        ".G./G.G",
        "GG/GG",
        "G.G/.R./G.G",
        "GGG/GGG",
        ".R./GGG/GGG",
        "GG/GG/GG/GG",
        "GRG/GRG/GRG",
    ][rank]
    rows = pattern.split("/")
    for i, row in enumerate(rows):
        for j, col in enumerate(row):
            if col == ".":
                continue
            step = 720 / len(rows)
            x = 372 + (j - (len(row) - 1) / 2) * 206
            y = 407 + ((len(rows) - 1) / 2 - i) * step
            h = step * 0.83

            # The eight bamboos form two mirrored chevrons.
            shift = (1 if (i + j) % 2 else -1) * 0.71 if rank == 8 else 0
            skew = (1, 0, shift, 1, -shift * y, 0)
            p = TransformPen(layer(stack, RED if col == "R" else GREEN), skew)
            box(p, x - 39, y - h / 2, 78, h, 25)
            for pos in (-1, 0, 1):
                box(p, x - 60, y + pos * (h / 2 - 20) - 19, 120, 38, 16)
            p = TransformPen(layer(stack, IVORY), skew)
            for pos in (-1, 1):
                box(p, x - 16, y + pos * h / 4 - h * 0.118, 12, h * 0.236, 5)


def face(stack, text):
    if text == "白":
        for color, inset in [(INK, 0), (IVORY, 40), (INK, 58), (IVORY, 75)]:
            box(
                layer(stack, color),
                135 + inset,
                78 + inset,
                474 - inset * 2,
                660 - inset * 2,
                27,
            )
    elif text in HONOURS:
        color = {"中": RED, "發": GREEN}.get(text, INK)
        brush(layer(stack, color), text, 115, 100, 514, 614)
    elif text[1] == "萬":
        height = [80, 206, 256, 264, 284, 286, 286, 226, 288][NUM.index(text[0])]
        brush(layer(stack, INK), text[0], 156, 603 - height / 2, 432, height)
        brush(layer(stack, RED), "萬", 133, 52, 478, 391)
    else:
        (dots if text[1] == "筒" else sticks)(stack, NUM.index(text[0]) + 1)


def make_tiles():
    body = []
    for color, x, y, w, h, r in [
        (BASE, 24, -150, 696, 1020, 74),
        (SHADE, 24, -107, 696, 977, 74),
        (EDGE, 24, -80, 696, 950, 74),
        (LIGHT, 24, -42, 696, 912, 74),
        (IVORY, 35, -42, 674, 892, 64),
    ]:
        box(layer(body, color), x, y, w, h, r)
    body = finish(body)
    for i, text in enumerate(TILES):
        art = []
        face(art, text)
        art = finish(art)
        name = f"face{i}"
        layers[name] = body + art
        fallback = TTGlyphPen(glyphs)
        for part, c in art:
            if c != IVORY:
                fallback.addComponent(part, (1, 0, 0, 1, 0, 0))
        put(name, fallback, WIDTH)


def build():
    global source
    SOURCE.parent.mkdir(exist_ok=True)
    if not SOURCE.exists():
        urlretrieve(
            f"https://raw.githubusercontent.com/google/fonts/{REV}/ofl/yujiboku/YujiBoku-Regular.ttf",
            SOURCE,
        )
    if (
        sha256(SOURCE.read_bytes()).hexdigest()
        != "94fda16384f3bdac24376a000c57e99abfa314961bd89ef27badfb7410322003"
    ):
        raise ValueError("Unexpected Yuji Boku source file")
    base = TTFont(SOURCE)
    source = base.getGlyphSet()
    put(".notdef", TTGlyphPen(None), 1000)
    put("space", TTGlyphPen(None), 240)
    chars = sorted(
        set("".join(TILES + list(ALIASES)) + "摸自麻雀體香港字牌試手風打開局食糊")
    )
    cmap = {32: "space"}
    for c in chars:
        name = cmap[ord(c)] = f"uni{ord(c):04X}"
        p = TTGlyphPen(None)
        source[base.getBestCmap()[ord(c)]].draw(p)
        put(name, p, 1000)
    make_tiles()
    seal = []
    box(layer(seal, RED), 90, 18, 575, 785, 47)
    for c, y in zip("自摸", [450, 82]):
        brush(layer(seal, IVORY), c, 184, y, 375, 300)
    seal = finish(seal)
    layers["win"] = seal
    mono = TTGlyphPen(glyphs)
    for part, c in seal[1:]:
        mono.addComponent(part, (1, 0, 0, 1, 0, 0))
    put("win", mono, WIDTH)
    rules = []
    for key, val in ({t: t for t in TILES} | ALIASES).items():
        inputs = " ".join(cmap[ord(c)] for c in key)
        rules.append(f"sub {inputs} by tile{TILES.index(val)};")
    features = (
        """
        languagesystem DFLT dflt;
        languagesystem hani dflt;
        feature rlig {
    """
        + "\n".join(rules)
        + "} rlig;"
    )
    features += compile_hand(lambda name: put(name, TTGlyphPen(None)))
    # Keep the entire draw in one shaping run even on a phone. Move the
    # first seven tiles up and rewind their advance before drawing row two.
    faces = " ".join(f"face{i}" for i in range(len(TILES)))
    features += f"""
        @faces = [{faces}];
        feature ss01 {{
            pos {"@faces' <0 1150 0 0> " * 6}
                @faces' <0 1150 {-7 * WIDTH} 0> {"@faces " * 7} [win nothing];
        }} ss01;
    """
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(list(glyphs))
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=910, descent=-190)
    fb.setupOS2(
        sTypoAscender=910, sTypoDescender=-190, usWinAscent=1000, usWinDescent=250
    )
    fb.setupNameTable(
        {
            "familyName": {"en": "Maajeuk", "zh-HK": "麻雀體"},
            "styleName": "Regular",
            "psName": "Maajeuk-Regular",
            "fullName": "Maajeuk Regular",
            "uniqueFontIdentifier": "Maajeuk Regular 0.1",
            "copyright": base["name"].getDebugName(0),
            "licenseDescription": "SIL Open Font License 1.1",
        }
    )
    fb.setupPost()
    font = fb.font
    font["COLR"] = buildCOLR(layers, version=0)
    font["CPAL"] = buildCPAL(
        [[tuple(v / 255 for v in bytes.fromhex(rgb)) + (1,) for rgb in COLORS]]
    )
    addOpenTypeFeaturesFromString(font, features)
    # Rebuild the same binary for the same input.
    font.recalcTimestamp = False
    font["head"].created = font["head"].modified = base["head"].modified
    font.save(ROOT / "Maajeuk.ttf")
    font.flavor = "woff2"
    font.save(ROOT / "Maajeuk.woff2")


if __name__ == "__main__":
    build()
