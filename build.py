"""Build the installable font and the web specimen."""

from argparse import ArgumentParser

from maa4zoek3 import FAMILY, ROOT, compiler, styles, table, tiles, wall


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument(
        "--experiments",
        action="store_true",
        help="also rebuild the wall and replay fonts",
    )
    args = parser.parse_args()
    tiles.build()
    font = compiler.build()
    styles.apply(font)
    output = ROOT / "fonts"
    output.mkdir(exist_ok=True)
    font.save(output / f"{FAMILY}.ttf")
    font.flavor = "woff2"
    font.save(output / f"{FAMILY}.woff2")
    if args.experiments:
        wall.build()
        table.build()


if __name__ == "__main__":
    main()
