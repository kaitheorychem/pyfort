"""fpm で Fortran をビルドし fortran/.local/{bin,lib,include} に配置する。

`fpm install` は変更がなくても毎回ファイルを上書きするため、.so を読み込み済みの
Python プロセス (Jupyter など) がセグフォする。そこで一旦 staging に install し、
中身が変わったファイルだけを os.replace (新しいファイルに差し替え) で置き換える。
既に読み込んでいるプロセスは古い .so を使い続けられる (反映には再起動が必要)。

    uv run build_fortran.py
"""

import filecmp
import os
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FORTRAN_DIR = ROOT / "fortran"
PREFIX = FORTRAN_DIR / ".local"
STAGING = FORTRAN_DIR / "build" / "install-staging"


def build(profile: str = "release") -> list[Path]:
    """ビルドして、更新したファイルのリストを返す"""
    subprocess.run(
        ["fpm", "install", "--profile", profile, "--prefix", str(STAGING)],
        cwd=FORTRAN_DIR, check=True, capture_output=True, text=True,
    )
    updated = []
    for src in STAGING.rglob("*"):
        if not src.is_file():
            continue
        dst = PREFIX / src.relative_to(STAGING)
        if dst.exists() and filecmp.cmp(src, dst, shallow=False):
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        tmp = dst.with_name(dst.name + ".tmp")
        shutil.copy2(src, tmp)
        os.replace(tmp, dst)  # 上書きではなく差し替え
        updated.append(dst)
    return updated


if __name__ == "__main__":
    for p in build() or []:
        print("updated:", p.relative_to(ROOT))
    print("done")
