"""比較用の例で共通: comparison/fortran を fpm でビルドして .local に配置する"""

import subprocess
import sys
from pathlib import Path

FORTRAN_DIR = Path(__file__).resolve().parents[1] / "fortran"
PREFIX = FORTRAN_DIR / ".local"


def build() -> None:
    # 注意: fpm install は読み込み中の .so を上書きするので、同じプロセスで
    # .so を読み込んだ後に呼ばないこと (run_all.py は例ごとに別プロセスで実行している)
    subprocess.run(
        ["fpm", "install", "--profile", "release", "--prefix", str(PREFIX)],
        cwd=FORTRAN_DIR, check=True, capture_output=True,
    )


def exe(name: str) -> Path:
    return PREFIX / "bin" / name


def shared_lib(name: str) -> Path:
    ext = {"darwin": "dylib", "win32": "dll"}.get(sys.platform, "so")
    return PREFIX / "lib" / f"lib{name}.{ext}"
