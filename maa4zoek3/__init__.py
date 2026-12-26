"""OpenType compiler for 麻雀體."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FAMILY = "maa4zoek3"
BASEFONT = ROOT / ".cache" / f"{FAMILY}Base.ttf"
