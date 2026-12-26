"""Replay competing claims, redirects and reversals on audited decision windows."""

from typing import Literal

import tla_py as tla

from tests import records
from tests.test_game import inventory, shape

case = ""
minimum = 0
choice = ""
undone = False


def deal(
    position: Literal[
        "win_pung",
        "win_chow",
        "kong_chow",
        "pung",
        "chow",
        "skip",
        "revisit",
        "three",
        "two_wins",
        "nearest",
        "last",
    ],
    floor: Literal[0, 1, 2, 3],
) -> None:
    global case, minimum
    if not case:
        case, minimum = position, floor


def _window():
    # Line, remaining wall, open sets in call order, East's available
    # declaration, expected meld, prompt. Resolve wins before lower calls.
    return {
        "kong_chow": (
            "開枱001484摸打四萬",
            82,
            ["open3_k3"],
            "北碰",
            "meldp27",
            "live3mayPung",
        ),
        "pung": (
            "開枱000062摸打五萬",
            83,
            ["open1_ch3_4"],
            "南碰",
            "meldp30",
            "live1mayPung",
        ),
        "chow": (
            "開枱000261摸打西",
            82,
            ["open3_k29"],
            "上二筒三筒四筒",
            "meldch10_10",
            "mayChow",
        ),
        "skip": ("開枱008003摸打六萬", 82, ["open1_ch4_5", "open3_k19"], "", "", ""),
        "revisit": ("開枱000482摸打北", 81, ["open3_p30", "open1_p33"], "", "", ""),
        "three": (
            "開枱698983摸打二萬",
            82,
            ["open1_ch0_1", "open3_p33", "open2_p29"],
            "",
            "",
            "",
        ),
        "win_pung": (
            "開枱084772摸打南",
            81 if minimum == 3 else 83,
            ["open1_p28"] if minimum == 3 else [],
            "",
            "",
            "",
        ),
        "win_chow": (
            "開枱052868摸打三萬",
            81 if minimum == 3 else 83,
            ["open1_ch1_2"] if minimum == 3 else [],
            "",
            "",
            "",
        ),
        "nearest": (records.NORTH_FIRST, 22, [], "", "", ""),
        "two_wins": (
            records.EAST_FIRST,
            32,
            [],
            "上一筒二筒三筒",
            "meldch9_9",
            "mayChow",
        ),
        "last": (records.LAST_DISCARD, 0, [], "", "", ""),
    }[case]


def _winner(move):
    # North outranks East after South's discard. After North's discard
    # East has first refusal, even when another seat would score more.
    if case == "nearest":
        return "out3_1_4"
    if case in ("win_chow", "win_pung") and minimum <= 2:
        return "out1_0_2"
    if case in ("two_wins", "last"):
        rival = 2 if case == "two_wins" else 1
        if minimum <= 1:
            if move == "北食糊":
                return "finishclaimed"
            if move in ("", "埋單"):
                return ""
        if minimum <= rival:
            return f"out{rival}_3_{rival}"
    return ""


def respond(action: Literal["take", "win", "pass", "draw", "settle"]) -> None:
    global choice
    if not case or choice:
        return
    call = _window()[3]
    if action == "win" and case not in ("two_wins", "last", "nearest"):
        return
    if action == "pass" and not call and case != "last":
        return
    choice = {
        "take": call,
        "win": "南食糊" if case == "nearest" else "北食糊",
        "pass": "過",
        "draw": "摸",
        "settle": "埋單",
    }[action]


def wrong_seat(pung: Literal["南碰", "西碰", "北碰"]) -> None:
    global choice
    if (
        case in ("kong_chow", "pung", "chow", "skip", "revisit", "three")
        and not choice
        and pung != _window()[3]
    ):
        choice = pung


def undo() -> None:
    global undone
    if choice:
        undone = True


@tla.invariant
def priority_and_replay() -> bool:
    if not case:
        return True
    record, left, opens, call, meld, hint = _window()
    start = ("" if not minimum else "零一二三"[minimum] + "番起糊") + record
    line = start + choice + ("返去" if undone else "")
    actual = shape(line + "睇牌")[0]
    inventory(line, actual)
    if undone:
        assert actual == shape(start + "睇牌")[0], line
    move = "" if undone else choice
    if move.endswith("碰") and move != call:
        # Naming a seat selects its discard before validation. The error
        # screen can show that point in the turn. No tile may transfer,
        # and undo above must restore even the later seats' draws.
        assert "invalid" in actual and not any(
            g.startswith(("bill", "out", "finish")) for g in actual
        ), line
        before = shape(start + "睇牌")[0]
        for prefix in ("face", "open", "meld"):
            assert [g for g in actual if g.startswith(prefix)] == [
                g for g in before if g.startswith(prefix)
            ], line
        return True
    win = _winner(move)
    exhausted = case == "last" and minimum > 1
    if move == "摸" and not win and not exhausted:
        # Passing South's early offer completes West and North's draws.
        left -= 3 if case == "pung" else 1
    if move == "過" and case == "pung":
        left -= 2
    assert f"remain{left}" in actual, line
    assert [g for g in actual if g.startswith("open")] == opens, line
    if win.startswith("out") and move == "埋單":
        win = win.replace("out", "bill")
    if exhausted and move == "埋單":
        win = "bill0_0_-1"
    results = [g for g in actual if g.startswith(("finish", "out", "bill"))]
    assert results == ([win] if win else []), (line, results, win)
    expected = []
    if not win and not exhausted:
        if move in ("", "埋單"):
            if case in ("two_wins", "last") and minimum <= 1:
                expected = ["live3mayWin"]
            elif hint:
                expected = [hint]
        elif move == call:
            expected = [meld]
    seen = [g for g in actual if g.startswith(("live", "may", "meld"))]
    assert seen == expected, (line, seen, expected)
    invalid = not win and (move in ("埋單", "北食糊") or (exhausted and move == "摸"))
    assert ("invalid" in actual) == invalid, line
    if invalid and move == "埋單":
        assert ["offset" if g == "invalid" else g for g in actual] == shape(
            start + "睇牌"
        )[0], line
    return True
