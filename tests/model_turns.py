"""Bounded, four-seat live play. Compare the shaped board with a physical wall."""

from typing import Literal

import tla_py as tla

from maa4zoek3.calls import GROUPS
from tests.test_game import TILES, full_wall, inventory, ordered_rack, shape
from tests.test_tiles import reference_score, verdict, winning_patterns

seed = ""
history = ()


class _Table:
    def __init__(self):
        self.wall = list(full_wall(seed))
        self.hands = [[] for _ in range(4)]
        self.rivers = [[] for _ in range(4)]
        for packet in (4, 4, 4, 1):
            for hand in self.hands:
                hand.extend(self.wall[:packet])
                del self.wall[:packet]
        self.east = self.hands[0]
        self.melds = []
        self.sets = [self.melds, [], [], []]
        self.changed = set()
        self.seen = set(self.east)
        self.discards = 0
        self.inside = sum(t < 27 and t % 9 not in (0, 8) for t in self.east)
        self.next_call = None
        self.seat = 0
        self.phase = "draw"
        self.offers = {}
        self.rival = None
        self.blocked = set()
        self.line = "開枱" + seed

    def _draw(self, replacement=False):
        self.east.append(self.wall.pop(-1 if replacement else 0))
        self.seen.add(self.east[-1])
        self.phase = "discard"
        self.seat = 0
        self.blocked.clear()

    def _can_win(self, seat, tile):
        return "win" in verdict(self.hands[seat] + [tile], self.sets[seat])

    def _loss(self, seat, tile, drawn=False, replacement=False):
        # The status panel holds the winning tile, outside the loose rack.
        self.result = f"status{seat + 4}_{tile}_{drawn}"
        patterns = winning_patterns(
            self.hands[seat] + [tile],
            self.sets[seat],
            "win" if drawn else "claimed",
            27 + seat,
            replacement=replacement,
        )
        self.outcome = f"out{seat}_{self.seat}_{reference_score(patterns)}"
        self.phase = "lost"

    def _discard(self, tile):
        # Test each other seat in play order. Only an earlier East win
        # can interrupt a bot's win, even when East could also take a meld.
        source = self.seat
        order = [(source + n) % 4 for n in (1, 2, 3)]
        self.rival = next((s for s in order if s and self._can_win(s, tile)), None)
        if self.rival and (self.rival > source or not self._can_win(0, tile)):
            self._loss(self.rival, tile)
            return
        self.rivers[source].append(tile)
        if source and self._can_win(0, tile):
            self.offers["win"] = ()

    def _caller(self, tile):
        # The bot policy leaves every plausible East offer alone, then
        # prioritises kongs and scoring pungs over an inside chow.
        if not self.wall or self.rival:
            return None
        if self.seat:
            if tile in self.seen:
                return None
            if tile < 27 and any(
                t // 9 == tile // 9 and abs(t - tile) <= 2 for t in self.seen
            ):
                return None
            if (tile >= 27 or tile % 9 in (0, 8)) and (
                self.discards > 1 or self.inside < 2
            ):
                return None
        run = None
        for q in (1, 2, 3):
            if q == self.seat or q in self.changed:
                continue
            hand = self.hands[q]
            if hand.count(tile) == 3:
                return q, (tile,) * 4
            if (
                tile in (27 + q, 31, 32, 33)
                and hand.count(tile) == 2
                and hand[-1] != tile
            ):
                return q, (tile,) * 3
            if (
                q == self.seat + 1
                and tile // 9 == q - 1
                and 0 < tile % 9 < 8
                and tile - 1 in hand
                and tile + 1 in hand
                and abs(hand[-1] - tile) > 1
            ):
                run = q, (tile, tile - 1, tile + 1)
        return run

    def _opponents(self):
        self.offers = {}
        while self.wall and (self.next_call or self.seat < 3):
            if self.next_call:
                self.rivers[self.seat].pop()
                self.seat, group = self.next_call
                self.next_call = None
                hand = self.hands[self.seat]
                self.changed.add(self.seat)
                for item in group[1:]:
                    hand.reverse()
                    hand.remove(item)
                    hand.reverse()
                self.sets[self.seat].append(tuple(sorted(group)))
                if len(group) == 4:
                    tile = self.wall.pop()
                    if self._can_win(self.seat, tile):
                        self._loss(self.seat, tile, True, replacement=True)
                        return
                else:
                    tile = hand.pop()
            else:
                self.seat += 1
                hand = self.hands[self.seat]
                tile = self.wall.pop(0)
                if self._can_win(self.seat, tile):
                    self._loss(self.seat, tile, True)
                    return
                if tile // 9 == self.seat - 1 and not self.sets[self.seat]:
                    self.changed.add(self.seat)
                    hand.append(tile)
                    tile = hand.pop(0)
            self._discard(tile)
            if self.phase == "lost":
                return
            if self.contest:
                self.next_call = self._caller(tile)
                if self.next_call:
                    continue
                self.contest = False
            if self.wall and not self.rival:
                if self.east.count(tile) >= 2:
                    self.offers["pung"] = (tile, tile)
                if self.east.count(tile) == 3:
                    self.offers["kong"] = (tile,) * 3
                if self.seat == 3 and tile < 27:
                    for i, start in enumerate(range(tile - 2, tile + 1)):
                        run = range(start, start + 3)
                        need = tuple(i for i in run if i != tile)
                        if start // 9 == (start + 2) // 9 and all(
                            i in self.east for i in need
                        ):
                            self.offers[f"chow{i}"] = need
            if self.offers:
                break
        self.phase = "respond" if self.wall or self.offers else "end"

    def move(self, key):
        if self.phase in ("end", "lost", "won"):
            return False
        if self.rival and key in ("pass", "draw"):
            self.line += "過" if key == "pass" else "摸"
            self._loss(self.rival, self.rivers[self.seat].pop())
            return True
        if key == "draw":
            if self.phase == "respond":
                while self.seat < 3 and self.wall:
                    self._opponents()
                    if self.phase == "lost":
                        self.line += "摸"
                        return True
            elif self.phase != "draw":
                return False
            if not self.wall:
                return False
            self.line += "摸"
            self._draw()
        elif key == "pass":
            if self.phase != "respond" or self.seat == 3 or not self.offers:
                return False
            self.line += "過"
            self._opponents()
        elif key in ("pung", "kong", "win") or key.startswith("chow"):
            if self.phase != "respond" or key not in self.offers:
                return False
            tile = self.rivers[self.seat].pop()
            need = self.offers[key]
            self.line += " 南西北"[self.seat] if not key.startswith("chow") else ""
            if key == "win":
                self.line += "食糊"
                self.east.append(tile)
                self.phase = "won"
                return True
            if key.startswith("chow"):
                self.line += "上" + "".join(TILES[t] for t in (tile, *need))
                self.blocked = {
                    t
                    for t in range(27)
                    if t // 9 == tile // 9
                    and sorted((*need, t))
                    == list(range(min(*need, t), min(*need, t) + 3))
                }
            else:
                self.line += "碰" if key == "pung" else "槓"
                self.blocked = {tile}
            for t in need:
                self.east.remove(t)
            self.melds.append(tuple(sorted((tile, *need))))
            self.phase = "called"
            if key == "kong":
                self._draw(True)
        elif key in ("concealed", "add"):
            if self.phase != "discard" or not self.wall:
                return False
            for t in self.east:
                if key == "concealed" and self.east.count(t) == 4:
                    self.line += "暗槓" + TILES[t]
                    for _ in range(4):
                        self.east.remove(t)
                elif key == "add" and (t, t, t) in self.melds:
                    self.line += "加槓" + TILES[t]
                    self.melds.remove((t, t, t))
                    self.east.remove(t)
                else:
                    continue
                self.melds.append((t,) * 4)
                self._draw(True)
                break
            else:
                return False
        else:
            if self.phase not in ("discard", "called"):
                return False
            choices = [t for t in self.east if t not in self.blocked]
            if not choices:
                return False
            if key.startswith("slot"):
                # Branch on each distinct legal discard, even if some tiles
                # are interchangeable or blocked by 食換 after a claim.
                slots = sorted(set(choices))
                index = int(key[4:])
                if index >= len(slots):
                    return False
                tile = slots[index]
            elif key == "target":
                # Exercise specific offers and the fourth 八萬 on 003256.
                first = {
                    "012": 6,
                    "041": 26,
                    "000062": 4,
                    "000261": 29,
                    "001484": 3,
                    "000482": 30,
                    "698983": 1,
                    "008003": 5,
                    "033": 0,
                    "009091": 3,
                    "144": 2,
                    "003256": 0,
                    "088423": 31,
                }
                tile = (
                    first.get(seed, choices[0])
                    if not self.discards
                    else (4 if seed == "003256" else choices[0])
                )
                if tile not in choices or tile == choices[-1]:
                    return False
            else:
                tile = choices[-1]
            self.line += "打" + TILES[tile]
            self.east.remove(tile)
            self.seat = 0
            self.discards += 1
            self.contest = True
            self._discard(tile)
            if self.phase != "lost":
                self.next_call = self._caller(tile)
                self._opponents()
        return True


