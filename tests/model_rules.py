"""Explore all effective combinations of minimum, ceiling and prevailing wind."""

from functools import cache
from typing import Literal

import tla_py as tla

from tests import records
from tests.test_game import TILES, full_wall, inventory, shape

minimum = -1
wind = ""
cap = 0


def rules(
    floor: Literal[0, 1, 2, 3], round_code: Literal["-", "E", "S", "W", "N"]
) -> None:
    global minimum, wind
    if minimum < 0:
        minimum, wind = floor, round_code


def ceiling(value: Literal[3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13]) -> None:
    global cap
    if minimum >= 0 and not cap:
        cap = value


@cache
def _replay():
    # Discard every draw. This deal plays all 84 wall tiles without a
    # winning hand or opponent meld. Check the full rivers, not just counts.
    line = (
        "開枱[0]" + "".join("摸打" + TILES[t] for t in full_wall("0")[52::4]) + "睇牌"
    )
    board = shape(line)[0]
    assert "status8_-1_False" in board and "invalid" not in board
    inventory(line, board)
    return line, board


@tla.invariant
def settings_change_only_the_rules() -> bool:
    if not cap:
        return True
    numbers = "零一二三四五六七八九"
    han_cap = (
        numbers[cap] if cap < 10 else "十" + (numbers[cap - 10] if cap > 10 else "")
    )
    han = (numbers[minimum] + "番起糊" if minimum else "") + han_cap + "番封頂"
    en = (f"min{minimum} " if minimum else "") + f"cap{cap} "
    if wind != "-":
        han += "東南西北"["ESWN".index(wind)] + "圈"
        en += f"round{wind} "
    assert shape(en + "play[1017510] d x2m v")[0] == shape("開枱[1017510]摸打二萬睇牌")[0], en
    assert shape(han + "開枱[0]睇牌")[0] == shape("開枱[0]睇牌")[0], han
    line, board = _replay()
    assert shape(han + line)[0] == board, han
    # A fixed 13 must hit every possible ceiling, even in a low-minimum game.
    rare = "1m 9m 1p 9p 1s 9s E S W N R G Wh N"
    assert shape(en + rare)[0][-1] == f"faan{cap}", en
    # South has an exposed seat wind. The prevailing wind can turn a
    # rejected hand into a win, without changing the deal or wall usage.
    result = shape(han + records.SOUTH_WIND)[0]
    assert result == shape(en + "play[516680] d xS d x6m")[0], en
    assert "remain77" in result and "open1_p28" in result and "invalid" not in result, (
        en
    )
    score = 1 + int(wind == "S")
    winners = [g for g in result if g.startswith("out")]
    if minimum <= score:
        assert winners == [f"out1_3_{score}"] and "drawHint" not in result, en
        assert f"bill1_3_{score}" in shape(han + records.SOUTH_WIND + "埋單")[0], han
    else:
        assert not winners and "drawHint" in result, en
    return True
