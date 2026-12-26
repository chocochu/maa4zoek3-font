"""Score concrete racks using recursive decomposition, independently of GSUB."""

from collections import Counter
from typing import Literal

import tla_py as tla

from tests.test_game import TILES, shape
from tests.test_tiles import reference_score, winning_patterns

hand = ""
finish = ""
setting = ""


def deal(
    kind: Literal[
        "runs",
        "wind",
        "triples",
        "discard_pung",
        "pure",
        "mixed",
        "ends",
        "mixed_ends",
        "honours",
        "winds",
        "little_winds",
        "dragons",
        "little_dragons",
        "gates",
        "narrow_wait",
        "ambiguous",
        "orphans",
        "pung",
        "chow",
        "kong",
        "four_kongs",
    ],
) -> None:
    global hand
    if not hand:
        hand = kind


def complete(source: Literal["摸", "食", "bare"]) -> None:
    global finish
    if not hand or finish:
        return
    if hand in ("kong", "four_kongs") and source != "摸":
        return
    if hand in ("chow", "pung") and source == "bare":
        return
    finish = source


def configure(
    option: Literal["default", "seat", "round", "both", "minimum", "limit", "low"],
) -> None:
    global setting
    if finish and not setting:
        setting = option


def _rack():
    # Loose tiles are ordered with the decisive tile last. For a call,
    # supply its two or three ingredients in the opening thirteen.
    runs = [0, 1, 2, 9, 10, 11, 18, 19, 20]
    if hand in ("pung", "chow", "kong"):
        group = {"pung": [27] * 3, "kong": [27] * 4, "chow": [4, 3, 5]}[hand]
        if hand == "kong":
            return runs + [32, 32], [group], group[1:], "槓東"
        call = "碰東" if hand == "pung" else "上五萬四萬六萬"
        return runs + [32, 32], [group], group[1:] + [33], call + "打白"
    if hand == "four_kongs":
        groups = [[t] * 4 for t in (0, 8, 27, 32)]
        return (
            [31, 31],
            groups,
            [t for group in groups for t in group[1:]],
            "槓一萬摸北打北槓九萬摸北打北槓東摸北打北槓發",
        )
    triples = [2] * 3 + [11] * 3 + [20] * 3
    tiles = {
        "runs": runs + [3, 4, 5, 27, 27],
        "wind": runs + [27] * 3 + [32] * 2,
        "triples": triples + [27] * 3 + [32] * 2,
        "discard_pung": triples + [27] * 2 + [32] * 2 + [27],
        "pure": [0] * 3 + [2] * 3 + [4] * 3 + [6] * 3 + [8] * 2,
        "mixed": list(range(9)) + [31] * 3 + [27] * 2,
        "ends": [0] * 3 + [8] * 3 + [9] * 3 + [17] * 3 + [26] * 2,
        "mixed_ends": [0] * 3 + [8] * 3 + [27] * 3 + [31] * 3 + [32] * 2,
        "honours": [27] * 3 + [28] * 3 + [31] * 3 + [32] * 3 + [29] * 2,
        "winds": [27] * 3 + [28] * 3 + [29] * 3 + [30] * 3 + [31] * 2,
        "little_winds": [27] * 3 + [28] * 3 + [29] * 3 + [0, 1, 2, 30, 30],
        "dragons": [31] * 3 + [32] * 3 + [33] * 3 + [0, 1, 2, 27, 27],
        "little_dragons": [31] * 3 + [32] * 3 + [0, 1, 2, 9, 10, 11, 33, 33],
        "gates": [0, 0, *range(9), 8, 8, 4],
        # Same final tiles, but the discard completes a narrower wait.
        "narrow_wait": [0, 0, 0, 1, 2, 4, 4, 5, 6, 7, 8, 8, 8, 3],
        # 111222333 can supply either three triplets or three runs.
        "ambiguous": [0] * 3 + [1] * 3 + [2] * 3 + [3, 4, 5, 27, 27],
        "orphans": [0, 8, 9, 17, 18, 26, *range(27, 34), 27],
    }[hand]
    return tiles, [], [], ""


@tla.invariant
def seals_and_total_match() -> bool:
    if not setting:
        return True
    seat, wind, minimum, cap = {
        "default": (None, None, 0, 13),
        "seat": (27, None, 0, 13),
        "round": (None, 27, 0, 13),
        "both": (27, 27, 0, 13),
        "minimum": (28, 28, 3, 13),
        "limit": (27, 27, 0, 8),
        "low": (27, 28, 2, 3),
    }[setting]
    prefix = "三番起糊" if minimum == 3 else "二番起糊" if minimum else ""
    if cap < 13:
        prefix += ("八" if cap == 8 else "三") + "番封頂"
    if seat is not None:
        prefix += TILES[seat] + "位"
    if wind is not None:
        prefix += TILES[wind] + "圈"
    tiles, groups, held, calls = _rack()
    opening = tiles[:-1] + held
    assert len(opening) == 13
    line = (
        prefix
        + "".join(TILES[t] for t in opening)
        + calls
        + ("" if finish == "bare" else finish)
        + TILES[tiles[-1]]
    )
    outcome = {"摸": "win", "食": "claimed", "bare": "complete"}[finish]
    patterns = winning_patterns(
        tiles, groups, outcome, seat, wind, hand in ("kong", "four_kongs")
    )
    total = min(cap, reference_score(patterns))
    expected = (
        patterns[:-1] + ["shortHand"]
        if total < minimum
        else patterns + [f"faan{total}"]
    )
    actual = shape(line)[0]
    seals = [g for g in actual if not g.startswith(("face", "meld"))]
    assert Counter(seals) == Counter(expected), (line, seals, expected)
    return True