def deal(
    number: Literal[
        "033",
        "012",
        "041",
        "000062",
        "000261",
        "001484",
        "000482",
        "698983",
        "008003",
        "009091",
        "144",
        "198",
        "003256",
        "088423",
        "123",
        "008638",
        "005162",
        "002017",
        "018109",
        "005514",
        "007348",
        "010340",
        "000650",
        "010410",
        "001076",
        "011151",
        "001106",
        "011330",
    ],
) -> None:
    global seed
    if not seed:
        seed = number


def _table():
    table = _Table()
    for key in history:
        table.previous = table.line
        if not table.move(key):
            raise AssertionError((history, key))
    return table


def _branch():
    # After a chain, East can be drawing, or discarding after a meld.
    return (
        seed in ("698983", "000482", "008003", "000062", "000261", "001484")
        and len(history) == 3
        and history[:2] == ("draw", "target")
        and history[2] in ("draw", "pung", "chow0", "chow1", "chow2")
    )


def discard(index: Literal[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13]) -> None:
    global history
    if _branch():
        key = f"slot{index}"
        if _table().move(key):
            history += (key,)


def step(
    key: Literal[
        "draw",
        "target",
        "last",
        "pass",
        "pung",
        "chow0",
        "chow1",
        "chow2",
        "kong",
        "concealed",
        "add",
        "win",
    ],
) -> None:
    global history
    if not seed or (_branch() and key in ("last", "target")):
        return
    table = _table()
    if seed not in (
        "012",
        "041",
        "000062",
        "000261",
        "001484",
        "000482",
        "698983",
        "008003",
        "033",
        "009091",
        "144",
        "198",
        "003256",
        "088423",
    ):
        # Discard the newest draw through a win or exhaustion. Branch at
        # South's offer just before a self-draw or another bot's discard win.
        if key not in ("draw", "last") and not (
            seed in ("010340", "011151")
            and len(table.wall) == 18
            and key in ("pung", "pass")
        ):
            return
    elif table.discards >= 2 and key in ("last", "target"):
        return
    if table.move(key):
        history += (key,)


