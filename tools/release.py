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
            if entry.isdir() or entry.name.lower().endswith(".rtf"):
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
        "Start here.txt": (
            f"裝好 {ttf}，揀 Regular，打 10k2p3s 試牌。\n"
            "成行揀 Wide 或者 Board，打 開枱[12345]摸。\n"
            "方括號入面係洗牌嘅種子。隨手打一串可打印嘅 ASCII 字元（方括號除外）就可以隨機開一鋪。"
            "用返同一個種子就派返同一鋪。\n\n"
            f"Install {ttf}. Choose Regular and type 10k2p3s to see three tiles.\n"
            "Apply Wide or Board to the whole line and type play[12345] d.\n"
            "The text in brackets is the seed. Type a random printable ASCII string, "
            "excluding square brackets, to shuffle. Reuse the seed to repeat the deal.\n"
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
    DIST.mkdir(exist_ok=True)
    archive(commit, version, desktop, version + "/")
    archive(commit, version + "-source", files, version + "/")
    archive(commit, family + "-web", web)


if __name__ == "__main__":
    main()
