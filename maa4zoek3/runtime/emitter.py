"""Shared vocabulary and lookup output for the live game."""

from collections.abc import Callable
from dataclasses import dataclass

from ..calls import GROUPS
from ..game import SEATS
from ..table import series

CONTESTS = [(p, q) for p in SEATS for q in SEATS if p != q]
REVIEW = "gather poll0 poll1 poll2 reviewTurn"
WALL_SIZE = 136 - 4 * 13
RUNS = [k for k in GROUPS if k.startswith("ch")]


@dataclass(frozen=True)
class Emitter:
    """Write glyphs, classes and ordered lookups into the shared font program."""

    put: Callable
    group: Callable
    stage: Callable
    definitions: list[str]

    def field(self, name, count=0):
        gs = series(name, count) if count else [name]
        for g in gs:
            self.put(g, True)
        if count:
            self.group(name, gs)
        return gs

    def emit(self, name, rules, visible=None):
        self.stage(
            "Live" + name,
            rules,
            "UseMarkFilteringSet [" + visible + "]" if visible else "0",
        )

    def erase(self, name, symbols):
        self.emit(name, [f"sub [{symbols}] by NULL;"])
