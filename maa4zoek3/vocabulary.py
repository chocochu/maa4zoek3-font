"""One vocabulary for OpenType, the keyboard and the bilingual guide."""

from dataclasses import dataclass
from json import dumps

from . import ROOT, rules
from .calls import COMMANDS, GROUPS, SCORE_WORDS, SORT_WORDS
from .hand import MAX_DISCARDS


NUM = "一二三四五六七八九"
NUMBERS = "one two three four five six seven eight nine".split()
SUITS = (
    {
        "han": ["萬"],
        "codes": ["m", "c", "w", "0000", "0,000", "0k", "0 k"],
        "names": "character characters char chars crack cracks wan maan man".split(),
    },
    {
        "han": ["筒", "餅"],
        "codes": ["p", "d", "t"],
        "names": "dot dots circle circles tong tung pin".split(),
    },
    {
        "han": ["索", "條"],
        "codes": ["s", "b"],
        "names": "bamboo bamboos bam bams sok sou".split(),
    },
)
HONOUR_TILES = [
    {"han": han.split(), "code": code, "names": [name, name + " " + kind]}
    for han, code, name, kind in (
        ("東", "E", "east", "wind"),
        ("南", "S", "south", "wind"),
        ("西", "W", "west", "wind"),
        ("北", "N", "north", "wind"),
        ("中 紅中", "R", "red", "dragon"),
        ("發 發財", "G", "green", "dragon"),
        ("白 白板", "Wh", "white", "dragon"),
    )
]
HONOURS = "".join(tile["han"][0] for tile in HONOUR_TILES)
TILES = [n + suit["han"][0] for suit in SUITS for n in NUM] + list(HONOURS)
CODES = [
    str(n) + suit["codes"][0] for suit in SUITS for n in range(1, 10)
] + [tile["names"][0] for tile in HONOUR_TILES]


def game_tiles():
    """Rank × suit or an honour. Each row starts with the canonical tile."""
    for suit in SUITS:
        for i, rank in enumerate(NUM, 1):
            yield [
                *(n + s for n in (rank, str(i)) for s in suit["han"]),
                *(str(i) + s for s in suit["codes"] if " " not in s),
            ]
    for tile in HONOUR_TILES:
        yield [*tile["han"], tile["code"]]


ALIASES = {
    word: tile
    for tile, *alternatives in game_tiles()
    for word in alternatives
    if not word.isascii()
}


def names():
    """Standalone English inputs also allow long names and spaced forms."""
    for suit, forms in enumerate(SUITS):
        for i, number in enumerate(NUMBERS):
            tile = f"tile{suit * 9 + i}"
            for word in forms["names"]:
                yield str(i + 1) + word, tile
                yield f"{i + 1} {word}", tile
                yield f"{number} {word}", tile
            for code in forms["codes"]:
                yield str(i + 1) + code, tile
    for i, forms in enumerate(HONOUR_TILES, 27):
        name, full = forms["names"]
        yield name, f"tile{i}"
        # Only capital S means South in a standalone hand.
        key = forms["code"]
        yield key if key == "S" else key.lower(), f"tile{i}"
        yield full, f"tile{i}"
    for command, word in COMMANDS.items():
        if len(command) == 1:
            yield word, f"uni{ord(command):04X}"
        else:
            yield word, {"暗槓": "closedKong", "加槓": "addKong"}[command]


DEALS = ("開枱", "開局")
PLAY = ("play", "Play", "PLAY")
SEATS = {"南": "s", "西": "w", "北": "n"}
CHOW = "上"


@dataclass(frozen=True)
class Verb:
    code: str
    action: str | None = None  # Complete on its own
    tile: str | None = None  # Token prefix when followed by one tile
    claim: bool = False  # May follow a seat
    extra: tuple[str, ...] = ()


VERBS = {
    "摸": Verb("d", "draw"),
    "過": Verb("pass", "pass", extra=("-",)),
    "打": Verb("x", tile="play"),
    "碰": Verb("p", "pong", tile="p", claim=True),
    "槓": Verb("k", "kong", tile="k", claim=True),
    "食糊": Verb("win", "finish", claim=True),
    "睇牌": Verb("v", "show"),
    SORT_WORDS[0]: Verb("o", "sort", extra=SORT_WORDS[1:]),
    "返去": Verb("u", "undo"),
    "埋單": Verb("b", "bill"),
    "暗槓": Verb("ck", tile="hide"),
    "加槓": Verb("ak", tile="add"),
    CHOW: Verb("c"),
}


def game_words():
    """Actions with no tile arguments, including calls on a named seat."""
    for name, verb in VERBS.items():
        if not verb.action:
            continue
        for word in (name, verb.code, *verb.extra):
            yield word, verb.action
        if verb.claim:
            for i, (seat, short) in enumerate(SEATS.items(), 1):
                yield seat + name, verb.action + str(i)
                yield short + verb.code, verb.action + str(i)


def discard_prefixes():
    """Partial discard spellings that the font keeps in the footer."""
    key = VERBS["打"].code
    words = {"打": key}
    for rank, n in enumerate(NUM, 1):
        words["打" + n] = words[f"打{rank}"] = f"{key}{rank}"
    return words


def write_vocabulary():
    # The specimen also needs the canonical spellings to bridge browser
    # shaping runs when a hand mixes Han and Latin text.
    codes = dict(zip(TILES, CODES, strict=True))
    spellings = {t: t for t in TILES} | ALIASES
    keyboard = {key: codes[tile] for key, tile in spellings.items()}
    keyboard.update(COMMANDS)
    settings = {han: code for _, han, code in rules.vocabulary()}
    words = {
        key: TILES[int(target[4:])]
        for key, target in names()
        if target.startswith("tile")
    }
    calls = {"ch": "上", "p": "碰", "k": "槓", "a": "加槓", "h": "暗槓"}
    options = [
        [
            calls[g.rstrip("0123456789_")],
            *[TILES[i] for i in (ts if g.startswith("ch") else ts[:1])],
        ]
        for g, ts in GROUPS.items()
    ]
    # Export the same parts the OpenType parser combines, never a list of
    # complete moves. A new tile spelling applies to every tile argument.
    syntax = {
        "ranks": list(NUM),
        "numbers": NUMBERS,
        "suits": SUITS,
        "honours": HONOUR_TILES,
        "actions": [name for name, v in VERBS.items() if v.action],
        "extra": {name: v.extra for name, v in VERBS.items() if v.extra},
        "seats": SEATS,
        "claims": [name for name, v in VERBS.items() if v.claim],
        "tileMoves": [name for name, v in VERBS.items() if v.tile],
        "chow": CHOW,
        "deals": DEALS,
        "play": PLAY,
        "score": SCORE_WORDS,
        "handSort": SORT_WORDS,
        "handMoves": COMMANDS,
    }
    header = (
        "// Generated by maa4zoek3/vocabulary.py with bun run build:fonts. Do not edit.\n"
    )
    keys = dumps(keyboard, ensure_ascii=False, indent=2)
    (ROOT / "web/src/tiles.ts").write_text(
        header
        + "export const ruleCodes: Record<string, string> = "
        + dumps(settings, ensure_ascii=False, indent=2)
        + ";\nexport const gameCodes: Record<string, string> = "
        + dumps({name: v.code for name, v in VERBS.items()}, ensure_ascii=False, indent=2)
        + ";\nexport const syntax = "
        + dumps(syntax, ensure_ascii=False, indent=2)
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
