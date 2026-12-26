"""Add named styles, board artwork and variable line metrics to the compiled game."""

from copy import deepcopy

from fontTools.fontBuilder import FontBuilder
from fontTools.ttLib import newTable
from fontTools.ttLib.tables import otTables as ot
from fontTools.varLib.featureVars import addFeatureVariations
from fontTools.varLib.varStore import OnlineVarStoreBuilder

from . import FAMILY
from .table import Artwork, LayerRecord
from .tiles import BASE, GOLD, GREEN, IVORY, JADE

REGULAR = (910, -190)
WIDE = (3650, -1500)
TABLE = (11300, -1580)


def apply(f):
    """Keep the base family name, including its Hong Kong localisation."""
    version = "1.700"
    f["head"].fontRevision = float(version)
    for record in f["name"].names:
        if record.nameID == 3:
            record.string = f"{FAMILY} Regular {version}"
        elif record.nameID == 5:
            record.string = "Version " + version
    a, d = REGULAR
    f["hhea"].ascent = f["OS/2"].sTypoAscender = f["OS/2"].usWinAscent = a
    f["hhea"].descent = f["OS/2"].sTypoDescender = d
    f["OS/2"].usWinDescent = -d
    f["OS/2"].fsSelection |= 1 << 7
    f["OS/2"].version = max(f["OS/2"].version, 4)

    # The wide board uses the same game, changing only its final glyphs
    # and anchors. The 'rlig' variation runs after the original game rules.
    replacements = wide(f)
    fb = FontBuilder(font=f)
    fb.setupFvar(
        [("MODE", 0, 0, 1, "Board space")],
        [
            {
                "location": {"MODE": i},
                "stylename": style,
                "postscriptfontname": f"{FAMILY}-{style}",
            }
            for i, style in ((0, "Regular"), (0.5, "Wide"), (1, "Board"))
        ],
    )
    fb.setupGvar({})
    fb.setupStat(
        [
            {
                "tag": "MODE",
                "name": "Board space",
                "values": [
                    {"value": 0, "name": "Regular", "flags": 2},
                    {"value": 0.5, "name": "Wide"},
                    {"value": 1, "name": "Board"},
                ],
            }
        ]
    )
    store = OnlineVarStoreBuilder(["MODE"])
    store.setSupports([{"MODE": (0.0, 0.5, 1.0)}, {"MODE": (0.5, 1.0, 1.0)}])
    f["MVAR"] = newTable("MVAR")
    m = f["MVAR"].table = ot.MVAR()
    m.Version, m.Reserved, m.ValueRecordSize = 0x10000, 0, 8
    m.ValueRecord = []
    up, down = ([w - a, b - a] for a, w, b in zip(REGULAR, WIDE, TABLE, strict=True))
    for tag, delta in [
        ("hasc", up),
        ("hcla", up),
        ("hcld", [-v for v in down]),
        ("hdsc", down),
    ]:
        r = ot.MetricsValueRecord()
        r.ValueTag = tag
        r.VarIdx = store.storeDeltas(delta)
        m.ValueRecord.append(r)
    m.ValueRecordCount = len(m.ValueRecord)
    m.VarStore = store.finish()
    addFeatureVariations(
        f, [([{"MODE": (0.5, 1 - 1 / 16384)}], replacements)], featureTag="rlig"
    )


class WideArt(Artwork):
    def __init__(self, f):
        super().__init__(f)
        self.replacements = {}

    def variant(self, name):
        return self.replacements.setdefault(name, name + ".wide")

    # The original game already has ink0, ink1, etc.
    def put(self, name, pen=None, width=0):
        if name.startswith("ink"):
            name = "wide" + name
        return super().put(name, pen, width)

    def paint(self, name, layers):
        self.stack(self.variant(name), layers, [layer.name for layer in layers])

    def lettering(self, word, x, y, height, color):
        width = round(0.86 * height)
        return [
            self.letter(
                c,
                round(x + (i - (len(word) - 1) / 2) * height * 1.12 - width / 2),
                round(y - height / 2),
                width,
                height,
                color,
            )
            for i, c in enumerate(word)
        ]

    def move(self, source, scale, x, y):
        transform = (scale, 0, 0, scale, round(x), round(y))
        return [
            LayerRecord(self.part(p.name, transform), p.colorID)
            for p in self.layers[source]
        ]


# One row for each opponent's rack, two for discards. The East rack,
# keyboard feedback, scoring and settlement retain their original scale.
CENTERS = (2020, 5760, 9500)


