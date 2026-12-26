"""Build the public fonts and vocabulary or the standalone developer demos."""

from argparse import ArgumentParser
from pathlib import Path

from maa4zoek3 import FAMILY, ROOT, compiler, styles, table, tiles, vocabulary, wall


def demos_current():
    inputs = [
        ROOT / "pyproject.toml",
        ROOT / "uv.lock",
        Path(__file__),
        *(ROOT / FAMILY).rglob("*.py"),
    ]
    changed = max(path.stat().st_mtime_ns for path in inputs)
    for demo in ("Wall", "Table"):
        for extension in ("ttf", "woff2"):
            path = ROOT / "experiments" / demo.lower() / f"{FAMILY}{demo}.{extension}"
            if not path.is_file() or path.stat().st_mtime_ns < changed:
                return False
    return True


def main():
    parser = ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--experiments", action="store_true", help="also build both demos"
    )
    mode.add_argument("--demos-only", action="store_true", help="build just the demos")
    mode.add_argument(
        "--ensure-demos",
        action="store_true",
        help="prepare missing or stale test fonts",
    )
    args = parser.parse_args()
    if args.ensure_demos and demos_current():
        return
    tiles.build()
    if not (args.demos_only or args.ensure_demos):
        vocabulary.write_vocabulary()
        font = compiler.build()
        styles.apply(font)
        output = ROOT / "fonts"
        output.mkdir(exist_ok=True)
        font.save(output / f"{FAMILY}.ttf")
        # Keep glyph names for desktop debugging. Browser layout uses glyph IDs.
        font["post"].formatType = 3.0
        font.flavor = "woff2"
        font.save(output / f"{FAMILY}.woff2")
    if args.experiments or args.demos_only or args.ensure_demos:
        wall.build()
        table.build()


if __name__ == "__main__":
    main()
