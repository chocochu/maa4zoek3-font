"""Compile opponent actions for fixed walls. East's rack remains live in GSUB."""

from collections import Counter
from dataclasses import dataclass, replace
from functools import cache

from .calls import GROUPS, forbidden_discards
from .hand import ORPHANS, START, WIN, transition
from .wall import permutations

MAPS = permutations()


def deal(seed):
    wall = list(range(136))
    for i in reversed(range(len(seed))):
        p = MAPS[i][int(seed[i])]
        wall = [p[t] for t in wall]
    wall = [t // 4 for t in wall]
    hands = []
    for s in range(4):
        hands.append(
            tuple(
                sorted(
                    [wall[i + 4 * s + j] for i in (0, 16, 32) for j in range(4)]
                    + [wall[48 + s]]
                )
            )
        )
    return hands, wall[52:]


@cache
def complete(hand):
    if len(hand) == 14 and set(ORPHANS) == set(hand):
        return True
    counts = Counter(hand)
    state = START
    for i in range(34):
        state = transition(state, counts[i])
        if i in (8, 17) or i >= 26:
            state = tuple(s for s in state if s[:2] == (0, 0))
        if not state:
            return False
    return state == WIN


@cache
def waits(hand):
    return tuple(
        i
        for i in range(34)
        if hand.count(i) < 4 and complete(tuple(sorted(hand + (i,))))
    )


@cache
def choose(seat, hand, meld=None):
    # South keeps pairs, West favours runs, North holds a dominant suit.
    counts = Counter(hand)
    best = max(range(3), key=lambda s: sum(t // 9 == s for t in hand))

    def value(t):
        pair = counts[t] - 1

        def near(d):
            return t < 27 and t // 9 == (t + d) // 9 and t + d in counts

        runs = 2 * (near(-1) + near(1)) + near(-2) + near(2)
        suit = (t // 9 == best) if seat == 3 else 0
        return (
            pair * (6 if seat == 1 else 4) + runs * (2 if seat == 2 else 1) + 2 * suit,
            t < 27,
            -abs(t % 9 - 4),
            t,
        )

    blocked = forbidden_discards(meld) if meld else ()
    return min((t for t in hand if t not in blocked), key=value)


@dataclass(frozen=True)
class State:
    hands: tuple
    rivers: tuple
    front: int = 0
    back: int = 0
    # 0 deal, 1-3 opponent discard, 4 East must discard, 5-7 bot win, 8 draw
    phase: int = 0
    win: tuple = ()
    melds: tuple = ((), (), ())
    turn: int = 0
    replacement: bool = False
    east_sets: int = 0


def change(seq, i, item):
    return seq[:i] + (item,) + seq[i + 1 :]


class Game:
    def __init__(self, seed):
        hands, self.wall = deal(seed)
        self.east = hands[0]
        self.start = State(tuple(hands[1:]), ((), (), ()))
        self.nodes = {}
        self.reached = {}

    def ron(self, state, player):
        result = {}
        for j in (1, 2, 3):
            s = (player + j) % 4
            if s:
                for t in waits(state.hands[s - 1]):
                    result.setdefault(t, s)
        return result

    def ready(self, q, h, k):
        rack = list(h)
        for x in GROUPS[k][1:]:
            rack.remove(x)
        rack.remove(choose(q, tuple(rack), k))
        return bool(waits(tuple(rack)))

    def call(self, state, player, t):
        if state.front + state.back >= 84:
            return None
        # A discard win has already taken priority. Check sets in turn
        # order before allowing a run by the immediately following seat.
        for d in (1, 2, 3):
            q = (player + d) % 4
            if not q or state.melds[q - 1]:
                continue
            h = state.hands[q - 1]
            if h.count(t) == 3:
                return q, "k" + str(t)
            if h.count(t) == 2 and (
                (player and (t < 27 or q == 1)) or self.ready(q, h, "p" + str(t))
            ):
                return q, "p" + str(t)
        q = (player + 1) % 4
        if q and t < 27 and not state.melds[q - 1]:
            h = state.hands[q - 1]
            for a in range(t - 2, t + 1):
                if a // 9 == t // 9 == (a + 2) // 9:
                    k = f"ch{a}_{t}"
                    if all(x in h for x in GROUPS[k][1:]) and (
                        (player and not h.count(t))
                        or (t == a + 1 and self.ready(q, h, k))
                    ):
                        return q, k
        return None

    def bot(self, state, s, meld=None):
        hand = state.hands[s - 1]
        rack = list(hand)
        if meld:
            for i in GROUPS[meld][1:]:
                rack.remove(i)
            state = replace(
                state, melds=change(state.melds, s - 1, state.melds[s - 1] + (meld,))
            )
        if not meld or meld.startswith("k"):
            if state.front + state.back == 84:
                return replace(state, phase=8)
            if meld:
                t = self.wall[-state.back - 1]
                state = replace(state, back=state.back + 1)
            else:
                t = self.wall[state.front]
                state = replace(state, front=state.front + 1)
            if t in waits(tuple(rack)):
                return replace(
                    state,
                    phase=4 + s,
                    win=(s, t),
                    replacement=bool(meld),
                    hands=change(state.hands, s - 1, tuple(rack)),
                )
            rack.append(t)
        cut = choose(s, tuple(sorted(rack)), meld)
        rack.remove(cut)
        state = replace(
            state,
            hands=change(state.hands, s - 1, tuple(sorted(rack))),
            phase=s,
            turn=state.turn + 1,
        )
        taker = self.ron(state, s).get(cut)
        if taker:
            return replace(state, phase=4 + taker, win=(s, cut))
        return replace(
            state, rivers=change(state.rivers, s - 1, state.rivers[s - 1] + (cut,))
        )

    def next_bot(self, state):
        p = state.phase
        t = state.rivers[p - 1][-1]
        action = self.call(state, p, t)
        if action:
            return self.bot(self.take(state), *action)
        if p != 3:
            return self.bot(state, p + 1)
        return None

    def take(self, state):
        p = state.phase - 1
        return replace(state, rivers=change(state.rivers, p, state.rivers[p][:-1]))

    def explore(self, state, stock):
        # Stock is a conservative upper bound. Only the shaped text knows
        # East's actual discards. The font validates each held ingredient.
        if state in self.nodes:
            old = self.reached[state]
            if stock <= old:
                return
            stock = stock | old
        self.reached[state] = stock
        if len(self.nodes) > 3500:
            raise OverflowError("too many branches")
        edges = self.nodes.setdefault(state, {})

        def go(key, after, event="", available=stock):
            edges[key] = (after, event)
            self.explore(after, available)

        p = state.phase
        if p >= 5:
            return
        if p == 4:
            winners = self.ron(state, 0)
            for tile in stock:
                if tile in winners:
                    go(
                        "drop" + str(tile),
                        replace(state, phase=4 + winners[tile], win=(0, tile)),
                        "taken",
                    )
                elif action := self.call(state, 0, tile):
                    go(
                        "drop" + str(tile),
                        self.bot(state, *action),
                        "taken",
                        stock - Counter([tile]),
                    )
            go("drop", self.bot(state, 1))
            return
        if p:
            after = self.next_bot(state)
            t = state.rivers[p - 1][-1]
            if state.east_sets < 2 and state.front + state.back < 84:
                claimed = replace(
                    self.take(state), phase=4, turn=0, east_sets=state.east_sets + 1
                )
                for name, ts in GROUPS.items():
                    if (
                        ts[0] != t
                        or name[0] in "ha"
                        or (name[0] == "c" and (p != 3 or self.call(state, p, t)))
                    ):
                        continue
                    need = Counter(ts[1:])
                    if not need <= stock:
                        continue
                    remain = stock - need
                    if name[0] == "k":
                        tile = self.wall[-state.back - 1]
                        go(
                            name,
                            replace(claimed, back=state.back + 1),
                            name + "_" + str(tile),
                            remain + Counter([tile]),
                        )
                    else:
                        go(name, claimed, name, remain)
            if after is not None:
                go("pass", after)
                edges["draw"] = (
                    (after, "") if after.phase >= 5 else self.nodes[after]["draw"]
                )
                return
        if state.front + state.back == 84:
            go("draw", replace(state, phase=8))
        else:
            tile = self.wall[state.front]
            go(
                "draw",
                replace(state, phase=4, turn=0, front=state.front + 1),
                "draw" + str(tile),
                stock + Counter([tile]),
            )

    def build(self):
        self.explore(self.start, Counter(self.east))
        return self
