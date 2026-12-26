"""Check one decision window against the compiled font using tla-py's Python engine."""

from typing import Literal

from tests.test_game import inventory, shape

seed = ""
minimum = 0
history = ()


def deal(number: Literal["088423", "009091", "144"], faan: Literal[0, 1, 2, 3]) -> None:
    global seed, minimum
    if not seed:
        seed, minimum = number, faan


def _window():
    # Hand-audited discards, independent of the font's generated move tables.
    # Each row is one opponent discard and all the calls on it. A pass
    # declines the entire row, even when both a pung and a kong are legal.
    if seed == "009091":
        return "x4m", [(1, ("sp",)), (2, ("wp",)), (3, ("c7m8m9m",))]
    if seed == "144":
        return "x3m", [(3, ("np", "nk"))]
    # West's 三萬 completes a closed all-runs hand for 2番.
    west = [(2, ("wwin",))] if minimum <= 2 else []
    return "xR", west + [(3, ("c9m7m8m",))]


def _moves():
    stack = []
    for key in history:
        if key == "u":
            stack.pop()
        else:
            stack.append(key)
    return stack


def type_key(
    key: Literal[
        "wwin",
        "pass",
        "c9m7m8m",
        "c7m8m9m",
        "sp",
        "wp",
        "np",
        "nk",
        "d",
        "b",
        "x1m",
        "u",
    ],
) -> None:
    global history
    if not seed or len(history) >= 4:
        return
    moves = _moves()
    if key == "u":
        if not moves:
            return
    elif "wwin" in moves:
        # Include attempted moves after an explicit declaration.
        if key not in ("wwin", "pass", "d", "b", "x1m"):
            return
    else:
        # A draw or meld ends this decision. Only undo can reopen it.
        if any(m != "pass" for m in moves) or key in ("b", "x1m"):
            return
        if key == "pass" and len(moves) >= min(2, len(_window()[1])):
            return
    history += (key,)


def _record(keys):
    rules = f"min{minimum} " if minimum else ""
    discard, _ = _window()
    return f"{rules}play{seed} d {discard}" + "".join(" " + k for k in keys)


def _expected(moves):
    _, offers = _window()
    while moves and moves[0] == "pass":
        moves, offers = moves[1:], offers[1:]
    if not moves:
        if not offers:
            return ["remain80", "drawHint"]
        seat, calls = offers[0]
        hints = {
            "sp": "live1mayPung",
            "wp": "live2mayPung",
            "np": "live3mayPung",
            "nk": "live3mayKong",
            "wwin": "live2mayWin",
        }
        return [
            f"remain{83 - seat}",
            "drawHint" if seat == 3 else "passHint",
            *[hints.get(k, "mayChow") for k in calls],
        ]
    key = moves[0]
    if key == "d":
        return ["remain79", "status4_-1_False"]
    for seat, calls in offers:
        if key not in calls:
            continue
        if key == "wwin":
            payment = "bill0_2_2" if "b" in moves else "plus2"
            return ["remain81", "finishclaimed", "printedfaan2", payment]
        meld = {
            "sp": "p12",
            "wp": "p18",
            "np": "p15",
            "nk": "k15",
            "c9m7m8m": "ch6_8",
            "c7m8m9m": "ch6_6",
        }[key]
        # East already drew once. A kong also uses a replacement.
        return [
            f"remain{83 - seat - int(key == 'nk')}",
            "status4_-1_False",
            "meld" + meld,
        ]
    return None


def decision_matches_font() -> bool:
    if not seed:
        return True
    moves = _moves()
    record = _record(history) + " v"
    names, positions = shape(record)
    inventory(record, names)
    if not names or names[0] != "frame" or sum(p.x_advance for p in positions) > 11520:
        return False
    if "u" in history and names != shape(_record(moves) + " v")[0]:
        return False
    expected = _expected(moves)
    if expected is None:
        # Passing or attempting an illegal call cannot add a tile to East,
        # including when the shape wins but misses the configured minimum.
        before = shape(_record(()) + " v")[0]
        assert [g for g in names if g.startswith("face")] == [
            g for g in before if g.startswith("face")
        ], record
        return "invalid" in names and not any(
            g.startswith(("finish", "bill", "printedfaan", "plus")) for g in names
        )
    watched = (
        "remain",
        "live",
        "may",
        "drawHint",
        "passHint",
        "status4_",
        "finish",
        "printedfaan",
        "bill",
        "plus",
        "invalid",
        "meld",
    )
    seen = [g for g in names if g.startswith(watched)]
    return sorted(seen) == sorted(expected)
