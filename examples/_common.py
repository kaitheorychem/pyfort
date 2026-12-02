"""各例で共通: fpm でビルド&インストールし、成果物のパスを返す"""

import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FORTRAN_DIR = ROOT / "fortran"
PREFIX = FORTRAN_DIR / ".local"
BIN_DIR = PREFIX / "bin"
LIB_DIR = PREFIX / "lib"


def build() -> None:
    """fpm install で fortran/.local/{bin,lib} に実行ファイルと .so を配置する。
    変更がなければ fpm 側で 'up to date' になるので毎回呼んでも速い。"""
    subprocess.run(
        ["fpm", "install", "--prefix", str(PREFIX)],
        cwd=FORTRAN_DIR,
        check=True,
        capture_output=True,
        text=True,
    )


def exe(name: str) -> Path:
    return BIN_DIR / name
