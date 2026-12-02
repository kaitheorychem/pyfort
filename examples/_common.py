"""各例で共通: Fortran をビルドし、成果物のパスを返す"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from build_fortran import PREFIX, build as _build  # noqa: E402

BIN_DIR = PREFIX / "bin"
LIB_DIR = PREFIX / "lib"


def build() -> None:
    _build()


def exe(name: str) -> Path:
    return BIN_DIR / name