def point(name):
    kind = name[4]
    q, i = map(int, name[5:].split("_"))
    if kind == "h":
        return CENTERS[q - 1] + (i - 6) * 272, 2890
    if kind == "r":
        if q == 0:
            return 735 + i * 303, 1375
        return CENTERS[q - 1] + (2 * (i % 12) - 11) * 148, 2430 - (i // 12) * 420
    if kind == "w":
        return 297 + q * 1920 + i * 89, 1010
    raise ValueError(name)


def wide(f):
    a = WideArt(f)
    box = a.shape
    text = a.lettering
    edge = [
        box(BASE, 0, -1440, 11520, 5020, 252),
        box(GOLD, 55, -1385, 11410, 4910, 207),
        box(BASE, 78, -1362, 11364, 4864, 192),
        box(JADE, 126, -205, 11268, 3650, 144),
    ]
    cloth = edge + [
        box(BASE, 7890, 944, 3320, 792, 110),
        box(JADE, 7925, 979, 945, 722, 83),
        *text("東", 405, 1375, 315, GOLD),
    ]
    for x, seat in zip(CENTERS, "南西北"):
        cloth += [
            box(BASE, x - 1810, 1785, 3620, 1640, 92),
            box(JADE, x - 1780, 1815, 3560, 855, 65),
            box(GREEN, x - 1250, 3264, 852, 16, 8),
            box(GREEN, x + 398, 3264, 852, 16, 8),
            *text(seat + "家", x, 3264, 250, GOLD),
        ]
    a.paint("frame", cloth)
    a.paint(
        "sealed",
        edge
        + a.move("sealed", 0.48, 2995, -456)[-9:]
        + text("麻雀體", 2775, 1470, 545, GOLD)
        + text("開枱", 8700, 1470, 624, IVORY)
        + text("play", 5760, -789, 472, IVORY),
    )
    f["hmtx"].metrics["sealed.wide"] = (11520, 0)
    for name in list(a.layers):
        if name.startswith(("river", "hand")):
            tile = int(name.split("_")[1])
            s = 0.354 if name.startswith("hand") else 0.386
            a.paint(
                name,
                a.move("back" if tile == 34 else f"face{tile}", s, -372 * s, -360 * s),
            )
        elif name.startswith("open"):
            # The last three opponent slots hold the sideways claimed set.
            a.paint(name, a.move("meld" + name.split("_", 1)[1], 0.36, -402, -130))
        elif name.startswith("wall"):
            a.paint(name, [box(GOLD, -30, -36, 60, 72, 9)])
        elif name.startswith("remain"):
            a.paint(name, text(name[6:].zfill(2), 8397, 1340, 347, GOLD))
        elif name.startswith("status"):
            a.paint(name, a.move(name, 0.79, 10025 - 5760 * 0.79, 1340 - 4940 * 0.79))
        elif name in ("finishwin", "finishclaimed"):
            x = 10025 - 10968
            a.paint(
                name,
                [
                    box(BASE, x - 1090, 980, 2180, 716, 55),
                    *text(
                        "自摸" if name == "finishwin" else "食糊", x, 1340, 442, GOLD
                    ),
                ],
            )
    # Only anchors move. The original OpenType rules still deal the wall,
    # gather real hand/river slots and replay decisions, including undo.
    classes = f["GDEF"].table.GlyphClassDef.classDefs
    for name, alt in a.replacements.items():
        if name in classes:
            classes[alt] = classes[name]
    for lookup in f["GPOS"].table.LookupList.Lookup:
        for sub in lookup.SubTable:
            if not hasattr(sub, "BaseCoverage"):
                continue
            # Coverage and the matching record array have the same glyph-ID order.
            marks = sub.MarkArray.MarkRecord
            src = dict(zip(sub.MarkCoverage.glyphs, marks, strict=True))
            for name, alt in a.replacements.items():
                if name in src:
                    sub.MarkCoverage.glyphs.append(alt)
                    marks.append(src[name])
            sub.MarkArray.MarkCount = len(marks)
            bases = sub.BaseArray.BaseRecord
            for name, record in list(zip(sub.BaseCoverage.glyphs, bases, strict=True)):
                if name.startswith("base"):
                    copy = deepcopy(record)
                    anchor = copy.BaseAnchor[0]
                    anchor.XCoordinate, anchor.YCoordinate = point(name)
                    alt = a.put(a.variant(name))
                    if name in classes:
                        classes[alt] = classes[name]
                    sub.BaseCoverage.glyphs.append(alt)
                    bases.append(copy)
            sub.BaseArray.BaseCount = len(bases)
    f.setGlyphOrder(a.g.glyphOrder)
    return a.replacements
