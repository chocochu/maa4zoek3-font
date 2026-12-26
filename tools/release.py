"""Package the committed HEAD snapshot, even from a dirty checkout."""

from io import BytesIO
from pathlib import Path
from subprocess import check_output
from tarfile import open as open_tar
from tomllib import loads
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"


def snapshot():
    commit = check_output(["git", "rev-parse", "HEAD"], cwd=ROOT).strip()
    data = check_output(["git", "archive", "--format=tar", commit], cwd=ROOT)
    files = {}
    with open_tar(fileobj=BytesIO(data)) as tree:
        for entry in tree:
            if entry.isdir():
                continue
            if not entry.isfile():
                raise ValueError(f"Unsupported release entry {entry.name}")
            files[entry.name] = tree.extractfile(entry).read()
    return commit, files


def archive(commit, name, files, prefix=""):
    path = DIST / f"{name}.zip"
    temp = path.with_suffix(".zip.tmp")
    entries = {prefix + key: files[key] for key in sorted(files)}
    with ZipFile(temp, "w") as out:
        out.comment = commit
        for entry, data in entries.items():
            # ZipInfo defaults to a fixed timestamp, independent of checkout time.
            info = ZipInfo(entry)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            out.writestr(info, data, compress_type=ZIP_DEFLATED)
    with ZipFile(temp) as out:
        if out.comment != commit or out.namelist() != list(entries):
            raise ValueError(f"Unexpected archive contents in {temp}")
        for entry, data in entries.items():
            if out.read(entry) != data:
                raise ValueError(f"Incorrect bytes for {entry} in {temp}")
    temp.replace(path)
    print(f"{path.name} ({len(files)} files)")


def main():
    commit, files = snapshot()
    print(f"Packaging commit {commit.decode()} (excluding local edits)")
    project = loads(files["pyproject.toml"].decode())["project"]
    family = project["name"]
    version = f"{family}-{project['version']}"
    licenses = {
        name: files[name]
        for name in ("licenses/OFL.txt", "licenses/I.Mahjong-LICENSE.md")
    }
    ttf = f"{family}.ttf"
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
                f"fonts/{family}.css",
                f"fonts/{family}.woff2",
                "LICENSE-MIT",
                "LICENSE-APACHE",
            )
        },
        **licenses,
    }
    if any("maajeuk" in path.lower() for path in files):
        raise SystemExit("Legacy Maajeuk filenames in the release.")
    DIST.mkdir(exist_ok=True)
    archive(commit, version, desktop, version + "/")
    archive(commit, version + "-source", files, version + "/")
    archive(commit, family + "-web", web)


if __name__ == "__main__":
    main()
