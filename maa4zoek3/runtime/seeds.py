"""Turn a bracketed phrase into the six digits consumed by the live shuffle."""

from ..table import join
from ..vocabulary import DEALS, PLAY


def opening(letters, put, group, stage, definitions):
    # Mark backwards from ] first. Only a genuine opening can consume those
    # candidates, so missing delimiters and stray brackets stay ordinary text.
    chars = [chr(c) for c in range(32, 127) if chr(c) not in "[]"]
    group("nameChars", [letters(c) for c in chars])
    candidates = [put(f"name{ord(c)}") for c in chars]
    group("nameCandidates", candidates)
    end = letters("]")
    stage("FindName", [f"rsub @nameChars' [@nameCandidates {end}] by @nameCandidates;"])
    put("live")
    openings = [*DEALS, *PLAY, *(word + " " for word in PLAY)]
    definitions.append(
        "lookup OpenName { "
        + join(f"sub {letters(word + '[')} by live;" for word in openings)
        + " } OpenName;"
    )
    guards = []
    for word in openings:
        first, tail = letters(word + "[").split(" ", 1)
        guards.append(f"ignore sub @rawKeys {first}' {tail};")
        guards.append(f"sub {first}' lookup OpenName {tail} @nameCandidates;")
    stage("NameGuard", guards)

    # A character expands to six interleaved columns. Multiplication by a
    # number coprime to 10 gives each codepoint a distinct six-digit value.
    columns = [[put(f"column{i}_{d}", True) for d in range(10)] for i in range(6)]
    for i, column in enumerate(columns):
        group(f"column{i}", column)
    splits = []
    for char, candidate in zip(chars, candidates, strict=True):
        value = f"{(ord(char) * 618033) % 1_000_000:06d}"
        digits = join(columns[i][int(d)] for i, d in enumerate(value))
        splits.append(f"sub {candidate} by {digits};")
    definitions.append("lookup SplitName { " + join(splits) + " } SplitName;")
    stage("NameDigits", ["sub [live @column5] @nameCandidates' lookup SplitName;"])
    stage("EndName", [f"sub @column5 {end}' by NULL;"])
    stage("RestoreName", ["sub @nameCandidates by @nameChars;"])

    # Each pass sees only its own column. Permute the previous digit before
    # adding the next one, so order matters. Retain only the final row.
    mix = (8, 7, 3, 9, 0, 2, 4, 5, 1, 6)
    for i, column in enumerate(columns):
        lane = f"@column{i}"
        flag = "UseMarkFilteringSet " + lane
        stage(
            f"MixName{i}",
            [
                f"sub {prev} {lane}' by [{join(column[n:] + column[:n])}];"
                for prev, n in zip(column, mix, strict=True)
            ],
            flag,
        )
        stage(f"KeepName{i}", [f"sub {lane}' {lane} by NULL;"], flag)

    # The wall reads only these six internal keys. No raw digit starts a game.
    for i in range(6):
        group(f"digit{i}", [put(f"digit{i}_{d}") for d in range(10)])
    stage("Seed", [f"sub @column{i} by @digit{i};" for i in range(6)])
