"""Check the balances actually printed on every receipt and replay real settlements."""

import re
from functools import cache
from typing import Literal

import tla_py as tla
from fontTools.ttLib import TTFont

from tests import records
from tests.test_game import FONT, TILES, full_wall, inventory, shape

winner = -1
payer = -1
faan = -1
example = ""
paid = False


@cache
def _receipts():
    # A correct glyph name alone says nothing about the four numbers on it.
    # Decode the component letters and digits of the printed COLR labels.
    with TTFont(FONT) as font:
        letters = {font.getBestCmap()[ord(c)]: c for c in "東南西北+-0123456789"}
        glyf = font["glyf"]
        values = {}
        for name, layers in font["COLR"].ColorLayers.items():
            if not name.startswith("bill"):
                continue
            parts = sorted(
                (glyf[layer.name] for layer in layers[1:]), key=lambda g: g.xMin
            )
            text = "".join(letters[g.components[0].glyphName] for g in parts)
            match = re.fullmatch(
                "".join(seat + r"([+-]?\d+)" for seat in "東南西北"), text
            )
            assert match, (name, text)
            values[name] = tuple(map(int, match.groups()))
        return values


def _check_bill(name, seat, source, score):
    # Transfer one share per loser, redirecting all three debts to the
    # discarder unless the winner drew the tile. A draw has no transfers.
    balances = [0] * 4
    if score >= 0:
        for other in range(4):
            if other != seat:
                balances[other if source == seat else source] -= score + 1
                balances[seat] += score + 1
    printed = _receipts()[name]
    assert sum(printed) == 0 and printed == tuple(balances), (name, printed, balances)


def finish(seat: Literal[0, 1, 2, 3], source: Literal[0, 1, 2, 3]) -> None:
    global winner, payer
    if winner < 0 and not example:
        winner, payer = seat, source


def price(points: Literal[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13]) -> None:
    global faan
    if winner >= 0 and faan < 0:
        faan = points


def replay(
    case: Literal[
        "draw",
        "self",
        "discard",
        "chicken",
        "opponent",
        "loss",
        "cross",
        "cap",
        "pass",
        "wind",
        "round",
    ],
) -> None:
    global example
    if winner < 0 and not example:
        example = case


def settle() -> None:
    global paid
    if example:
        paid = True


def _case():
    if example == "draw":
        return (
            "開枱[0]" + "".join("摸打" + TILES[t] for t in full_wall("0")[52::4]),
            0,
            0,
            -1,
        )
    return {
        "self": (records.OPEN_DRAW, 0, 0, 2),
        "discard": ("開枱[176667]摸打中西食糊", 0, 2, 2),
        "chicken": (records.ZERO_FAAN, 0, 2, 0),
        "opponent": (records.NORTH_DRAW, 3, 3, 3),
        "loss": (records.EAST_PAYS, 3, 0, 2),
        "cross": (records.NORTH_FIRST, 3, 1, 4),
        "cap": ("三番封頂" + records.NORTH_FIRST, 3, 1, 3),
        "pass": (records.EAST_FIRST + "過", 2, 3, 2),
        "wind": (records.SOUTH_WIND, 1, 3, 1),
        "round": ("南圈" + records.SOUTH_WIND, 1, 3, 2),
    }[example]


@tla.invariant
def balances_match() -> bool:
    if faan >= 0:
        _check_bill(f"bill{winner}_{payer}_{faan}", winner, payer, faan)
    if not example:
        return True
    line, w, p, n = _case()
    bill = f"bill{w}_{p}_{n}"
    before = shape(line + "睇牌")[0]
    inventory(line, before)
    assert not any(g.startswith("bill") for g in before)
    if not paid:
        return True
    after = shape(line + "埋單睇牌")[0]
    assert [g for g in after if g.startswith("bill")] == [bill], line
    _check_bill(bill, w, p, n)
    old = f"out{w}_{p}_{n}" if w else f"plus{n}"
    # A draw has no score badge to replace.
    assert [g for g in after if g != bill] == [g for g in before if g != old], line
    assert shape(line + "埋單返去睇牌")[0] == before, line
    assert shape(line + "埋單摸睇牌")[0] == after, line
    return True
