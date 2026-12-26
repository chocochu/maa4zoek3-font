"""Check discard offers and opponent wins without consuming the tested rack."""

from .calls import GROUPS
from .hand import ORPHANS, solver
from .rules import MINIMUMS
from .table import join


def qualify(put, group, definitions, symbols):
    # The largest selectable minimum is three. A qualifying trial needs
    # only one register, so the draw stream can test it in place. Commit
    # and settle with the full scorer after the player actually claims.
    assert max(MINIMUMS) == 3
    for g in ("tryTriples", "trySuit", "enough"):
        put(g)
    group("points", [put(f"points{i}") for i in range(3)])

    def define(name, body, visible=None):
        flag = f"lookupflag UseMarkFilteringSet [{visible}];" if visible else ""
        definitions.append(f"lookup {name} {{ {flag} {body} }} {name};")
        return "lookup " + name

    def faces(indices):
        return join(
            [symbols(i) + f" lock{i}" for i in indices]
            + [g for g, ts in GROUPS.items() if ts[0] in indices]
        )

    calls = []
    # A valid decomposition with no singleton, fourth copy or exposed
    # chow admits all pungs. As in the main scorer, count only loose tiles.
    calls.append(define("ProbeTriples", "sub win by tryTriples;"))
    for i in range(34):
        t = f"[{symbols(i)}] "
        calls.append(
            define(
                f"ProbeCount{i}",
                "sub "
                + t * 4
                + "tryTriples' by trySuit; ignore sub "
                + t * 2
                + "tryTriples'; sub "
                + t
                + "tryTriples' by trySuit;",
                symbols(i),
            )
        )
    runs = join(k for k in GROUPS if k.startswith("ch"))
    calls.append(define("ProbeChow", f"sub [{runs}] tryTriples' by trySuit;", runs))
    calls.append(define("ProbePungs", "sub tryTriples by enough;"))

    # Mixed/pure suits, honours, all terminals and orphans all reach 3.
    numbered = set(range(27))
    for i, allowed in enumerate(
        [set(range(x, x + 9)) for x in (0, 9, 18)] + [set(ORPHANS)]
    ):
        other = faces(sorted(numbered - allowed))
        calls.append(
            define(
                f"ProbeSuit{i}",
                f"ignore sub [{other}] trySuit'; sub trySuit' by enough;",
                other,
            )
        )
    dragons = faces(range(31, 34))
    calls.append(
        define(
            "ProbeDragons",
            "sub " + f"[{dragons}] " * 8 + "trySuit' by enough;",
            dragons,
        )
    )

    # Reuse the all-runs solver for 平糊, including ambiguous decompositions.
    sets = join(k for k in GROUPS if not k.startswith("ch"))
    calls.append(
        define(
            "ProbeRuns",
            f"sub [{sets}] trySuit' by points0; sub trySuit' by probeSeq0;",
            sets,
        )
    )
    defs, steps = solver(
        put,
        True,
        symbols=symbols,
        prefix="probeSeq",
        verdict=("points1", "points0"),
        tag="Try",
    )
    definitions.extend(defs)
    definitions.extend(s for s in steps if s != "lookupflag 0;")
    calls += [f"lookup TryprobeSeqCount{i}" for i in range(34)] + ["lookup TryVerdict"]
    add = define("Point", "sub @points by [points1 points2 enough];")
    groups = join(GROUPS)
    calls.append(
        define(
            "ProbeClosed",
            f"ignore sub [{groups}] @points'; sub @points' {add};",
            groups,
        )
    )
    for i in range(31, 34):
        tiles = faces([i])
        calls.append(
            define(
                f"ProbeDragon{i}",
                "sub " + f"[{tiles}] " * 3 + f"@points' {add};",
                tiles,
            )
        )
    for i in range(4):
        tiles = faces([27 + i])
        calls.append(
            define(
                f"ProbeRound{i}",
                join(
                    f"sub round{i} {gap}" + f"[{tiles}] " * 3 + f"@points' {add};"
                    for gap in ("", "@localBudget ")
                ),
                f"@round {tiles}",
            )
        )

    for seat in range(4):
        more = []
        tiles = faces([27 + seat])
        more.append(
            define(
                f"ProbeSeat{seat}",
                "sub " + f"[{tiles}] " * 3 + f"@points' {add};",
                tiles,
            )
        )
        if seat:
            more.append(
                define(
                    f"ProbeDraw{seat}",
                    f"sub @picked{seat}_ @points' {add};",
                    f"@picked{seat}_ @thrown0_ @thrown1_ @thrown2_ @thrown3_",
                )
            )
            more.append(
                define(
                    f"ProbeReplacement{seat}",
                    f"sub @supplements @picked{seat}_ @points' {add};",
                    f"@supplements @picked{seat}_ @throws",
                )
            )
        more.append("lookup ProbeResult")
        if not seat:
            define(
                "ProbeResult",
                join(
                    f"sub min{n} {gap}points{v}' by win;"
                    for n in MINIMUMS
                    for v in range(n, 3)
                    for gap in ("", "@localBudget ")
                )
                + " sub @points' by nothing; sub enough' by win;",
                "@min",
            )
        sequence = join(calls + more)
        define(
            f"Qualify{seat}",
            f"sub @min win' {sequence}; sub @min @localBudget win' {sequence};",
            "@min",
        )
