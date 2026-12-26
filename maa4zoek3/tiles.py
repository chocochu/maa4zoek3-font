"""Build 麻雀體 from Yuji Boku, I.Mahjong HK and custom tile engravings."""

from hashlib import sha256
from json import dumps
from math import cos, sin, tau
from urllib.request import urlretrieve

from fontTools.colorLib.builder import buildCOLR, buildCPAL
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.recordingPen import RecordingPen, replayRecording
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib.path import parse_path
from fontTools.ttLib import TTFont

from . import BASEFONT, FAMILY, REVISION, ROOT, rules
from .calls import COMMANDS, GROUPS, SCORE_WORDS, SORT_WORDS
from .english import CODES, HONOUR_KEYS, compile_english, names
from .hand import MAX_DISCARDS, PATTERNS, SEALS, TOTALS, WARNINGS, compile_hand


def font_source(filename, path, digest):
    local = ROOT / ".cache" / filename
    local.parent.mkdir(exist_ok=True)
    if not local.exists():
        urlretrieve(f"https://raw.githubusercontent.com/{path}", local)
    if sha256(local.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected font source: {filename}")
    return TTFont(local)


NUM = "一二三四五六七八九"
HONOURS = "東南西北中發白"
TILES = [n + s for s in "萬筒索" for n in NUM] + list(HONOURS)
ALIASES = {n + "條": n + "索" for n in NUM} | {n + "餅": n + "筒" for n in NUM}
ALIASES.update(
    {
        str(i + 1) + s: ALIASES.get(n + s, n + s)
        for s in "萬筒索條餅"
        for i, n in enumerate(NUM)
    }
)
ALIASES.update({"白板": "白", "發財": "發", "紅中": "中"})
INK, RED, GREEN, IVORY, EDGE, BASE, LIGHT, SHADE, ETCH, JADE, GOLD, BLUSH = range(12)
COLORS = [
    "18347b",
    "bf1c26",
    "007453",
    "fff9e7",
    "ead9b3",
    "033e35",
    "fffef7",
    "c5ac7c",
    "bba27c",
    "0c795f",
    "f5ce77",
    "ffd3c9",
]
WIDTH = 744
glyphs, metrics, layers = {}, {}, {}
outlines = {}


def put(name, pen, advance=0, *, share=False):
    g = pen.glyph()
    g.recalcBounds(glyphs)
    # Only unnamed paint layers are interchangeable. A game token can
    # carry different state even if it has exactly the same outline.
    if share and not g.isComposite():
        original = outlines.setdefault(g.compile(None, recalcBBoxes=False), name)
        if original != name:
            return original
    glyphs[name] = g
    metrics[name] = (advance, getattr(g, "xMin", 0))
    return name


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
        name = put(f"part{len(glyphs)}", pen, share=True)
        parts.append((name, color))
    return parts


def ring(p, x, y, r, cut):
    circle(p, x, y, r)
    circle(ReverseContourPen(p), x, y, cut)


def rosette(stack):
    # Compass rings, then twelve cuts swept clockwise with a graver.
    p = layer(stack, INK)
    ring(p, 372, 405, 276, 244)
    ring(p, 372, 405, 134, 115)
    p = layer(stack, GREEN)
    for i in range(12):
        t = i * tau / 12
        leaf = TransformPen(p, (cos(t), sin(t), -sin(t), cos(t), 372, 405))
        leaf.moveTo((-53, 188))
        leaf.qCurveTo((-28, 270), (45, 183))
        leaf.qCurveTo((26, 103), (-53, 188))
        leaf.closePath()
    p = layer(stack, RED)
    ring(p, 372, 405, 99, 57)
    circle(p, 372, 405, 32)


def dots(stack, rank):
    if rank == 1:
        return rosette(stack)
    # Positions are measured from the centre of the face, top row first.
    # The six and seven each have a tight red square below the jade pips.
    points = []
    if rank in (6, 7):
        top = (
            [(-98, 250), (98, 250)]
            if rank == 6
            else [(-183, 298), (0, 220), (183, 142)]
        )
        points.extend((x, y, GREEN) for x, y in top)
        points.extend((x, y, RED) for x in (-98, 98) for y in (-63, -259))
    else:
        pattern = {
            2: "G/B",
            3: "G../.R./..B",
            4: "GB/BG",
            5: "G.B/.R./B.G",
            8: "BB/BB/BB/BB",
            9: "GGG/RRR/BBB",
        }[rank]
        rows = pattern.split("/")
        dx = {1: 0, 2: 264, 3: 192}[len(rows[0])]
        dy = {2: 346, 3: 247, 4: 190}[len(rows)]
        for i, row in enumerate(rows):
            for j, c in enumerate(row):
                if c != ".":
                    points.append(
                        (
                            (j - (len(row) - 1) / 2) * dx,
                            ((len(rows) - 1) / 2 - i) * dy,
                            {"G": GREEN, "R": RED, "B": INK}[c],
                        )
                    )
    r = [0, 0, 157, 122, 123, 115, 92, 92, 89, 89][rank]
    for color in sorted({c for _, _, c in points}):
        p = layer(stack, color)
        for dx, dy, c in points:
            if c != color:
                continue
            x, y = 372 + dx, 405 + dy
            ring(p, x, y, r, 0.77 * r)
            ring(p, x, y, 0.61 * r, 0.36 * r)
            circle(p, x, y, 0.17 * r)


def bird(stack):
    # A crested bird, with a long split tail and a sprig of bamboo.
    p = layer(stack, RED)
    parse_path(
        """
        M 226 620 L 95 683 Q 138 614 210 585 Z
        M 247 660 Q 181 803 332 784 Q 406 768 479 818
        Q 434 710 310 745 Q 246 757 271 675 Z
        M 316 346 Q 361 219 315 42 Q 439 189 395 329 Z
        M 414 320 Q 470 268 449 8 Q 539 194 473 313 Z
        M 222 280 Q 202 359 249 400 L 271 364 L 253 279 Z
    """,
        p,
    )
    p = layer(stack, INK)
    parse_path(
        """
        M 196 610 Q 242 726 344 668 Q 389 642 377 566
        Q 347 540 350 476 L 299 516 L 284 437 L 245 512
        Q 180 406 308 354 Q 196 345 173 437 Q 156 512 243 585 Z
    """,
        p,
    )
    circle(ReverseContourPen(p), 284, 621, 47)
    circle(p, 277, 624, 24)
    parse_path(
        """
        M 270 465 Q 279 412 297 390 L 316 439 L 337 401
        L 353 448 Q 398 370 491 341 Q 276 296 270 465 Z
    """,
        p,
    )
    p = layer(stack, GREEN)
    parse_path(
        """
        M 359 474 Q 375 562 477 541 Q 544 522 565 433
        Q 583 359 659 307 Q 458 306 359 474 Z
        M 98 296 Q 375 321 566 290 L 606 254 Q 406 284 112 261 Z
        M 186 252 Q 100 242 78 145 Q 164 163 186 252 Z
        M 197 257 Q 155 154 232 69 Q 263 193 197 257 Z
    """,
        p,
    )
    parse_path("M 411 472 Q 473 468 554 362 Q 426 408 411 472 Z", ReverseContourPen(p))
    parse_path("M 427 512 Q 499 529 531 449 Q 472 496 427 512 Z", ReverseContourPen(p))


def sticks(stack, rank):
    if rank == 1:
        return bird(stack)
    p = layer(stack, GREEN)

    def stalk(pen, x, y, h, angle=0):
        # Hollow internodes with chisel tips and a solid flared joint.
        a, b = cos(angle), sin(angle)
        w = min(1, h / 255)
        p = TransformPen(pen, (w * a, w * b, -h * b / 320, h * a / 320, x, y))
        parse_path(
            """
            M -57 0 Q -55 18 -35 28 L -44 120
            Q -72 162 0 160 Q 72 162 44 120 L 35 28
            Q 76 0 35 -28 L 44 -120 Q 72 -162 0 -160
            Q -72 -162 -44 -120 L -35 -28 Q -55 -18 -57 0 Z
        """,
            p,
        )
        for sign in [-1, 1]:
            box(ReverseContourPen(p), -14, sign * 83 - 49, 28, 98, 14)

    if rank == 8:
        # A mirrored M and W, four verticals joined by four short diagonals.
        for side in (-1, 1):
            for row in (-1, 1):
                stalk(p, 372 + side * 220, 405 + row * 193, 328)
                stalk(p, 372 + side * 96, 405 + row * 182, 190, side * row * 0.64)
        return
    pattern = {
        2: "G/G",
        3: ".G./G.G",
        4: "GG/GG",
        5: "G.G/.R./G.G",
        6: "GGG/GGG",
        7: ".R./GGG/GGG",
        9: "GRG/GRG/GRG",
    }[rank]
    # The centre of five sits between four full-height stalks.
    red = layer(stack, RED) if "R" in pattern else None
    rows = pattern.split("/")
    for i, row in enumerate(rows):
        for j, c in enumerate(row):
            if c == ".":
                continue
            step = 375 if len(rows) == 2 or rank == 5 else 251
            x = 372 + (j - (len(row) - 1) / 2) * (250 if len(row) == 2 else 190)
            y = 405 + ((len(rows) - 1) / 2 - i) * (step / 2 if rank == 5 else step)
            stalk(red if c == "R" else p, x, y, step * 0.88)


def letter_tile(stack, text, hk):
    # I.Mahjong HK uses a 1361 x 1814 tile centred at (680,780).
    # Exclude its two border contours and separate the rank from 萬.
    index = HONOURS.index(text) if text in HONOURS else 7 + NUM.index(text[0])
    pen = RecordingPen()
    hk[f"u{0x1F000 + index:X}"].draw(pen)
    pigment = {"中": RED, "發": GREEN}.get(text, INK)
    upper = TransformPen(
        layer(stack, pigment), (0.49, 0, 0, 0.48, 39, 51 if index >= 7 else 34)
    )
    if index >= 7:
        lower = TransformPen(layer(stack, RED), (0.48, 0, 0, 0.46, 45, 35))
    start = 0
    for end, (op, _) in enumerate(pen.value, 1):
        if op != "closePath":
            continue
        contour = pen.value[start:end]
        start = end
        xs, ys = zip(*(pt for _, points in contour for pt in points if pt))
        if min(xs) < 100:
            continue
        replayRecording(contour, lower if index >= 7 and max(ys) < 850 else upper)


def face(stack, text, hk):
    if text in HONOURS or text[1] == "萬":
        letter_tile(stack, text, hk)
    else:
        (dots if text[1] == "筒" else sticks)(stack, NUM.index(text[0]) + 1)


def make_tiles(hk):
    body = []
    for color, x, y, w, h, r in [
        (BASE, 24, -150, 696, 1020, 77),
        (JADE, 24, -128, 696, 998, 77),
        (SHADE, 24, -93, 696, 963, 77),
        (EDGE, 24, -72, 696, 942, 77),
        (LIGHT, 24, -44, 696, 914, 77),
        (IVORY, 36, -44, 672, 896, 67),
    ]:
        box(layer(body, color), x, y, w, h, r)
    body = finish(body)
    warning = []
    box(layer(warning, RED), 24, -44, 696, 914, 77)
    box(layer(warning, BLUSH), 51, -17, 642, 860, 53)
    warning = body[:4] + finish(warning)
    stamp = []
    box(layer(stamp, RED), 376, -39, 341, 324, 40)
    brush(layer(stamp, IVORY), "錯", 405, -6, 281, 261)
    stamp = finish(stamp)
    for i, text in enumerate(TILES):
        art = []
        face(art, text, hk)
        art = finish(art)
        name = f"face{i}"
        fallback = TTGlyphPen(glyphs)
        for part, _ in art:
            fallback.addComponent(part, (1, 0, 0, 1, 0, 0))
        put(name, fallback, WIDTH)

        # Two offset copies of the monochrome face form the lips of the cut.
        rim = []
        for dx, dy, shade in [(4, -8, LIGHT), (-4, 8, ETCH)]:
            offset = TTGlyphPen(glyphs)
            offset.addComponent(name, (1, 0, 0, 1, dx, dy))
            rim.append((offset, shade))
        layers[name] = body + finish(rim) + art
        # Leave room for the stamp even on dense nine-dot and bamboo tiles.
        small = (0.78, 0, 0, 0.72, 82, 224)
        mono = TTGlyphPen(glyphs)
        mono.addComponent(name, small)
        mono.addComponent(stamp[-1][0], (1, 0, 0, 1, 0, 0))
        put(f"excess{i}", mono, WIDTH)
        tinted = []
        for part, color in art:
            pen = TTGlyphPen(glyphs)
            pen.addComponent(part, small)
            tinted.append((pen, color))
        layers[f"excess{i}"] = warning + finish(tinted) + stamp


def make_groups():
    # Cache identical transformed layers shared by several groups.
    parts = {}
    for g, ts in GROUPS.items():
        # Each group occupies three tile advances, including four-tile kongs.
        scale = 0.84 if len(ts) == 3 else 0.665
        x = 48
        stack = []
        mono = TTGlyphPen(glyphs)
        for j, t in enumerate(ts):
            sideways = j == 0 and not g.startswith("h")
            if sideways:
                transform = (0, scale, -scale, 0, x + 870 * scale, 360 - 372 * scale)
                x += 1020 * scale
            else:
                transform = (scale, 0, 0, scale, x, 360 * (1 - scale))
                x += WIDTH * scale
            face = f"face{t}"
            mono.addComponent(face, transform)
            for part, color in layers[face]:
                key = part, color, transform
                if key not in parts:
                    pen = TTGlyphPen(glyphs)
                    pen.addComponent(part, transform)
                    parts[key] = finish([(pen, color)])[0]
                stack.append(parts[key])
        put("meld" + g, mono, WIDTH * 3)
        layers["meld" + g] = stack


def make_seal(name, label, total=False):
    seal = []
    box(layer(seal, GOLD if total else RED), 90, 18, 575, 785, 47)
    ink = BASE if total else IVORY
    if total:
        digits = label[:-1]
        width = 200 if len(digits) == 2 else 265
        for i, c in enumerate(digits):
            x = 377 + (i - (len(digits) - 1) / 2) * (width + 22)
            w = width * 0.65 if c == "1" else width
            brush(layer(seal, ink), c, x - w / 2, 412, w, 330)
        brush(layer(seal, ink), "番", 218, 74, 318, 270)
    elif len(label) == 1:
        brush(layer(seal, ink), label, 148, 184, 458, 450)
    elif len(label) == 4:
        # Longer inscriptions read down the right column, then the left.
        for i, c in enumerate(label):
            brush(
                layer(seal, ink), c, 385 - 250 * (i // 2), 447 - 363 * (i % 2), 228, 298
            )
    else:
        step = 736 / len(label)
        for i, c in enumerate(label):
            brush(
                layer(seal, ink),
                c,
                184,
                82 + step * (len(label) - 1 - i) + (step * 0.31 if c == "一" else 0),
                375,
                step * (0.20 if c == "一" else 0.82),
            )
    seal = finish(seal)
    layers[name] = seal
    mono = TTGlyphPen(glyphs)
    for part, _ in seal[1:]:
        mono.addComponent(part, (1, 0, 0, 1, 0, 0))
    put(name, mono, WIDTH)


LANGUAGES = """
languagesystem DFLT dflt;
languagesystem hani dflt;
languagesystem latn dflt;
"""


def tile_input(cmap, blank):
    spellings = {t: t for t in TILES} | ALIASES
    rules = []
    for key, val in spellings.items():
        inputs = " ".join(cmap[ord(c)] for c in key)
        rules.append(f"sub {inputs} by tile{TILES.index(val)};")
    features = "feature rlig {" + "\n".join(rules) + "} rlig;"
    features += compile_english(cmap, blank)
    raw = dict.fromkeys(g for c, g in cmap.items() if c != 32)
    return features + "@input = [" + " ".join(raw) + "];"


def stylistic_sets():
    # After calls the rack can shrink. Break after 7 of 13–14 tiles, or 5 of 10–11.
    faces = " ".join(f"face{i}" for i in range(len(TILES)))
    excess = " ".join(f"excess{i}" for i in range(len(TILES)))
    return f"""
        @raw = [space @input];
        @normalFaces = [{faces}];
        @excess = [{excess}];
        @faces = [@normalFaces @excess];
        @warnings = [{" ".join(WARNINGS)}];
        feature rlig {{ sub nothing by notWon; }} rlig;
        feature ss09 {{
            sub @excess by @normalFaces;
            sub [@warnings @labels @totals @seals] by NULL;
        }} ss09;
        feature ss10 {{ sub [@raw @faces @exposed @labels @seals @totals nothing] by NULL; }} ss10;
        feature ss02 {{ sub [@warnings @labels @totals] by NULL; }} ss02;
        feature ss03 {{ sub [@warnings @raw @faces @labels @totals @seals nothing] by NULL; }} ss03;
        feature ss04 {{ sub [@warnings @labels @totals @exposed] by NULL; }} ss04;
        feature ss05 {{ sub [@warnings @raw @faces @exposed @seals nothing] by NULL; }} ss05;
        feature ss06 {{ sub [@warnings @raw @faces @exposed @labels @seals nothing] by NULL; }} ss06;
        feature ss01 {{
            pos {"@faces' <0 1150 0 0> " * 6}
                @faces' <0 1150 {-7 * WIDTH} 0> {"@faces " * 6};
            pos {"@faces' <0 1150 0 0> " * 4}
                @faces' <0 1150 {-5 * WIDTH} 0> {"@faces " * 5};
        }} ss01;
    """


# These aliases feed both GSUB and the playable keyboard. The long English
# names used for static hands are not valid inside a game record.
DEALS = ("開枱", "開局")
PLAY = ("play", "Play", "PLAY")
GAME_CODES = {
    "摸": "d",
    "過": "pass",
    "碰": "p",
    "槓": "k",
    "食糊": "win",
    "睇牌": "v",
    "返去": "u",
    "埋單": "b",
    "打": "x",
    "暗槓": "ck",
    "加槓": "ak",
    "上": "c",
}


def discard_prefixes():
    """Partial discard spellings that the font keeps in the footer."""
    key = GAME_CODES["打"]
    words = {"打": key}
    for rank, n in enumerate(NUM, 1):
        words["打" + n] = words[f"打{rank}"] = f"{key}{rank}"
    return words


def game_words():
    """Command spellings shared by the font and the playground undo stack."""
    words = {
        "摸": "draw",
        "過": "pass",
        "碰": "pong",
        "槓": "kong",
        "食糊": "finish",
        "睇牌": "show",
        **dict.fromkeys((*SORT_WORDS, "o"), "sort"),
        "返去": "undo",
        "埋單": "bill",
    }
    for word, i in (
        {t: i for i, t in enumerate(TILES)}
        | {k: TILES.index(t) for k, t in ALIASES.items()}
    ).items():
        words["打" + word] = "play" + str(i)
        words["碰" + word] = "p" + str(i)
        words["槓" + word] = "k" + str(i)
    for k, ts in GROUPS.items():
        if k.startswith("ch"):
            for x, y in (ts[1:], ts[:0:-1]):
                words["上" + TILES[ts[0]] + TILES[x] + TILES[y]] = k
    for q, wind in enumerate("南西北", 1):
        for action, code in (("碰", "pong"), ("槓", "kong"), ("食糊", "finish")):
            words[wind + action] = code + str(q)
    for i, tile in enumerate(TILES):
        words["暗槓" + tile] = "hide" + str(i)
        words["加槓" + tile] = "add" + str(i)
    # Both languages feed the same action tokens before undo and replay.
    for han, key in GAME_CODES.items():
        if han in words:
            words[key] = words[han]
            if han == "過":
                words["-"] = words[han]
    for q, seat in enumerate("swn", 1):
        for key in (GAME_CODES[action] for action in ("碰", "槓", "食糊")):
            words[seat + key] = words[key] + str(q)
    for code, tile in names():
        if not tile.startswith("tile") or " " in code:
            continue
        if len(code) > 2 and not code.endswith(("0000", "0,000", "0k")):
            continue
        for key, action in (
            ("打", "play"),
            ("碰", "p"),
            ("槓", "k"),
            ("暗槓", "hide"),
            ("加槓", "add"),
        ):
            words[GAME_CODES[key] + code.lower()] = action + tile[4:]
    for key, ts in GROUPS.items():
        if key.startswith("ch"):
            first, left, right = (CODES[t] for t in ts)
            words[GAME_CODES["上"] + first + left + right] = key
            words[GAME_CODES["上"] + first + right + left] = key
    return words


def write_vocabulary():
    # The specimen also needs the canonical spellings to bridge browser
    # shaping runs when a hand mixes Han and Latin text.
    codes = dict(zip(TILES, CODES, strict=True))
    spellings = {t: t for t in TILES} | ALIASES
    keyboard = {key: codes[tile] for key, tile in spellings.items()}
    keyboard.update(COMMANDS)
    settings = {han: code for _, han, code in rules.vocabulary()}
    # Reuse the font's input vocabulary when splitting a replay into steps.
    words = {
        key: TILES[int(target[4:])]
        for key, target in names()
        if target.startswith("tile")
    }
    actions = {"ch": "上", "p": "碰", "k": "槓", "a": "加槓", "h": "暗槓"}
    options = [
        [
            actions[g.rstrip("0123456789_")],
            *[TILES[i] for i in (ts if g.startswith("ch") else ts[:1])],
        ]
        for g, ts in GROUPS.items()
    ]
    game = game_words()
    # The browser can split mixed scripts before OpenType sees a whole game.
    # Give each Cantonese move a short spelling for the same action token.
    english = sorted((key for key in game if key.isascii()), key=len)
    short = {}
    for key in english:
        short.setdefault(game[key], key)
    aliases = {key: short[token] for key, token in game.items() if not key.isascii()}
    compact = GAME_CODES | {
        tile: key.capitalize()
        for tile, key in zip(TILES[27:], HONOUR_KEYS, strict=True)
    }
    syntax = {
        "deals": DEALS,
        "play": PLAY,
        "discardPrefixes": discard_prefixes(),
        "undo": [key for key, value in game.items() if value == "undo"],
        "sort": [key for key, value in game.items() if value == "sort"],
        "score": SCORE_WORDS,
        "handSort": SORT_WORDS,
        "handMoves": COMMANDS,
    }
    header = (
        "// Generated by maa4zoek3/tiles.py with bun run build:fonts. Do not edit.\n"
    )
    keys = dumps(keyboard, ensure_ascii=False, indent=2)
    (ROOT / "web/src/tiles.ts").write_text(
        header
        + "export const tileCodes: Record<string, string> = "
        + keys
        + ";\nexport const ruleCodes: Record<string, string> = "
        + dumps(settings, ensure_ascii=False, indent=2)
        + ";\nexport const gameCodes: Record<string, string> = "
        + dumps(compact, ensure_ascii=False, indent=2)
        + ";\nexport const syntax = "
        + dumps(syntax, ensure_ascii=False, indent=2)
        + ";\nexport const gameAliases: Record<string, string> = "
        + dumps(aliases, ensure_ascii=False, indent=2)
        + ";\nexport const englishMoves = "
        + dumps("|".join(reversed(english)))
        + ";\n",
        encoding="utf-8",
    )
    # Classic scripts keep the standalone examples usable over file://.
    (ROOT / "examples/tiles.js").write_text(
        header
        + "const tileCodes = "
        + keys
        + ";\nconst englishTiles = "
        + dumps(words, ensure_ascii=False, separators=(",", ":"))
        + ";\nconst callOptions = "
        + dumps(options, ensure_ascii=False, separators=(",", ":"))
        + f";\nconst maxDiscards = {MAX_DISCARDS};\n",
        encoding="utf-8",
    )


def build():
    global source
    base = font_source(
        "YujiBoku.ttf",
        "google/fonts/d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl/yujiboku/YujiBoku-Regular.ttf",
        "94fda16384f3bdac24376a000c57e99abfa314961bd89ef27badfb7410322003",
    )
    hk = font_source(
        "HK.otf",
        "SyaoranHinata/I.Mahjong/73c507836e6ab30579305257ae3e2a7e1142d066/I.MahjongHK.otf",
        "211375bbbad72a30d35b1378839a74398a4ba59d56eb87167d9338a5790a6f85",
    )
    source = base.getGlyphSet()
    put(".notdef", TTGlyphPen(None), 1000)
    put("space", TTGlyphPen(None), 240)
    chars = set(
        "".join(TILES + list(ALIASES))
        + "摸自麻雀體香港字牌試手風打開局食糊碰上暗加槓錯計番排"
    )
    chars.update(map(chr, range(33, 127)))
    cmap = {32: "space"}
    for c in sorted(chars):
        name = cmap[ord(c)] = f"uni{ord(c):04X}"
        p = TTGlyphPen(None)
        if c == "碰":
            # Yuji Boku lacks 碰. Compose its two radicals from the same brush.
            brush(p, "石", 10, 60, 396, 700)
            brush(p, "並", 400, 0, 585, 846)
            put(name, p, 1000)
        else:
            outline = source[base.getBestCmap()[ord(c)]]
            outline.draw(p)
            put(name, p, outline.width)
    make_tiles(hk.getGlyphSet())
    make_groups()
    for name, label in (SEALS | PATTERNS | WARNINGS).items():
        make_seal(name, label)
    for n, name in enumerate(TOTALS):
        make_seal(name, str(n) + "番", total=True)

    def blank(name):
        put(name, TTGlyphPen(None))

    features = (
        LANGUAGES + tile_input(cmap, blank) + compile_hand(blank) + stylistic_sets()
    )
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
            "familyName": {"en": FAMILY, "zh-HK": "麻雀體"},
            "styleName": "Regular",
            "psName": f"{FAMILY}-Regular",
            "fullName": f"{FAMILY} Regular",
            "uniqueFontIdentifier": f"{FAMILY} Regular {REVISION}",
            "copyright": base["name"].getDebugName(0)
            + " / "
            + hk["name"].getDebugName(0),
            "version": f"Version {REVISION}",
            "licenseDescription": "SIL Open Font License 1.1. Includes modified glyphs from I.Mahjong HK (M+ Fonts License).",
            "description": "Tile lettering adapted from I.Mahjong HK by 內木一郎, based on GL-MahjongTile. Brush lettering from Yuji Boku.",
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
    font["head"].fontRevision = float(REVISION)
    font.recalcTimestamp = False
    font["head"].created = font["head"].modified = base["head"].modified
    # The playable font and the wall and replay experiments start here.
    font.save(BASEFONT)