@tla.invariant
def position_matches() -> bool:
    if not seed:
        return True
    table = _table()
    names = shape(table.line + "睇牌")[0]
    assert "invalid" not in names, table.line
    inventory(table.line, names)
    assert f"remain{len(table.wall)}" in names, table.line
    if history:
        before = shape(table.previous + "睇牌")[0]
        assert shape(table.line + "返去睇牌")[0] == before, table.line
        move = table.line.removeprefix(table.previous)
        sorted_undo = table.previous + "排牌" + move + "返去睇牌"
        assert shape(sorted_undo)[0] == ordered_rack(before), sorted_undo
    melds = [tuple(sorted(GROUPS[g[4:]])) for g in names if g.startswith("meld")]
    assert sorted(melds) == sorted(table.melds), table.line
    for seat in range(4):
        if seat:
            exposed = [
                tuple(sorted(GROUPS[g.split("_", 1)[1]]))
                for g in names
                if g.startswith(f"open{seat}_")
            ]
            assert exposed == table.sets[seat], table.line
        prefix = f"hand{seat}_" if seat else "face"
        hand = [int(g[len(prefix) :]) for g in names if g.startswith(prefix)]
        assert sorted(hand) == sorted(table.hands[seat]), (
            table.line,
            seat,
            hand,
            table.hands[seat],
        )
        river = [int(g.split("_")[1]) for g in names if g.startswith(f"river{seat}_")]
        assert river == table.rivers[seat], (
            table.line,
            seat,
            river,
            table.rivers[seat],
        )
    if table.phase == "lost":
        assert table.result in names, table.line
        assert not any(
            g.startswith(("live", "may", "passHint", "drawHint")) for g in names
        ), table.line
        paid = shape(table.line + "埋單睇牌")[0]
        outcome = table.outcome
        assert [g for g in names if g.startswith("out")] == [outcome], (
            table.line,
            outcome,
        )
        assert [g.replace(outcome, "bill" + outcome[3:]) for g in names] == paid, (
            table.line
        )
        for extra in ("摸", "摸打東摸"):
            assert shape(table.line + extra + "睇牌")[0] == names, (table.line, extra)
        return True
    if table.phase == "won":
        return "finishclaimed" in names
    full = table.phase in ("discard", "called")
    expected = 8 if table.phase == "end" else 4 if full else table.seat
    tile = table.rivers[expected][-1] if 1 <= expected <= 3 else -1
    assert f"status{expected}_{tile}_False" in names, table.line
    assert len(table.east) + 3 * len(table.melds) == 13 + full
    # Rejected commands leave the same board under the 錯 indicator.
    errors = ["摸"] if full else ["打" + TILES[table.east[0]]]
    if table.phase == "end":
        errors.append("摸")
    if table.phase == "respond" and "win" not in table.offers:
        errors.append("東南西北"[table.seat] + "食糊")
    if full:
        missing = next(t for t in range(34) if t not in table.east)
        errors.append("打" + TILES[missing])
        if table.phase == "discard" and table.wall:
            errors.append("暗槓" + TILES[missing])
    for wrong in errors:
        line = table.line + wrong
        rejected = shape(line + "睇牌")[0]
        assert "invalid" in rejected, line
        inventory(line, rejected)
        # A rejected win replaces the call prompts with 錯. The discard
        # must stay in its river, even though moving it conserves 136 tiles.
        expected = names
        if wrong.endswith("食糊"):
            expected = [
                g
                for g in names
                if not g.startswith(("live", "may", "passHint", "drawHint"))
            ]
        assert ["offset" if g == "invalid" else g for g in rejected] == expected, line
        assert shape(line + "返去睇牌")[0] == names, line
        if full:
            for tail in ("摸打一萬摸", "暗槓一萬打一萬摸"):
                assert shape(line + tail + "睇牌")[0] == rejected, line + tail
    return True
