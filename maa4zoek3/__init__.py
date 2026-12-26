"""OpenType compiler for 麻雀體."""

from pathlib import Path
from tomllib import loads

ROOT = Path(__file__).resolve().parent.parent
PROJECT = loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
FAMILY = PROJECT["name"]

# The three OpenType fractional digits encode one minor and two patch digits.
_major, _minor, _patch = map(int, PROJECT["version"].split("."))
if not (0 <= _minor <= 9 and 0 <= _patch <= 99):
    raise ValueError("Font revisions require minor 0–9 and patch 0–99")
REVISION = f"{_major}.{_minor}{_patch:02d}"
BASEFONT = ROOT / ".cache" / f"{FAMILY}Base.ttf"
