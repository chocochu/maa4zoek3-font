"""Package the tested working tree, including only Git-tracked paths."""

from pathlib import Path
from subprocess import check_output
from tomllib import loads
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
PROJECT = loads((ROOT / "pyproject.toml").read_text())["project"]
NAME = PROJECT["name"]
VERSION = f"{NAME}-{PROJECT['version']}"


def archive(name, files, prefix=""):
    path = DIST / f"{name}.zip"
    temp = path.with_suffix(".zip.tmp")
    with ZipFile(temp, "w") as out:
        for entry, data in sorted(files.items()):
            # ZipInfo defaults to a fixed timestamp, independent of checkout time.
            info = ZipInfo(prefix + entry)
            info.external_attr = 0o100644 << 16
            out.writestr(info, data, compress_type=ZIP_DEFLATED)
    with ZipFile(temp) as out:
        if out.testzip() or len(out.namelist()) != len(files):
            raise ValueError(f"Corrupt archive: {temp}")
    temp.replace(path)
    print(f"{path.name} ({len(files)} files)")


def main():
    def paths(*args):
        return (
            check_output(["git", "ls-files", "-z", *args], cwd=ROOT)
            .decode()
            .split("\0")[:-1]
        )

    untracked = paths("--others", "--exclude-standard")
    if untracked:
        raise SystemExit(f"Review untracked files before packaging: {untracked}")
    files = {name: (ROOT / name).read_bytes() for name in paths()}
    licenses = {
        name: files[name]
        for name in ("licenses/OFL.txt", "licenses/I.Mahjong-LICENSE.md")
    }
    ttf = f"{NAME}.ttf"
    desktop = {
        ttf: files[f"fonts/{ttf}"],
        "Styles.rtf": files["examples/Styles.rtf"],
        "Shuffled.rtf": files["examples/Shuffled.rtf"],
        "Start here.txt": (
            f"裝好 {ttf}，再用文字編輯器開 Styles.rtf。揀 Wide 或者 Board，打 開枱033摸打一萬。\n"
            "南家打五索，接住打 南碰打九筒 或者 過摸。用 RTF 儲存牌局。\n\n"
            f"Install {ttf} and open Styles.rtf. Choose Wide or Board and type play033 d x1m.\n"
            "South discards five bamboo. Append sp x9p or pass d. Save as rich text to resume.\n"
        ).encode(),
        **licenses,
    }
    web = {
        "demo.html": files["examples/web.html"].replace(b"../fonts/", b"fonts/"),
        **{
            name: files[name]
            for name in (
                f"fonts/{NAME}.css",
                f"fonts/{NAME}.woff2",
                "LICENSE-MIT",
                "LICENSE-APACHE",
            )
        },
        **licenses,
    }
    if any("maajeuk" in path.lower() for path in files):
        raise SystemExit("Legacy Maajeuk filenames in the release.")
    DIST.mkdir(exist_ok=True)
    archive(VERSION, desktop, VERSION + "/")
    archive(VERSION + "-source", files, VERSION + "/")
    archive(NAME + "-web", web)


if __name__ == "__main__":
    main()
